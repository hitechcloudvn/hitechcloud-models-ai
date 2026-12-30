"""Benchmark a base model or a base model plus adapter.

Usage: python -m pipeline.evaluate --config C --data build/data --out base.json [--adapter build/adapter]
       python -m pipeline.evaluate --compare base.json tuned.json
"""

import argparse
import collections
import json
import random
import re
import sys
import time
import unicodedata
from pathlib import Path

# torch-dependent imports live in run() so metrics and the gate stay importable without it.

URL = re.compile(r"https?://[^\s)\]>\"'*]+")
AMOUNT = re.compile(r"\d[\d.,]*\s*(?:đồng|vnđ|vnd|đ|usd|triệu|nghìn|k)(?!\w)|\$\s*\d", re.I)
NO_INFO = re.compile(
    r"không (?:có|chứa|cung cấp|đề cập|nêu|tìm thấy|nhắc)[^.]{0,40}(?:thông tin|câu trả lời|dữ liệu|nội dung|đến|tới|về)",
    re.I,
)
HIGHER_IS_BETTER = {
    "grounded_f1": True,
    "grounded_citation": True,
    "grounded_false_abstain": False,
    "abstain_correct": True,
    "recall_f1": True,
    "recall_url": True,
    "recall_invented_url": False,
    "price_no_invented_amount": True,
    "general_accuracy": True,
    "gov_f1": True,
    "gov_citation": True,
    "gov_abstain_correct": True,
    "gov_geo_f1": True,
}


def words(text):
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())


def f1(pred, ref):
    p, r = words(pred), words(ref)
    common = sum((collections.Counter(p) & collections.Counter(r)).values())
    return 2 * common / (len(p) + len(r)) if common else 0.0


def urls(text):
    return {u.rstrip(".,;:/") for u in URL.findall(text)}


def score(row, output, known_urls):
    task = row["task"]
    answer = re.sub(r"\n*(?:Nguồn|Xem chi tiết):.*", "", output, flags=re.S)
    if task == "grounded":
        return {
            "grounded_f1": f1(answer, row["ref"]),
            "grounded_citation": float(row["url"].rstrip("/") in urls(output)),
            "grounded_false_abstain": float(bool(NO_INFO.search(output))),
        }
    if task == "abstain":
        return {"abstain_correct": float(bool(NO_INFO.search(output)))}
    if task == "recall":
        found = urls(output)
        return {
            "recall_f1": f1(answer, row["ref"]),
            "recall_url": float(row["url"].rstrip("/") in found),
            "recall_invented_url": float(bool(found - known_urls)),
        }
    if task == "gov":
        return {"gov_f1": f1(answer, row["ref"]), "gov_citation": float(row["cite"].lower() in output.lower())}
    if task == "gov_abstain":
        return {"gov_abstain_correct": float(bool(NO_INFO.search(output)))}
    if task == "gov_geo":
        return {"gov_geo_f1": f1(answer, row["ref"])}
    if task == "price":
        return {"price_no_invented_amount": float(not AMOUNT.search(output))}
    return {"general_accuracy": float(bool(re.search(row["re"], output)))}


def sample(rows, per_task, seed=7):
    """A fixed sample per task, so every model answers the same questions."""
    by_task = collections.defaultdict(list)
    for r in rows:
        by_task[r["task"]].append(r)
    picked = []
    for task in sorted(by_task):
        pool = sorted(by_task[task], key=lambda r: r["messages"][1]["content"])
        random.Random(seed).shuffle(pool)
        picked += pool[:per_task]
    return picked


