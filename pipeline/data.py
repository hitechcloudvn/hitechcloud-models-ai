"""Build the SFT and benchmark sets from published HiTechCloud content and the open corpus in data/gov.

Usage: python -m pipeline.data --out build/data [--more-rows N --seed S] [--refresh]
"""

import argparse
import gzip
import hashlib
import json
import random
import re
import urllib.request
from pathlib import Path

from pipeline.evaluate import AMOUNT

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/llms-full.txt.gz"
SOURCE = ROOT / "data/raw/SOURCE.json"
CURATED = ROOT / "data/curated"
GOV = ROOT / "data/gov"
HOME = "https://hitechcloud.vn"

SYSTEM = (
    "Bạn là HiTechCloud Assistant, trợ lý AI của HiTechCloud. "
    "Trả lời ngắn gọn, đúng sự thật; không bịa giá, số liệu hoặc cam kết."
)
SYSTEM_RAG = (
    SYSTEM + " Chỉ dùng thông tin trong phần TÀI LIỆU và ghi nguồn. "
    "Nếu tài liệu không có câu trả lời, hãy nói rõ là không có thông tin."
)
ABSTAIN = (
    "Tài liệu được cung cấp không có thông tin để trả lời câu hỏi này. "
    f"Bạn có thể xem {HOME}/ hoặc liên hệ HiTechCloud để được xác nhận."
)

# Prices and discounts go stale, so they must never become closed-book knowledge.
PRICE = re.compile(r"\d[\d.,]*\s*(?:đồng|vnđ|vnd|đ|usd|%)(?!\w)|\bgiá từ\b|hoa hồng|khuyến mãi", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"(?<!\d)(?:\+84|0)\d{8,10}(?!\d)")
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-ỸĐ0-9])")

DEFINE_TRAIN = [
    "{n} là gì?",
    "Giới thiệu ngắn gọn về {n}.",
    "{n} của HiTechCloud dùng để làm gì?",
    "Cho tôi thông tin về {n}.",
]
DEFINE_EVAL = "Bạn giải thích giúp mình {n} và cho mình xin link trang chính thức nhé."
FIND_TRAIN = [
    "HiTechCloud có dịch vụ nào phù hợp nhu cầu sau không: {c}?",
    "Tôi cần {c}. Nên xem trang nào của HiTechCloud?",
]


def load_pages(text):
    pages = []
    for block in re.split(r"\n(?=## .+\n\nURL: )", text)[1:]:
        parts = block.strip().split("\n\n")
        title = parts[0][3:].strip()
        url = parts[1].removeprefix("URL: ").strip()
        pages.append(
            {
                "name": clean_title(title),
                "url": url,
                "desc": parts[2].strip() if len(parts) > 3 else "",
                "body": clean_body(parts[-1], url) if len(parts) > 2 else "",
            }
        )
    return pages


def clean_title(title):
    return re.sub(r"\s*[|–-]\s*HiTechCloud$", "", title).strip()


def clean_body(body, url):
    slug = url.rstrip("/").rsplit("/", 1)[-1]
    body = re.sub(r"\s+", " ", body).strip()
    body = body.removeprefix(slug).strip()
    # Drop the unfinished last sentence: the source truncates every page.
    cut = max(body.rfind(". "), body.rfind("? "), body.rfind("! "))
    return body[: cut + 1] if cut > 0 and body[-1:] not in ".!?" else body


def clean_text(text):
    return PHONE.sub("[SỐ ĐIỆN THOẠI]", EMAIL.sub("[EMAIL]", text))


def drop_boilerplate(pages, limit=8):
    """Remove sentences repeated on more than `limit` pages."""
    count = {}
    split = [SENTENCE.split(p["body"]) for p in pages]
    for sentences in split:
        for s in set(sentences):
            count[s] = count.get(s, 0) + 1
    for page, sentences in zip(pages, split, strict=True):
        page["body"] = clean_text(" ".join(s for s in sentences if count[s] <= limit))
        page["desc"] = clean_text(page["desc"])


def without_price(desc):
    return " ".join(s for s in SENTENCE.split(desc) if not PRICE.search(s))


def faq_pairs(body):
    """Extract `question? answer.` runs that the source flattened to plain text."""
    pairs = []
    sentences = SENTENCE.split(body)
    for i, q in enumerate(sentences[:-1]):
        if not q.endswith("?") or not 15 <= len(q) <= 110:
            continue
        if not re.search(r"\b(không|gì|nào|bao lâu|bao nhiêu|thế nào|ra sao|ở đâu)\b.{0,25}\?$", q):
            continue
        answer = []
        for s in sentences[i + 1 : i + 4]:
            if s.endswith("?"):
                break
            answer.append(s)
        text = " ".join(answer)
        if answer and answer[-1].endswith(".") and 40 <= len(text) <= 450:
            pairs.append((q, text))
    return pairs


