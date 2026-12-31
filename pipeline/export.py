"""Merge the adapter and write a folder that is a ready-to-upload Hugging Face model repo.

Usage: python -m pipeline.export --config C --adapter build/adapter --data build/data \
           --base-report base.json --tuned-report tuned.json --version 1.0.0 --out build/release
"""

import argparse
import datetime
import hashlib
import json
import shutil
from pathlib import Path

from pipeline.data import ROOT
from pipeline.evaluate import table
from pipeline.sources import SOURCES

# HiTechCloud's own work: both licences apply together, so an exclusion in either one holds.
OWN_LICENSES = ("LICENSE", "LICENSE-MITNC-1.1")
# The original model's licence always travels with the tuned model.
BASE_LICENSE_FILES = {
    "apache-2.0": {"APACHE-2.0.txt": "LICENSE-BASE-MODEL"},
    "llama3.2": {"LLAMA-3.2.txt": "LICENSE-BASE-MODEL", "LLAMA-3.2-USE-POLICY.md": "USE_POLICY.md"},
}


def notice(cfg):
    return (
        f"{cfg['name']}\nCopyright 2026 HiTechCloud\n\n{cfg['notice']}\n\n"
        f"HiTechCloud modified the original model {cfg['base_model']} (revision {cfg['revision']}) "
        "by LoRA fine-tuning on published HiTechCloud content and on the openly licensed data below.\n\n"
        "HiTechCloud's modifications are licensed under LicenseRef-MITNC-1.0 (LICENSE) AND LicenseRef-MITNC-1.1 "
        "(LICENSE-MITNC-1.1); both apply. The original model stays under its own licence, "
        f"{cfg['license']} (LICENSE-BASE-MODEL), and the data under the licences listed here.\n\n"
        + "".join(
            f"- {s['name']} ({s['license']}): {s['origin']}. Selected and reformatted.\n" for s in SOURCES.values()
        )
    )