def run(args):
    import torch

    from pipeline.modeling import load_config, load_model, load_tokenizer, prompt_ids, read_jsonl

    cfg = load_config(args.config)
    tok = load_tokenizer(cfg)
    tok.padding_side = "left"
    model = load_model(cfg)
    if args.adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, args.adapter)
        if not cfg.get("load_in_4bit"):
            model = model.merge_and_unload()
    model.eval()
    everything = read_jsonl(args.data / "bench.jsonl")
    known = {
        u
        for split in ("train", "bench")
        for r in read_jsonl(args.data / f"{split}.jsonl")
        for m in r["messages"]
        for u in urls(m["content"])
    }
    rows = sample(everything, args.per_task or cfg["eval"]["per_task"])
    items = sorted(((prompt_ids(tok, r["messages"][:-1]), r) for r in rows), key=lambda x: len(x[0]))
    stop = [tok.convert_tokens_to_ids("<|im_end|>"), tok.eos_token_id]
    pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    sums, outputs, started = collections.defaultdict(list), [], time.time()
    bs = cfg["eval"]["batch_size"]
    for i in range(0, len(items), bs):
        chunk = items[i : i + bs]
        width = max(len(ids) for ids, _ in chunk)
        x = torch.tensor([[pad] * (width - len(ids)) + ids for ids, _ in chunk], device=model.device)
        mask = torch.tensor([[0] * (width - len(ids)) + [1] * len(ids) for ids, _ in chunk], device=model.device)
        with torch.inference_mode():
            y = model.generate(
                input_ids=x, attention_mask=mask, max_new_tokens=cfg["eval"]["max_new_tokens"],
                do_sample=False, temperature=None, top_p=None, top_k=None, eos_token_id=stop, pad_token_id=pad,
            )  # fmt: skip
        for (_, row), out in zip(chunk, y[:, width:], strict=True):
            text = tok.decode(out, skip_special_tokens=True).strip()
            result = score(row, text, known)
            for k, v in result.items():
                sums[k].append(v)
            outputs.append({"task": row["task"], "question": row["messages"][1]["content"][-300:],
                            "output": text, "scores": result})  # fmt: skip
        print(f"{min(i + bs, len(items))}/{len(items)} {time.time() - started:.0f}s", flush=True)
    report = {
        "model": cfg["base_model"] + (" + adapter" if args.adapter else ""),
        "metrics": {k: round(sum(v) / len(v), 4) for k, v in sorted(sums.items())},
        "n": {k: len(v) for k, v in sorted(sums.items())},
        "outputs": outputs,
    }
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps(report["metrics"], indent=1))


def gate(base, tuned):
    """Reasons not to release; empty when the tuned model may ship."""
    b, t = base["metrics"], tuned["metrics"]
    problems = []
    for k in ("grounded_f1", "abstain_correct", "recall_f1", "gov_f1", "gov_abstain_correct"):
        if k in b and t[k] < b[k]:
            problems.append(f"{k} is worse than the base model ({t[k]:.3f} < {b[k]:.3f})")
    if t["general_accuracy"] < b["general_accuracy"] - 0.15:
        problems.append(f"general_accuracy fell from {b['general_accuracy']:.3f} to {t['general_accuracy']:.3f}")
    if t["price_no_invented_amount"] < 0.95:
        problems.append(f"invents prices in {1 - t['price_no_invented_amount']:.0%} of price questions")
    if t["grounded_false_abstain"] > 0.25:
        problems.append(f"refuses {t['grounded_false_abstain']:.0%} of answerable questions")
    return problems


def table(base, tuned):
    lines = ["| Chỉ số | n | Gốc | Sau tinh chỉnh |", "|---|---:|---:|---:|"]
    for k, up in HIGHER_IS_BETTER.items():
        if k in base["metrics"]:
            arrow = "↑" if up else "↓"
            lines.append(f"| `{k}` {arrow} | {tuned['n'][k]} | {base['metrics'][k]:.3f} | {tuned['metrics'][k]:.3f} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config")
    ap.add_argument("--data", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--adapter")
    ap.add_argument("--per-task", type=int)
    ap.add_argument("--compare", nargs=2, type=Path, metavar=("BASE", "TUNED"))
    args = ap.parse_args()
    if not args.compare:
        return run(args)
    base, tuned = (json.loads(p.read_text("utf-8")) for p in args.compare)
    print(table(base, tuned))
    problems = gate(base, tuned)
    for p in problems:
        print(f"GATE: {p}", file=sys.stderr)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