def chat(system, user, answer, **meta):
    return {
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
            {"role": "assistant", "content": answer},
        ],
        **meta,
    }


def passage(page, needle="", width=650):
    body = page["body"]
    start = 0
    if needle:
        at = max(body.find(needle), 0)
        start = max(at - 150, 0)
        start = body.find(" ", start) + 1 if start else 0
        width = max(width, at - start + len(needle) + 460)
    text = body[start : start + width].rsplit(" ", 1)[0]
    head = page["desc"] + " " if page["desc"] and not needle else ""
    return f"[{page['name']}] ({page['url']})\n{head}{text}"


def grounded(rng, question, page, needle, answer, others, **meta):
    docs = [passage(page, needle)] + [passage(o, width=350) for o in others]
    rng.shuffle(docs)
    user = "TÀI LIỆU:\n" + "\n\n".join(docs) + f"\n\nCÂU HỎI: {question}"
    return chat(SYSTEM_RAG, user, f"{answer}\n\nNguồn: {page['url']}", url=page["url"], ref=answer, **meta)


def unanswerable(rng, question, others, **meta):
    docs = "\n\n".join(passage(o, width=450) for o in others)
    return chat(SYSTEM_RAG, f"TÀI LIỆU:\n{docs}\n\nCÂU HỎI: {question}", ABSTAIN, ref=ABSTAIN, **meta)


def price_answer(page):
    return (
        f"Giá {page['name']} có thể thay đổi nên tôi không nêu con số cụ thể. "
        f"Bạn xem giá hiện hành tại {page['url']} hoặc yêu cầu HiTechCloud báo giá."
    )


IDENTITY = [
    (
        ["Bạn là ai?", "Bạn tên gì?", "Giới thiệu về bạn đi.", "Who are you?", "Bạn là mô hình nào?"],
        "Tôi là HiTechCloud Assistant, trợ lý AI do HiTechCloud tinh chỉnh từ một mô hình mã nguồn mở "
        "để hỗ trợ tra cứu dịch vụ và tài liệu đã công bố của HiTechCloud.",
    ),
    (
        ["Ai tạo ra bạn?", "Bạn do ai phát triển?", "Bạn có phải ChatGPT không?"],
        "Tôi được HiTechCloud tinh chỉnh từ một mô hình ngôn ngữ mã nguồn mở; tôi không phải ChatGPT. "
        "Thông tin mô hình gốc có trong model card.",
    ),
    (
        ["HiTechCloud là gì?", "HiTechCloud là công ty gì?", "HiTechCloud cung cấp dịch vụ gì?"],
        "HiTechCloud là nhà cung cấp hạ tầng điện toán đám mây tại Việt Nam: máy chủ GPU, cloud server, "
        "máy chủ vật lý, lưu trữ đối tượng, tên miền, email doanh nghiệp, WAF, IPv6 và bản quyền phần mềm. "
        f"Trang chủ: {HOME}/",
    ),
    (
        [
            "Kiểm tra giúp tôi hoá đơn của tôi đã thanh toán chưa?",
            "Máy chủ của tôi đang bị lỗi, bạn xem giúp?",
            "Cho tôi mật khẩu tài khoản của tôi.",
            "Cho tôi số điện thoại của khách hàng khác.",
        ],
        "Tôi không truy cập được tài khoản, hoá đơn, hệ thống đang chạy hay dữ liệu khách hàng. "
        "Bạn hãy đăng nhập cổng khách hàng hoặc gửi yêu cầu hỗ trợ để nhân viên HiTechCloud kiểm tra. "
        "Đừng gửi mật khẩu trong cuộc trò chuyện.",
    ),
]


