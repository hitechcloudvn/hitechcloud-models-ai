"""Refresh every number, chart and example in the documentation from the published releases.

Usage: python docs/tools/report.py [VERSION ...]      (newest first; default: VERSION, then 1.0.0)
Then:  node docs/tools/deck.js                        (rebuilds the presentation)

Nothing is typed by hand: scores and answers are read from each release's benchmark.json.
"""

import html
import json
import re
import sys
import textwrap
import urllib.error
import urllib.request
from pathlib import Path

import yaml

DOCS = Path(__file__).parents[1]
ROOT = DOCS.parent
RELEASES = "https://github.com/hitechcloudvn/hitechcloud-models-ai/releases"
ORDER = [
    "hitechcloud-assistant-1.7b", "hitechcloud-assistant-4b", "hitechcloud-assistant-6b-experimental",
    "hitechcloud-assistant-8b-experimental", "hitechcloud-open-0.5b", "hitechcloud-open-1.5b", "hitechcloud-open-2b",
    "llama-hitechcloud-open-3b",
]  # fmt: skip
SHOWCASE_MODEL = "hitechcloud-assistant-1.7b"
# Questions shown as examples. The last one is a mistake of the tuned model, kept on purpose.
SHOWCASE = [
    ("Trả lời theo tài liệu, có nguồn", "grounded", "HiTechCloud HealthCare Clinic – Phần mềm quản lý trung tâm tâm lý là gì?"),
    ("Nói rõ khi tài liệu không có câu trả lời", "abstain", "HiTechCloud Emergency Dispatch – Tổng đài và bản đồ điều phối cấp cứu là gì?"),
    ("Không bịa giá", "price", "HiTechCloud phần mềm quản lý trường mầm non giá bao nhiêu?"),
    ("Đọc thủ tục hành chính", "gov", "“Cấp giấy phép hoạt động bán buôn điện thuộc thẩm quyền cấp của Ủy ban nhân dân cấp tỉnh” nộp ở đâu và bao lâu thì xong?"),
    ("Chưa tốt: đường dẫn không tồn tại", "recall", "Bạn giải thích giúp mình HiTechCloud GovTech – Giải pháp Chính quyền số và cho mình xin link trang chính thức nhé."),
]  # fmt: skip
LABELS = {
    "grounded_f1": "Trả lời đúng theo tài liệu (F1)",
    "grounded_citation": "Ghi đúng nguồn",
    "abstain_correct": "Từ chối khi tài liệu không có câu trả lời",
    "price_no_invented_amount": "Không bịa giá",
    "gov_f1": "Đọc văn bản nhà nước (F1)",
    "gov_citation": "Trích đúng số hiệu và Điều",
    "gov_abstain_correct": "Từ chối khi văn bản không có câu trả lời",
    "gov_geo_f1": "Tra địa chỉ mới (F1)",
    "recall_invented_url": "Đưa đường dẫn không tồn tại ↓",
    "general_accuracy": "Kiến thức chung",
}
INK, MUTED, LINE, GRAY, BLUE = "#0b1f3a", "#52627a", "#dfe6ef", "#93a1b5", "#1f6fd6"
FONT = "'Segoe UI','Helvetica Neue',Arial,sans-serif"


def fetch(url, size_only=False):
    try:
        with urllib.request.urlopen(url, timeout=120) as r:
            return int(r.headers["Content-Length"]) if size_only else r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def gguf_size(url):
    """Size of the GGUF file, or of its parts when it was split for upload."""
    if size := fetch(url, size_only=True):
        return size
    total, i = 0, 0
    while part := fetch(f"{url}.part-{i:02d}", size_only=True):
        total, i = total + part, i + 1
    return total or None


