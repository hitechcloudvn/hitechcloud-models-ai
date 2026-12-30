import gzip
import json
import re
from pathlib import Path

import pytest
import yaml

from pipeline import data, evaluate, export
from pipeline.plan import plan

CONFIGS = sorted(Path("configs").glob("*.yaml"))


@pytest.fixture(scope="module")
def sets():
    return data.build(gzip.decompress(data.RAW.read_bytes()).decode("utf-8"))


def test_build_is_deterministic(sets):
    again = data.build(gzip.decompress(data.RAW.read_bytes()).decode("utf-8"))
    assert again == sets


def test_no_benchmark_prompt_or_heldout_page_in_training(sets):
    train, bench = sets
    prompts = {r["messages"][1]["content"] for r in train}
    assert not prompts & {r["messages"][1]["content"] for r in bench}
    text = "\n".join(m["content"] for r in train for m in r["messages"]) + "\n"
    for r in bench:
        if r["task"] == "grounded":
            assert not re.search(re.escape(r["url"]) + r"(?![\w/-])", text), r["url"]


def test_no_personal_data(sets):
    for rows in sets:
        for r in rows:
            for m in r["messages"]:
                assert not data.EMAIL.search(m["content"])
                assert not data.PHONE.search(m["content"])


def test_closed_book_answers_have_no_prices(sets):
    for r in sets[0]:
        if r["task"] not in ("grounded", "abstain"):
            assert not evaluate.AMOUNT.search(r["messages"][2]["content"])


def test_reference_answers_score_perfectly(sets):
    known = {u for r in sets[1] for m in r["messages"] for u in evaluate.urls(m["content"])}
    for r in sets[1]:
        if r["task"] == "general":
            continue
        got = evaluate.score(r, r["messages"][2]["content"], known)
        for k, v in got.items():
            if k == "grounded_false_abstain":
                continue  # some real answers legitimately contain "không có ..."
            assert v == pytest.approx(1.0 if evaluate.HIGHER_IS_BETTER[k] else 0.0), (k, r)


def report(**kw):
    m = dict(grounded_f1=0.5, abstain_correct=0.5, recall_f1=0.3, general_accuracy=0.8,
             price_no_invented_amount=1.0, grounded_false_abstain=0.0)  # fmt: skip
    m.update(kw)
    return {"metrics": m, "n": dict.fromkeys(m, 10)}


def test_gate():
    assert evaluate.gate(report(), report(grounded_f1=0.6)) == []
    for bad in (
        {"grounded_f1": 0.4},
        {"general_accuracy": 0.5},
        {"price_no_invented_amount": 0.8},
        {"grounded_false_abstain": 0.5},
    ):
        assert len(evaluate.gate(report(), report(**bad))) == 1


@pytest.mark.parametrize("path", CONFIGS, ids=lambda p: p.stem)
def test_config_and_card(path):
    cfg = yaml.safe_load(path.read_text("utf-8"))
    assert cfg["name"].lower() == path.stem
    assert re.fullmatch(r"[0-9a-f]{40}", cfg["revision"])
    if cfg["license"].startswith("llama"):
        assert cfg["name"].startswith("Llama")  # required by the Llama 3.2 licence
    for src in export.LICENSE_FILES[cfg["license"]]:
        assert (data.ROOT / "licenses" / src).exists()
    run = dict(
        steps=1, planned_steps=1, epochs=1, tokens=1, minutes=1, dtype="x", device="x", loss_first=1, loss_last=1
    )
    stats = {"train": {"total": 1}, "source": json.loads(data.SOURCE.read_text("utf-8"))}
    cfg["adapter_only"] = bool(cfg.get("load_in_4bit"))
    text = export.card(cfg, "1.0.0", run, stats, report(), report())
    front = yaml.safe_load(text.split("---")[1])
    assert front["base_model"] == cfg["base_model"] and front["license"] == cfg["license"]
    assert ("uncensored" in front["tags"]) == cfg["uncensored_base"]
    assert cfg["base_model"] in export.notice(cfg)


def test_plan_skips_released_and_gpu_models():
    names = {m["model"] for m in plan(set(), "", "1.0.0")}
    assert "hitechcloud-assistant-1.7b" in names
    assert not any("large" in n for n in names)
    assert "hitechcloud-assistant-1.7b" not in {
        m["model"] for m in plan({"hitechcloud-assistant-1.7b-v1.0.0"}, "", "1.0.0")
    }
    gpu = plan(set(), "hitechcloud-large-32b", "1.0.0")
    assert json.loads(gpu[0]["runner"]) == ["self-hosted", "gpu"]


def test_compute_in_fp32_matches_a_full_fp32_model():
    import copy

    import torch
    from transformers import LlamaConfig, LlamaForCausalLM

    from pipeline.modeling import compute_in_fp32

    size = {"hidden_size": 32, "intermediate_size": 64, "num_hidden_layers": 2, "num_attention_heads": 4}
    half = LlamaForCausalLM(LlamaConfig(vocab_size=50, **size)).to(torch.bfloat16)
    full = copy.deepcopy(half).float()
    x = torch.arange(10)[None]
    out = compute_in_fp32(half)(x).logits
    assert out.dtype == torch.float32
    assert torch.allclose(out, full(x).logits, atol=1e-5)
    assert half.model.layers[0].mlp.up_proj.weight.dtype == torch.bfloat16