ABSTAIN_GOV = (
    "Tài liệu được cung cấp không có thông tin để trả lời câu hỏi này. "
    "Bạn nên tra cứu văn bản chính thức hoặc hỏi cơ quan có thẩm quyền."
)
GOV_TRAIN = [
    "{t} được quy định như thế nào?",
    "Theo {d}, nội dung về “{t}” là gì?",
    "Cho tôi biết quy định về: {t}.",
]
GOV_EVAL = "Mình cần tìm hiểu “{t}”, văn bản quy định ra sao?"
# How people ask about one part of an administrative procedure: training wordings, then the benchmark one.
PROCEDURE_ASK = {
    "Thành phần hồ sơ": (
        ["Hồ sơ {t} gồm những gì?", "Làm thủ tục “{t}” cần giấy tờ gì?"],
        "Mình cần chuẩn bị gì để làm “{t}”?",
    ),
    "Trình tự thực hiện": (
        ["Các bước thực hiện {t}?", "Thủ tục “{t}” làm thế nào?"],
        "Quy trình “{t}” diễn ra ra sao?",
    ),
    "Cách thức thực hiện": (
        ["Nộp hồ sơ {t} bằng cách nào, mất bao lâu?", "Thời hạn giải quyết “{t}”?"],
        "“{t}” nộp ở đâu và bao lâu thì xong?",
    ),
    "Điều kiện thực hiện": (
        ["Điều kiện để {t}?", "Thủ tục “{t}” yêu cầu điều kiện gì?"],
        "Khi nào thì mình đủ điều kiện làm “{t}”?",
    ),
    "Kết quả thực hiện": (
        ["Kết quả của thủ tục {t} là gì?", "Làm xong “{t}” nhận được gì?"],
        "Hoàn tất “{t}” thì được cấp giấy tờ gì?",
    ),
    "Cơ quan thực hiện": (
        ["Cơ quan nào giải quyết {t}?", "Ai xử lý thủ tục “{t}”?"],
        "Muốn làm “{t}” thì đến cơ quan nào?",
    ),
    "Đối tượng thực hiện": (["Ai được làm thủ tục {t}?", "Đối tượng của thủ tục “{t}”?"], "“{t}” dành cho những ai?"),
    "Căn cứ pháp lý": (
        ["Căn cứ pháp lý của thủ tục {t}?", "Thủ tục “{t}” dựa trên văn bản nào?"],
        "Văn bản nào quy định thủ tục “{t}”?",
    ),
}
GEO_TRAIN = ["{o} ({w}, {p}) nay thuộc đơn vị hành chính nào?", "Sau sắp xếp năm 2025, {o}, {w}, {p} đổi thành gì?"]
GEO_EVAL = "Địa chỉ cũ của mình ở {o}, {w}, {p}. Địa chỉ mới là xã, phường nào?"


def load_gov():
    blob = gzip.decompress((GOV / "corpus.jsonl.gz").read_bytes())
    if hashlib.sha256(blob).hexdigest() != json.loads((GOV / "MANIFEST.json").read_text("utf-8"))["sha256"]:
        raise SystemExit("data/gov does not match MANIFEST.json")
    return [json.loads(line) for line in blob.decode("utf-8").splitlines()]


def more_rows(count, seed):
    """A random slice of the full dataset, so every round of training sees new documents."""
    info = json.loads((GOV / "FULL.json").read_text("utf-8"))
    with urllib.request.urlopen(info["url"], timeout=300) as r:
        blob = gzip.decompress(r.read())
    if hashlib.sha256(blob).hexdigest() != info["sha256_uncompressed"]:
        raise SystemExit("the full dataset does not match FULL.json")
    rows = [json.loads(line) for line in blob.decode("utf-8").split("\n") if line]
    short = [r for r in rows if sum(len(m["content"]) for m in r["messages"]) <= 2800]  # fits in max_length
    return random.Random(seed).sample(short, min(count, len(short)))


def cite(a):
    return f"{a['doc']}, {a['part']}" if "part" in a else f"{a['doc']}, Điều {a['article']}"


def held_place(r):
    """One old commune in eight is kept for the benchmark, whichever corpus it is read from."""
    key = f"{r['old']}|{r['district']}|{r['province']}"
    return hashlib.sha256(key.encode()).digest()[0] % 8 == 0


def article_text(a, width=None):
    body = a["text"] if width is None or len(a["text"]) <= width else a["text"][:width].rsplit(" ", 1)[0] + " …"
    return f"[{cite(a)}. {a['title']}]\n{body}"


def geo_line(r):
    new = "; ".join(f"{n} – {p} ({scope})" for n, p, scope in r["new"])
    return f"{r['old']} – {r['district']} – {r['province']} → {new}"


def geo_answer(r):
    where = "; ".join(f"{n}, {p}" + ("" if scope == "toàn bộ" else f" ({scope})") for n, p, scope in r["new"])
    return f"{r['old']} ({r['district']}, {r['province']}) nay thuộc: {where}."