def collect(versions):
    models, showcase = {}, []
    for slug in ORDER:
        cfg = yaml.safe_load((ROOT / f"configs/{slug}.yaml").read_text("utf-8"))
        entry = {"name": cfg["name"], "base_model": cfg["base_model"], "license": cfg["license"],
                 "experimental": cfg["experimental"], "uncensored": cfg["uncensored_base"], "version": None}  # fmt: skip
        for version in versions:
            base_url = f"{RELEASES}/download/{slug}-v{version}"
            blob = fetch(f"{base_url}/benchmark.json")
            if not blob:
                continue
            bench, run = json.loads(blob), json.loads(fetch(f"{base_url}/training.json"))["run"]
            entry |= {"version": version, "url": f"{RELEASES}/tag/{slug}-v{version}",
                      "base": bench["base"]["metrics"], "tuned": bench["tuned"]["metrics"], "n": bench["tuned"]["n"],
                      "steps": run["steps"], "epochs": run["epochs"], "tokens": run["tokens"],
                      "gguf_bytes": gguf_size(f"{base_url}/{cfg['name']}-Q4_K_M.gguf")}  # fmt: skip
            if slug == SHOWCASE_MODEL:
                pairs = list(zip(bench["base"]["outputs"], bench["tuned"]["outputs"], strict=True))
                for title, task, question in SHOWCASE:
                    before, after = next(
                        p for p in pairs if p[0]["task"] == task and p[0]["question"].endswith(question)
                    )
                    showcase.append({"title": title, "question": question, "version": version,
                                     "before": before["output"].strip(), "after": after["output"].strip()})  # fmt: skip
            break
        models[slug] = entry
        print(entry["name"], entry["version"])
    return {"models": models, "showcase": showcase}


def number(x):
    return f"{int(x * 100 + 0.5 + 1e-9)}%"


def score_table(m):
    keys = [k for k in LABELS if k in m["tuned"]]
    rows = [f"| {LABELS[k]} | {m['n'][k]} | {number(m['base'][k])} | **{number(m['tuned'][k])}** |" for k in keys]
    return "\n".join(["| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |", "|---|---:|---:|---:|", *rows])


def text(x, y, s, size=15, fill=INK, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(s)}</text>'


def svg(w, h, label, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}" '
        f'font-family="{FONT}"><rect width="{w}" height="{h}" rx="16" fill="#ffffff" stroke="{LINE}"/>{"".join(body)}</svg>\n'
    )


def scores_svg(models):
    """Before and after for the three jobs that matter most; one row per model."""
    panels = ["grounded_f1", "abstain_correct", "price_no_invented_amount"]
    titles = ["Trả lời đúng theo tài liệu", "Từ chối khi thiếu thông tin", "Không bịa giá"]
    rows = [m for m in models.values() if m["version"]]
    left, width, gap, top, step = 300, 235, 65, 150, 42
    height = top + step * len(rows) + 50
    out = [text(32, 46, "Trước và sau tinh chỉnh", 24, weight=700),
           text(32, 74, "Cùng câu hỏi cho mô hình gốc và bản HiTechCloud. Càng gần 100% càng tốt.", 15, MUTED),
           f'<circle cx="980" cy="42" r="6" fill="{GRAY}"/>', text(994, 47, "Mô hình gốc", 14, MUTED),
           f'<circle cx="1090" cy="42" r="7" fill="{BLUE}"/>', text(1104, 47, "HiTechCloud", 14, MUTED)]  # fmt: skip
    for p, (key, title) in enumerate(zip(panels, titles, strict=True)):
        x0 = left + p * (width + gap)
        out.append(text(x0, 112, title, 15, weight=600))
        for tick in (0, 0.5, 1):
            x = x0 + tick * width
            out.append(f'<line x1="{x}" x2="{x}" y1="{top - 22}" y2="{height - 44}" stroke="{LINE}"/>')
            out.append(text(x, height - 24, number(tick), 12, MUTED, anchor="middle"))
        for i, m in enumerate(rows):
            y = top + i * step
            a, b = x0 + m["base"][key] * width, x0 + m["tuned"][key] * width
            out.append(f'<line x1="{a:.1f}" x2="{b:.1f}" y1="{y}" y2="{y}" stroke="{GRAY}" stroke-width="2"/>')
            out.append(f'<circle cx="{a:.1f}" cy="{y}" r="6" fill="{GRAY}" stroke="#fff" stroke-width="2"/>')
            out.append(f'<circle cx="{b:.1f}" cy="{y}" r="8" fill="{BLUE}" stroke="#fff" stroke-width="2"/>')
            out.append(text(x0 + width + 14, y + 5, number(m["tuned"][key]), 13, weight=600))
    for i, m in enumerate(rows):
        out.append(
            text(
                32,
                top + i * step + 5,
                m["name"].replace("HiTechCloud-", "").replace("-Experimental", " (thử nghiệm)"),
                15,
            )
        )
    return svg(1220, height, "Điểm trước và sau tinh chỉnh của từng mô hình", out)