def card(cfg, version, summary, stats, base, tuned):
    name, adapter_only = cfg["name"], cfg["adapter_only"]
    meta = [
        "---",
        "language: [vi, en]",
        "license: other",
        "license_name: mitnc-1.0-and-mitnc-1.1",
        "license_link: LICENSE",
        f"library_name: {'peft' if adapter_only else 'transformers'}",
        "pipeline_tag: text-generation",
        f"base_model: {cfg['base_model']}",
        f"base_model_relation: {'adapter' if adapter_only else 'finetune'}",
        f"tags: [hitechcloud, vietnamese, lora{', uncensored' if cfg['uncensored_base'] else ''}]",
        "---",
    ]
    out = ["\n".join(meta), f"# {name}"]
    if cfg["license"].startswith("llama"):
        out.append("**Built with Llama**")
    out.append(
        f"{name} v{version} là bản tinh chỉnh của [{cfg['base_model']}](https://huggingface.co/{cfg['base_model']}) "
        "do HiTechCloud thực hiện, dùng để hỏi đáp tiếng Việt về dịch vụ, tài liệu HiTechCloud đã công bố "
        "và văn bản pháp luật, hành chính được cung cấp trong câu hỏi."
    )
    if cfg["experimental"]:
        out.append("> **Bản thử nghiệm.** Không dùng cho hệ thống phục vụ khách hàng.")
    if cfg["uncensored_base"]:
        out.append(
            "> **Cảnh báo:** mô hình gốc là bản *uncensored*: hành vi từ chối yêu cầu có hại đã bị gỡ hoặc giảm mạnh, "
            "và HiTechCloud không khôi phục lại. Phải đặt lớp kiểm duyệt riêng trước khi cho người dùng truy cập. "
            "Người triển khai chịu trách nhiệm về cách sử dụng."
        )
    # Section names follow NVIDIA's Model Card++ so the card can be reused in that format.
    out += [
        "## Model Overview",
        f"- **Developer:** HiTechCloud\n- **Base model:** {cfg['base_model']} @ `{cfg['revision'][:12]}`\n"
        "- **License:** phần tinh chỉnh của HiTechCloud theo đồng thời MITNC-1.0 (No Claude, `LICENSE`) và MITNC-1.1 "
        "(No Capture, `LICENSE-MITNC-1.1`); mô hình gốc giữ giấy phép "
        f"{cfg['license']} (`LICENSE-BASE-MODEL`). Xem `NOTICE`\n"
        f"- **Release date:** {datetime.date.today().isoformat()}\n"
        "- **Input / Output:** văn bản / văn bản, định dạng ChatML",
        "## Training",
        f"- LoRA r={cfg['train']['lora_r']}, alpha={cfg['train']['lora_alpha']}, lr={cfg['train']['lr']}"
        f"{', nền 4-bit NF4 (QLoRA)' if cfg.get('load_in_4bit') else ''}\n"
        f"- {summary['steps']}/{summary['planned_steps']} bước ({summary['epochs']} epoch), "
        f"{summary['tokens']:,} token, {summary['minutes']} phút, {summary['dtype']} trên {summary['device']}\n"
        f"- Loss trung bình 20 bước đầu/cuối: {summary['loss_first']} / {summary['loss_last']}\n"
        f"- {stats['train']['total']} mẫu huấn luyện, gồm mẫu sinh tự động từ `{stats['source']['url']}` "
        f"(lấy ngày {stats['source']['retrieved']}, sha256 `{stats['source']['sha256'][:16]}…`) và danh mục văn bản công khai.\n"
        f"- Bộ dữ liệu mở `data/gov` v{stats['gov']['version']} (sha256 `{stats['gov']['sha256'][:16]}…`): "
        + ", ".join(f"{k} {v}" for k, v in stats["gov"]["counts"].items())
        + "\n"
        + "\n".join(
            f"  - [{s['name']}]({s.get('url', 'https://huggingface.co/datasets/' + s['name'])}) ({s['license']}): {s['origin']}"
            for s in stats["gov"]["sources"].values()
        )
        + (
            f"\n- Mỗi vòng huấn luyện thêm {stats['full_dataset']['rows']} mẫu mới lấy từ bộ dữ liệu đầy đủ"
            if stats["full_dataset"]["rows"]
            else ""
        ),
        "## Evaluation",
        "Cùng câu hỏi, cùng mẫu lệnh, giải mã tham lam. ↑ càng cao càng tốt, ↓ càng thấp càng tốt.",
        table(base, tuned),
        "`grounded`/`abstain`: trang không có trong tập huấn luyện. `recall`: trang đã học, cách hỏi mới. "
        "`gov_*`: trích văn bản pháp luật và bảng địa giới không có trong tập huấn luyện. "
        "`general`: 24 câu kiến thức chung, chỉ để phát hiện suy giảm. Đáp án tham chiếu cùng cách viết với dữ liệu "
        "huấn luyện nên điểm F1 có lợi cho bản tinh chỉnh; các chỉ số này không so được với MMLU hay VMLU.",
        "## Usage",
    ]
    if adapter_only:
        quant = "BitsAndBytesConfig(load_in_4bit=True)"
        out.append(
            "```python\nfrom peft import PeftModel\nfrom transformers import AutoModelForCausalLM, AutoTokenizer, "
            f'BitsAndBytesConfig\n\nbase = AutoModelForCausalLM.from_pretrained("{cfg["base_model"]}", '
            f"quantization_config={quant})\n"
            'model = PeftModel.from_pretrained(base, "./model")  # thư mục chứa các tệp của bản phát hành\n'
            'tokenizer = AutoTokenizer.from_pretrained("./model")\n```'
        )
    else:
        out.append(
            "Nếu tệp GGUF được chia thành các phần `.part-*`, ghép lại trước:\n\n"
            f"```bash\ncat {name}-Q4_K_M.gguf.part-* > {name}-Q4_K_M.gguf\n```\n\n"
            "Ollama / llama.cpp (dùng tệp GGUF và `Modelfile` đi kèm):\n\n"
            f"```bash\nollama create {name.lower()} -f Modelfile\n```\n\n"
            "vLLM (safetensors):\n\n"
            f"```bash\nvllm serve ./model --served-model-name {name}\n```"
        )
    out += [
        "Nên dùng kèm RAG: đưa tài liệu hiện hành vào câu hỏi theo mẫu `TÀI LIỆU: … CÂU HỎI: …`.",
        "## Limitations",
        "- Có thể trả lời sai hoặc tạo đường dẫn không tồn tại; kiểm tra `recall_invented_url` ở bảng trên.\n"
        "- Không biết giá, tồn kho, trạng thái dịch vụ hay tài khoản khách hàng.\n"
        "- Không dùng để tra cứu luật khi không kèm văn bản: mô hình không nhớ chính xác điều luật và văn bản có thể đã hết hiệu lực.\n"
        "- Kiến thức dừng ở ngày lấy dữ liệu. Không dùng cho tư vấn pháp lý, y tế hoặc tài chính.",
        "## Ethical Considerations",
        "| Mục | Nội dung |\n|---|---|\n"
        "| Bias | Dữ liệu là nội dung giới thiệu của chính HiTechCloud nên thiên về dịch vụ của HiTechCloud; chưa đo thiên lệch nhân khẩu học. |\n"
        "| Explainability | Mô hình được dạy ghi nguồn khi có tài liệu; nguồn vẫn cần được kiểm tra. |\n"
        f"| Safety & Security | Chưa kiểm thử tấn công (red-team).{' Mô hình gốc không từ chối yêu cầu có hại.' if cfg['uncensored_base'] else ''} |\n"
        "| Privacy | Chỉ dùng nội dung công khai; email và số điện thoại được che hoặc loại bỏ; tên người ký văn bản không được đưa vào; không có dữ liệu khách hàng, ticket hay hội thoại. |",
        "Bố cục tham khảo Model Card++ của NVIDIA. NVIDIA không chứng nhận hay bảo trợ mô hình này.",
    ]
    return "\n\n".join(out) + "\n"