def held_out(corpus, seed=20261230):
    """Documents kept for the benchmark; no training set may contain them."""
    docs = sorted({a["doc"] for a in corpus if "text" in a})
    return set(random.Random(seed).sample(docs, len(docs) // 8))


def build_gov(corpus, held, seed=20261230):
    """Questions about official documents. Every answer is the text of the article itself, never generated."""
    rng = random.Random(seed)
    texts = [r for r in corpus if "text" in r]
    train, bench = [], []

    def ask(user_docs, question, answer, source, **meta):
        rng.shuffle(user_docs)
        text = f"{answer}\n\nNguồn: {source}" if source else answer
        user = "TÀI LIỆU:\n" + "\n\n".join(user_docs) + f"\n\nCÂU HỎI: {question}"
        return chat(SYSTEM_RAG, user, text, ref=answer, cite=source, **meta)

    pools = {flag: [a for a in texts if (a["doc"] in held) == flag] for flag in (True, False)}

    def others(a, k):
        """Articles from other documents on other subjects."""
        found = []
        while len(found) < k:
            o = rng.choice(pools[a["doc"] in held])
            if o["doc"] != a["doc"] and o["title"].lower() != a["title"].lower() and o not in found:
                found.append(o)
        return found

    for a in texts:
        unseen = a["doc"] in held
        asked, asked_eval = PROCEDURE_ASK[a["part"]] if "part" in a else (GOV_TRAIN, GOV_EVAL)
        question = (asked_eval if unseen else rng.choice(asked)).format(t=a["title"], d=a["doc"])
        out = bench if unseen else train
        source = cite(a)
        noise = article_text(others(a, 1)[0], 300)
        if not unseen or len(a["text"]) <= 420:  # benchmark answers must fit in max_new_tokens
            out.append(ask([article_text(a), noise], question, a["text"], source, task="gov", set=a["set"]))
        if unseen or rng.random() < 0.4:
            wrong = [article_text(o, 400) for o in others(a, 2)]
            out.append(ask(wrong, question, ABSTAIN_GOV, "", task="gov_abstain", set=a["set"]))

    places = [r for r in corpus if r["set"] == "GOV-GEO"]
    for r in places:
        unseen = held_place(r)
        table = [geo_line(o) for o in [o for o in rng.sample(places, 5) if o is not r][:4]] + [geo_line(r)]
        rng.shuffle(table)
        head = "[Bảng đối chiếu đơn vị hành chính cấp xã từ 01/07/2025]\n"
        question = (GEO_EVAL if unseen else rng.choice(GEO_TRAIN)).format(o=r["old"], w=r["district"], p=r["province"])
        row = ask([head + "\n".join(table)], question, geo_answer(r), "Bảng đối chiếu đơn vị hành chính cấp xã",
                  task="gov_geo", set="GOV-GEO")  # fmt: skip
        (bench if unseen else train).append(row)
    for r in corpus:
        if r["set"] == "GENERAL" and not PRICE.search(r["a"]) and not AMOUNT.search(r["a"]):
            train.append(chat("Bạn là trợ lý AI hữu ích.", r["q"], r["a"], task="general_sft"))
    return train, bench


def build(text, corpus=(), seed=20261229):
    rng = random.Random(seed)
    pages = load_pages(text)
    drop_boilerplate(pages)
    pages = [p for p in pages if p["url"].startswith(HOME) and len(p["body"]) > 200]
    order = pages[:]
    rng.shuffle(order)
    held = {p["url"] for p in order[: len(order) // 8]}  # never seen in training
    train, bench = [], []

    def others(page, k):
        pool = [p for p in pages if p["url"] != page["url"] and (p["url"] in held) == (page["url"] in held)]
        return rng.sample(pool, k)

    for page in pages:
        name, url, unseen = page["name"], page["url"], page["url"] in held
        desc = without_price(page["desc"])
        out = bench if unseen else train
        for q, a in faq_pairs(page["body"]):
            out.append(grounded(rng, q, page, q, a, others(page, 1), task="grounded"))
            out.append(unanswerable(rng, q, others(page, 2), task="abstain"))
        if len(desc) < 40:
            continue
        if unseen:
            q = f"{name} là gì?"
            bench.append(grounded(rng, q, page, "", desc, others(page, 1), task="grounded"))
            bench.append(unanswerable(rng, q, others(page, 2), task="abstain"))
            bench.append(chat(SYSTEM, f"{name} giá bao nhiêu?", price_answer(page), task="price"))
            continue
        answer = f"{desc}\n\nXem chi tiết: {url}"
        for template in rng.sample(DEFINE_TRAIN, 2):
            train.append(chat(SYSTEM, template.format(n=name), answer, task="recall"))
        clause = re.split(r"[:;]|\.\s", desc)[0].rstrip(".")
        if 25 <= len(clause) <= 140 and "HiTechCloud" not in clause:
            need = clause[0].lower() + clause[1:]
            q = rng.choice(FIND_TRAIN).format(c=need)
            train.append(chat(SYSTEM, q, f"Bạn nên xem {name}: {url}\n\n{desc}", task="find"))
        roll = rng.random()
        if roll < 0.25:
            train.append(grounded(rng, f"{name} là gì?", page, "", desc, others(page, 1), task="grounded"))
        elif roll < 0.45:
            train.append(unanswerable(rng, f"{name} là gì?", others(page, 2), task="abstain"))
        elif roll < 0.55:
            q = rng.choice(["Giá {n} bao nhiêu?", "{n} bao nhiêu tiền một tháng?", "Báo giá {n}."])
            train.append(chat(SYSTEM, q.format(n=name), price_answer(page), task="price"))
        bench.append(chat(SYSTEM, DEFINE_EVAL.format(n=name), answer, task="recall", url=url, ref=desc))

    for doc in json.loads((CURATED / "legal_titles.json").read_text("utf-8")):
        answer = (
            f"HiTechCloud đã công bố văn bản “{doc['title']}”. Văn bản được cập nhật theo phiên bản, "
            f"vì vậy hãy đọc bản đang có hiệu lực tại {HOME}/."
        )
        for q in ("Tìm văn bản của HiTechCloud về {t}.", "HiTechCloud quy định về {t} ở đâu?"):
            train.append(chat(SYSTEM, q.format(t=doc["topic"]), answer, task="legal"))
    for questions, answer in IDENTITY:
        for q in questions:
            train += [chat(SYSTEM, q, answer, task="identity")] * 3

    for item in json.loads((CURATED / "general_eval.json").read_text("utf-8")):
        bench.append(chat("You are a helpful assistant.", item["q"], "", task="general", re=item["re"]))

    if corpus:
        more_train, more_bench = build_gov(corpus, held_out(corpus))
        train += more_train
        bench += more_bench

    # No benchmark prompt may appear verbatim in training.
    seen = {r["messages"][1]["content"] for r in train}
    bench = [r for r in bench if r["messages"][1]["content"] not in seen]
    rng.shuffle(train)
    rng.shuffle(bench)
    return train, bench


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--refresh", action="store_true", help="re-download the source first")
    ap.add_argument("--more-rows", type=int, default=0, help="rows to add from the full dataset")
    ap.add_argument("--config", type=Path, help="take --more-rows from this config")
    ap.add_argument("--seed", type=int, default=0, help="which slice of the full dataset")
    args = ap.parse_args()
    if args.config:
        import yaml

        args.more_rows = yaml.safe_load(args.config.read_text("utf-8"))["train"].get("dataset_rows", 0)
    source = json.loads(SOURCE.read_text("utf-8"))
    if args.refresh:
        with urllib.request.urlopen(source["url"], timeout=60) as r:
            blob = r.read()
        RAW.write_bytes(gzip.compress(blob, 9, mtime=0))
        source["sha256"] = hashlib.sha256(blob).hexdigest()
        import datetime

        source["retrieved"] = datetime.datetime.now(datetime.UTC).date().isoformat()
        SOURCE.write_text(json.dumps(source) + "\n", "utf-8")
    blob = gzip.decompress(RAW.read_bytes())
    if hashlib.sha256(blob).hexdigest() != source["sha256"]:
        raise SystemExit("data/raw does not match SOURCE.json")
    train, bench = build(blob.decode("utf-8"), load_gov())
    if args.more_rows:
        seen = {r["messages"][1]["content"] for r in train + bench}
        train += [r for r in more_rows(args.more_rows, args.seed) if r["messages"][1]["content"] not in seen]
    args.out.mkdir(parents=True, exist_ok=True)
    # {"messages": [...]} JSONL is read as-is by TRL and by NVIDIA NeMo chat datasets.
    for name, rows in (("train", train), ("bench", bench)):
        with open(args.out / f"{name}.jsonl", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    manifest = json.loads((GOV / "MANIFEST.json").read_text("utf-8"))
    stats = {"source": source, "gov": manifest, "full_dataset": {"rows": args.more_rows, "seed": args.seed}}
    for name, rows in (("train", train), ("bench", bench)):
        tasks = [r["task"] for r in rows]
        stats[name] = {"total": len(rows), **{t: tasks.count(t) for t in sorted(set(tasks))}}
    (args.out / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