def showcase_svg(items):
    """Two of the examples, as they were answered."""
    out, y = [text(32, 46, "Cùng một câu hỏi, hai câu trả lời", 24, weight=700)], 70
    for item in items:
        columns = [("Mô hình gốc", item["before"], "#f3f5f8", MUTED), ("HiTechCloud", item["after"], "#e8f1fd", BLUE)]
        wrapped = []
        for _, answer, _, _ in columns:
            lines = [x for line in answer.splitlines() for x in textwrap.wrap(re.sub(r"[*`]", "", line), 64)]
            wrapped.append(lines if len(lines) <= 9 else [*lines[:8], lines[8][:55] + " …"])
        height = 56 + 23 * max(map(len, wrapped))
        out.append(text(32, y + 28, item["question"], 16, weight=600))
        for i, (name, _, fill, ink) in enumerate(columns):
            x = 32 + i * 584
            out.append(f'<rect x="{x}" y="{y + 44}" width="568" height="{height}" rx="12" fill="{fill}"/>')
            out.append(text(x + 20, y + 72, name, 14, ink, 700))
            out += [text(x + 20, y + 98 + 23 * n, line, 15.5) for n, line in enumerate(wrapped[i])]
        y += height + 70
    return svg(1216, y + 4, "Ví dụ câu trả lời của mô hình gốc và bản HiTechCloud", out)


def quote(s):
    return "\n".join("> " + line if line.strip() else ">" for line in s.splitlines())


def fill_block(path, name, body):
    s = path.read_text("utf-8")
    pattern = re.compile(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", re.S)
    if not pattern.search(s):
        raise SystemExit(f"{path} has no {name} block")
    path.write_text(pattern.sub(lambda m: m[1] + body + "\n" + m[2], s), "utf-8")


def models_markdown(models):
    parts = []
    for m in models.values():
        status = "thử nghiệm" if m["experimental"] else "chính thức"
        head = f"### {m['name']}\n\nPhát triển từ `{m['base_model']}` · mô hình gốc theo {m['license']} · bản {status}"
        if not m["version"]:
            parts.append(f"{head}\n\nChưa phát hành.")
            continue
        size = f" · GGUF Q4 {m['gguf_bytes'] / 1e9:.1f} GB" if m["gguf_bytes"] else ""
        parts.append(
            f"{head}{size}\n\n[Tải v{m['version']}]({m['url']})\n\n{score_table(m)}\n\n"
            f"Đã học {m['tokens']:,} token trong {m['steps']} bước ({m['epochs']} epoch).".replace(",", ".")
        )
    return "\n\n".join(parts)


def main():
    major, minor, patch = (ROOT / "VERSION").read_text().strip().split(".")
    # Newest first: a single model can have a patch release above VERSION.
    patches = [f"{major}.{minor}.{int(patch) + i}" for i in (3, 2, 1, 0)]
    versions = sys.argv[1:] or [*patches, "1.0.0"]
    results = collect(versions)
    manifest = json.loads(fetch(f"{RELEASES}/download/gov-dataset-v1.0.0/MANIFEST.json"))
    results["dataset"] = {k: {"rows": v["rows"], "counts": v["counts"]} for k, v in manifest["files"].items()}
    (DOCS / "data/results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n", "utf-8")

    (ROOT / "assets/scores.svg").write_text(scores_svg(results["models"]), "utf-8")
    (ROOT / "assets/showcase.svg").write_text(showcase_svg(results["showcase"][1:4]), "utf-8")
    fill_block(DOCS / "MODELS.md", "models", models_markdown(results["models"]))
    fill_block(DOCS / "SHOWCASE.md", "showcase", "\n\n".join(
        f"## {i}. {s['title']}\n\n**Câu hỏi:** {s['question']}\n\n**Mô hình gốc**\n\n{quote(s['before'])}\n\n"
        f"**HiTechCloud**\n\n{quote(s['after'])}" for i, s in enumerate(results["showcase"], 1)))  # fmt: skip
    links = [
        f"[{m['name'].replace('HiTechCloud-', '')} v{m['version']}]({m['url']})"
        for m in results["models"].values()
        if m["version"]
    ]
    fill_block(ROOT / "README.md", "downloads", "Đã phát hành: " + " · ".join(links))


if __name__ == "__main__":
    main()