def modelfile(cfg, gguf):
    from pipeline.data import SYSTEM

    return (
        f"FROM ./{gguf}\n"
        'TEMPLATE """{{- range .Messages }}<|im_start|>{{ .Role }}\n{{ .Content }}<|im_end|>\n{{ end }}<|im_start|>assistant\n'
        f'{cfg.get("generation_prefix", "")}"""\n'
        f'SYSTEM """{SYSTEM}"""\nPARAMETER stop "<|im_end|>"\nPARAMETER temperature 0.2\n'
    )


def drop_auto_bos(folder):
    """Stop the tokenizer from adding a BOS token by itself.

    Training and the benchmark feed the chat template's text alone. Some base tokenizers also prepend BOS, llama.cpp
    copies that rule into the GGUF file, and the packaged model then sees a prompt it was never trained on.
    """
    path = folder / "tokenizer.json"
    tok = json.loads(path.read_text("utf-8"))
    post = tok.get("post_processor") or {}
    steps = post["processors"] if post.get("type") == "Sequence" else [post] if post else []
    kept = [p for p in steps if p["type"] != "TemplateProcessing"]
    tok["post_processor"] = {"type": "Sequence", "processors": kept} if kept else None
    path.write_text(json.dumps(tok, ensure_ascii=False), "utf-8")
    path = folder / "tokenizer_config.json"
    path.write_text(json.dumps(json.loads(path.read_text("utf-8")) | {"add_bos_token": False}, indent=2), "utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--version", required=True)
    for flag in ("--adapter", "--data", "--base-report", "--tuned-report", "--out"):
        ap.add_argument(flag, type=Path, required=True)
    args = ap.parse_args()

    from pipeline.modeling import load_config, load_model, load_tokenizer

    cfg = load_config(args.config)
    cfg["adapter_only"] = bool(cfg.get("load_in_4bit"))
    args.out.mkdir(parents=True, exist_ok=True)
    summary = json.loads((args.adapter / "train_summary.json").read_text("utf-8"))
    base, tuned = (json.loads(p.read_text("utf-8")) for p in (args.base_report, args.tuned_report))
    stats = json.loads((args.data / "stats.json").read_text("utf-8"))

    if cfg["adapter_only"]:
        for f in args.adapter.iterdir():
            if f.name not in ("README.md", "train_summary.json"):
                shutil.copy2(f, args.out / f.name)
    else:
        import torch
        from peft import PeftModel

        tok = load_tokenizer(cfg)
        model = PeftModel.from_pretrained(load_model(cfg, torch.bfloat16), args.adapter).merge_and_unload()
        model.generation_config.do_sample = True
        model.generation_config.temperature = 0.2
        # GitHub release assets must stay under 2 GiB.
        model.save_pretrained(args.out, max_shard_size="1900MB")
        tok.save_pretrained(args.out)
        drop_auto_bos(args.out)
        prompt = tok.apply_chat_template([{"role": "user", "content": "x"}], tokenize=False, add_generation_prompt=True)
        cfg["generation_prefix"] = prompt.rsplit("<|im_start|>assistant\n", 1)[-1]
        (args.out / "Modelfile").write_text(modelfile(cfg, f"{cfg['name']}-Q4_K_M.gguf"), "utf-8")

    for name in OWN_LICENSES:
        shutil.copy2(ROOT / name, args.out / name)
    for src, dst in BASE_LICENSE_FILES[cfg["license"]].items():
        shutil.copy2(ROOT / "licenses" / src, args.out / dst)
    (args.out / "NOTICE").write_text(notice(cfg), "utf-8")
    (args.out / "README.md").write_text(card(cfg, args.version, summary, stats, base, tuned), "utf-8")
    (args.out / "training.json").write_text(
        json.dumps({"config": cfg, "run": summary, "data": stats}, indent=1), "utf-8"
    )
    (args.out / "benchmark.json").write_text(
        json.dumps({"base": base, "tuned": tuned}, ensure_ascii=False, indent=1), "utf-8"
    )


def write_checksums(folder):
    lines = []
    for f in sorted(folder.iterdir()):
        if f.is_file() and f.name != "SHA256SUMS":
            with open(f, "rb") as h:
                lines.append(f"{hashlib.file_digest(h, 'sha256').hexdigest()}  {f.name}\n")
    (folder / "SHA256SUMS").write_text("".join(lines), "utf-8")


if __name__ == "__main__":
    main()
