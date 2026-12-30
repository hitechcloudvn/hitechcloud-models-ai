"""LoRA / QLoRA fine-tuning that fits a time budget on CPU or GPU.

Usage: python -m pipeline.train --config configs/x.yaml --data build/data --out build/adapter

The learning rate follows progress = max(steps done, time used), so a run that hits its
budget still finishes its schedule and is a complete, shorter run.
"""

import argparse
import json
import math
import random
import time
from pathlib import Path

import torch
from peft import LoraConfig, PeftModel, get_peft_model

from pipeline.modeling import load_config, load_model, load_tokenizer, native_bf16, prompt_ids, read_jsonl


def encode(tok, row, max_len):
    prompt = prompt_ids(tok, row["messages"][:-1])
    answer = tok(row["messages"][-1]["content"] + "<|im_end|>", add_special_tokens=False)["input_ids"]
    ids = prompt + answer
    return (ids, len(prompt)) if len(ids) <= max_len else None


def micro_batches(batch, max_tokens):
    """Split one optimizer step into length-sorted chunks of at most `max_tokens` padded tokens."""
    chunks = []
    for row in sorted(batch, key=lambda r: len(r[0])):
        if chunks and (len(chunks[-1]) + 1) * len(row[0]) <= max_tokens:
            chunks[-1].append(row)
        else:
            chunks.append([row])
    return chunks


def answer_loss(model, chunk):
    """Summed cross-entropy on answer tokens only; other logits are never materialised.

    Padding is on the right, so causal attention needs no mask.
    """
    width = max(len(ids) for ids, _ in chunk)
    x = torch.tensor([ids + [0] * (width - len(ids)) for ids, _ in chunk], device=model.device)
    target = torch.zeros_like(x, dtype=torch.bool)
    for row, (ids, start) in enumerate(chunk):
        target[row, start : len(ids)] = True
    lm = model.get_base_model()
    hidden = lm.model(input_ids=x, use_cache=False).last_hidden_state[:, :-1]
    logits = lm.lm_head(hidden[target[:, 1:]])
    return torch.nn.functional.cross_entropy(logits.float(), x[target], reduction="sum")


def lr_scale(progress, warmup=0.03):
    if progress < warmup:
        return max(progress / warmup, 0.05)
    return 0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * min(progress, 1)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--minutes", type=float, help="override the config's time budget")
    ap.add_argument("--resume", type=Path, help="adapter from an earlier run to keep training")
    args = ap.parse_args()
    cfg = load_config(args.config)
    hp = cfg["train"]
    budget = (args.minutes or hp["minutes"]) * 60
    torch.manual_seed(hp["seed"])
    before = json.loads((args.resume / "train_summary.json").read_text("utf-8")) if args.resume else {}
    rng = random.Random(hp["seed"] + before.get("steps", 0))  # a resumed run sees the rows in a new order

    tok = load_tokenizer(cfg)
    encoded = [encode(tok, r, hp["max_length"]) for r in read_jsonl(args.data / "train.jsonl")]
    rows = [e for e in encoded if e]
    print(f"rows={len(rows)} too_long={len(encoded) - len(rows)} tokens={sum(len(r[0]) for r in rows)}", flush=True)

    model = load_model(cfg)
    if args.resume:
        model = PeftModel.from_pretrained(model, args.resume, is_trainable=True)
    else:
        lora = LoraConfig(
            r=hp["lora_r"],
            lora_alpha=hp["lora_alpha"],
            lora_dropout=hp["lora_dropout"],
            target_modules=hp["target_modules"],
            task_type="CAUSAL_LM",
        )
        model = get_peft_model(model, lora)
    if hp.get("gradient_checkpointing"):
        model.enable_input_require_grads()
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    params = [p for p in model.parameters() if p.requires_grad]
    for p in params:
        p.data = p.data.float()  # small updates are lost in bf16
    opt = torch.optim.AdamW(params, lr=hp["lr"], weight_decay=0.0)
    model.train()

    bf16 = model.dtype == torch.bfloat16 and native_bf16()
    accum = hp["grad_accum"]
    total = math.ceil(len(rows) / accum) * hp["epochs"]
    step, tokens, log, started = 0, 0, [], time.time()
    done = False
    while not done and step < total:
        rng.shuffle(rows)
        for i in range(0, len(rows), accum):
            elapsed = time.time() - started
            used = elapsed / budget
            if step and elapsed + elapsed / step > budget:  # the next step would not fit
                done = True
                break
            for g in opt.param_groups:
                g["lr"] = hp["lr"] * lr_scale(max(step / total, used))
            batch = rows[i : i + accum]
            loss_sum = 0.0
            answer_tokens = sum(len(ids) - start for ids, start in batch)
            for chunk in micro_batches(batch, hp["micro_batch_tokens"]):
                with torch.autocast(model.device.type, dtype=torch.bfloat16, enabled=bf16):
                    loss = answer_loss(model, chunk) / answer_tokens
                loss.backward()
                loss_sum += loss.item()
                tokens += sum(len(ids) for ids, _ in chunk)
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            opt.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            if not math.isfinite(loss_sum):
                raise SystemExit("loss is not finite")
            log.append(loss_sum)
            if step % hp.get("log_every", 10) == 0 or step == total:
                rate = tokens / (time.time() - started)
                print(f"step {step}/{total} loss {sum(log[-10:]) / len(log[-10:]):.4f} {rate:.0f} tok/s", flush=True)

    model.save_pretrained(args.out)
    tok.save_pretrained(args.out)
    summary = {
        "steps": step + before.get("steps", 0),
        "planned_steps": total,
        "epochs": round(step * accum / len(rows) + before.get("epochs", 0), 2),
        "examples": len(rows),
        "tokens": tokens + before.get("tokens", 0),
        "minutes": round((time.time() - started) / 60 + before.get("minutes", 0), 1),
        "dtype": str(model.dtype).removeprefix("torch."),
        "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
        "loss_first": round(sum(log[:20]) / len(log[:20]), 4),
        "loss_last": round(sum(log[-20:]) / len(log[-20:]), 4),
    }
    (args.out / "train_summary.json").write_text(json.dumps(summary, indent=1), "utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
