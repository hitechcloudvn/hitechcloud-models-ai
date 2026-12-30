"""Model loading shared by training, evaluation and export."""

import json
import os
from functools import partial
from pathlib import Path

import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

DEFAULT_THINKING = "enable_thinking is defined and enable_thinking is false"
DEFAULT_NO_THINKING = "enable_thinking is not defined or enable_thinking is false"


def load_config(path):
    return yaml.safe_load(Path(path).read_text("utf-8"))


def native_bf16():
    if torch.cuda.is_available():
        return True
    flags = Path("/proc/cpuinfo").read_text() if os.path.exists("/proc/cpuinfo") else ""
    return "amx_bf16" in flags or "avx512_bf16" in flags


def pick_dtype(cfg):
    """The config's dtype if set; else bf16 where the hardware runs it natively, otherwise fp32 (bf16 emulation is far slower)."""
    if cfg.get("dtype"):
        return getattr(torch, cfg["dtype"])
    return torch.bfloat16 if native_bf16() else torch.float32


def compute_in_fp32(model):
    """Keep the big weights in bf16 but calculate in fp32, one layer at a time.

    For CPUs without bf16 instructions: a model too big for fp32 in memory still runs at fp32 speed.
    """

    def linear(x, module):
        bias = None if module.bias is None else module.bias.float()
        return torch.nn.functional.linear(x, module.weight.float(), bias)

    for module in model.modules():
        if isinstance(module, torch.nn.Linear):
            module.forward = partial(linear, module=module)
        elif isinstance(module, torch.nn.Embedding):
            module.register_forward_hook(lambda _module, _args, out: out.float())
        elif next(module.parameters(recurse=False), None) is not None:
            module.float()
    return model


def load_tokenizer(cfg):
    tok = AutoTokenizer.from_pretrained(cfg["base_model"], revision=cfg["revision"])
    # The model is tuned on direct answers, so make that the template's default.
    if tok.chat_template and DEFAULT_THINKING in tok.chat_template:
        tok.chat_template = tok.chat_template.replace(DEFAULT_THINKING, DEFAULT_NO_THINKING)
    return tok


def load_model(cfg, dtype=None):
    upcast = dtype is None and not cfg.get("load_in_4bit") and not native_bf16()
    dtype = dtype or pick_dtype(cfg)
    quant = None
    if cfg.get("load_in_4bit"):
        quant = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=dtype,
        )
    model = AutoModelForCausalLM.from_pretrained(
        cfg["base_model"],
        revision=cfg["revision"],
        dtype=dtype,
        quantization_config=quant,
        device_map={"": 0 if torch.cuda.is_available() else "cpu"},
        low_cpu_mem_usage=True,
    )
    return compute_in_fp32(model) if upcast and dtype == torch.bfloat16 else model


def prompt_ids(tok, messages):
    text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    return tok(text, add_special_tokens=False)["input_ids"]


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]
