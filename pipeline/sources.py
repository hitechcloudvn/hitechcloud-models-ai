"""Turn openly licensed Vietnamese sources into the versioned corpus in data/gov, or the full dataset.

Usage: python -m pipeline.sources --raw DIR [--download] [--full OUT]     (needs: pip install duckdb)

Steps: acquire -> check licence -> parse -> clean -> structure (document > article) -> version.
Only sources whose licence allows publishing a derived model are listed in SOURCES; the ones that
were looked at and left out, with the reason, are in REJECTED.
"""

import argparse
import collections
import csv
import gzip
import hashlib
import html
import json
import multiprocessing
import random
import re
import shutil
import time
import unicodedata
import urllib.request
from pathlib import Path

from pipeline.data import EMAIL, GOV, PHONE, build_gov, held_out, load_gov

HUB = "https://huggingface.co/datasets"
SOURCES = {
    "legal": {
        "name": "th1nhng0/vietnamese-legal-documents",
        "revision": "8977887f17be2defae4c5171d55562e1cde7d695",
        "license": "CC-BY-4.0",
        "origin": "vbpl.vn, Cơ sở dữ liệu quốc gia về văn bản pháp luật",
        "files": ["data/metadata.parquet", "data/content.parquet"],
    },
    "codified": {
        "name": "tmquan/phapdien-moj-gov-vn",
        "revision": "a1b6860c821b7142ffe2385178af4e4bb6f86aff",
        "license": "CC-BY-4.0",
        "origin": "Bộ pháp điển Việt Nam, phapdien.moj.gov.vn, Bộ Tư pháp",
        "files": [f"documents-0000{i}-of-00007.parquet" for i in range(7)],
    },
    "procedures": {
        "name": "tmquan/dichvucong-gov-vn",
        "revision": "72bfb0f34d5cd7dd9974adeea627ca85693c9347",
        "license": "CC-BY-4.0",
        "origin": "Cổng Dịch vụ công Quốc gia, dichvucong.gov.vn",
        "files": ["procedures-00000-of-00001.parquet"],
    },
    "tax": {
        "name": "dichvucong.gdt.gov.vn",
        "url": "https://dichvucong.gdt.gov.vn/tthc/homelogin/",
        "revision": "2026-12-30",
        "license": "Cho phép phát hành lại khi ghi rõ nguồn",
        "origin": "Cổng dịch vụ công của Cục Thuế, Bộ Tài chính",
        "files": ["tax_portal.jsonl.gz"],
    },
    "geo": {
        "name": "chuongkt/vietnam-administrative-units",
        "revision": "6ba0af6990d5179b212f67c79935c3aa61a86261",
        "license": "CC-BY-4.0",
        "origin": "Đơn vị hành chính Việt Nam sau sắp xếp 2025, diachiviet.com",
        "files": ["data/xa-cu-moi.csv"],
    },
    "general": {
        "name": "CohereLabs/aya_dataset",
        "revision": "f9ea04583f02a8f86404ff6c58bf75fe637df8a2",
        "license": "Apache-2.0",
        "origin": "Aya Dataset, phần tiếng Việt do người bản ngữ viết",
        "files": ["data/train-00000-of-00001.parquet"],
    },
}
REJECTED = {
    "VLSP datasets": "chỉ cho nghiên cứu, phải ký thoả thuận sử dụng",
    "UIT datasets (ViQuAD, ViNewsQA, ...)": "chỉ cho nghiên cứu, phải ký thoả thuận sử dụng",
    "VTSNLP/instruct_general_dataset": "không ghi giấy phép",
    "VTSNLP/vietnamese_curated_dataset": "không ghi giấy phép; gồm báo chí và web còn bản quyền",
    "vinai/PhoMT, vinai/PhoST, vinai/RecGPT-datasets": "chỉ cho nghiên cứu hoặc phi thương mại",
    "tmquan/nso-gov-vn (Cục Thống kê)": "CC BY-NC, không cho dùng thương mại",
    "tmquan/anle-toaan-gov-vn, tmquan/cbba-toaan-gov-vn (án lệ, bản án)": "có thông tin cá nhân của đương sự",
    "hieunguyen1053/dichvucong, dichvucong_faqs": "không ghi giấy phép",
    "chinhphu.vn, mst.gov.vn, danang.gov.vn, moj.gov.vn và cổng tin tức .gov.vn khác": "tin bài có bản quyền, chưa có phép dùng để huấn luyện; văn bản pháp luật trên đó đã có trong các nguồn đang dùng",
    "www.gdt.gov.vn, phapluat.gov.vn, moit.gov.vn, sbv.gov.vn, vbpl.vn": "trang chặn truy cập tự động",
    "data.gov.vn, moh.gov.vn, moha.gov.vn, mae.gov.vn, customs.gov.vn, moet.gov.vn, hanoi.gov.vn, hochiminhcity.gov.vn": "không kết nối được khi thu thập",
}
NOTE = re.compile(
    r"\(Điều (\d+[a-zđ]?) (Bộ luật|Luật|Pháp lệnh|Nghị định|Nghị quyết|Quyết định|Thông tư liên tịch|Thông tư) số (\d\S*/\S+?)[,\s]"
)
# Part of a procedure, with its element id on the tax portal; the keys are the national columns.
PARTS = {
    "execution_steps": ("Trình tự thực hiện", "thuTuThucHien"),
    "execution_methods": ("Cách thức thực hiện", "cachThuchien"),
    "profile_components": ("Thành phần hồ sơ", "thanhPhanHoSo"),
    "requirements_conditions": ("Điều kiện thực hiện", "dieuKienThucHien"),
    "results": ("Kết quả thực hiện", "ketQuaThucHien"),
    "executing_agencies": ("Cơ quan thực hiện", "cqThucHien"),
    "target_objects": ("Đối tượng thực hiện", "doiTuongThucHien"),
    "legal_basis": ("Căn cứ pháp lý", "canCuPhapLy"),
}
CHANNELS = {"ONLINE": "Trực tuyến", "DIRECT": "Trực tiếp", "POSTAL": "Dịch vụ bưu chính"}
UNITS = {
    "DAY": "ngày",
    "WORKING_DAY": "ngày làm việc",
    "HOUR": "giờ",
    "WORKING_HOUR": "giờ làm việc",
    "MONTH": "tháng",
    "YEAR": "năm",
}
TAX_PAGES = GOV / "tax_portal.jsonl.gz"  # kept in the repository: the portal has no versions to download
KINDS = ("Luật", "Bộ luật", "Nghị định", "Thông tư")
SECTORS = [
    ("GOV-STAT", r"thống kê|kế hoạch và đầu tư"),
    ("GOV-EDU", r"giáo dục"),
    ("GOV-HEALTH", r"y tế"),
    ("GOV-ENV", r"môi trường"),
    ("GOV-FIN", r"tài chính|ngân hàng|kiểm toán"),
    ("GOV-ADMIN", r"nội vụ|tổ chức"),
    ("GOV-LAW", r"tư pháp|tòa án|thanh tra|kiểm sát"),
]
PROCEDURE = re.compile(r"thủ tục|hồ sơ|trình tự|cấp giấy|cấp lại|đăng ký", re.I)
SKIP_TITLE = re.compile(r"hiệu lực|thi hành|tổ chức thực hiện|trách nhiệm|sửa đổi|bãi bỏ|chuyển tiếp|bổ sung", re.I)
ARTICLE = re.compile(r"^Điều\s+(\d+[a-zđ]?)\s*[.:]\s*(.*)$")
PERSON = re.compile(
    r"\b(?:[ÔôBb](?:ng|à)) (?:[A-ZĐÀ-Ỹ][a-zà-ỹ]+ ){2,3}|sinh (?:năm|ngày) \d"
)  # named people in worked examples
HEADING = re.compile(r"^(?:Chương|CHƯƠNG|Mục|MỤC|Phần|PHẦN|PHỤ LỤC|Phụ lục|Nơi nhận)\b")


def plain_text(markup):
    markup = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", markup)
    markup = re.sub(r"\s+", " ", markup)
    markup = re.sub(r"(?i)</?(?:p|div|br|tr|li|h\d|table)\b[^>]*>", "\n", markup)
    text = html.unescape(re.sub(r"<[^>]+>", "", markup))
    lines = (re.sub(r"\s+", " ", unicodedata.normalize("NFC", x)).strip() for x in text.split("\n"))
    return [x for x in lines if x]


def articles(lines):
    """Yield (number, title, body) for every article that has its own title."""
    current = None
    for line in [*lines, "Nơi nhận"]:
        found = ARTICLE.match(line)
        if found or HEADING.match(line):
            if current:
                yield current[0], current[1], "\n".join(current[2])
            current = [found[1], found[2].strip(), []] if found else None
        elif current:
            current[2].append(line)


def usable(title, body, shortest=120, longest=750):
    return (
        8 <= len(title) <= 130
        and title[-1:] not in ":;,"
        and shortest <= len(body) <= longest
        and body[-1:] in ".!"
        and not SKIP_TITLE.search(title)
        and not EMAIL.search(body)
        and not PHONE.search(body)
        and not PERSON.search(body + " ")
        and "�" not in body
        and "..." not in body
    )


def sector(kind, field):
    for code, pattern in SECTORS:
        if re.search(pattern, field, re.I):
            return code
    return "GOV-LAW" if kind in ("Luật", "Bộ luật") else None


def documents(raw, where):
    import duckdb

    return duckdb.sql(f"""
        select m.id, so_ky_hieu, loai_van_ban, title, concat_ws(', ', nganh, linh_vuc), ngay_ban_hanh, content_html
        from '{raw}/metadata.parquet' m join '{raw}/content.parquet' c using (id)
        where tinh_trang_hieu_luc = 'Còn hiệu lực' and title not ilike '%sửa đổi%' and title not ilike '%bãi bỏ%'
          and {where}
        order by m.id
    """)


def legal(raw, per_sector, rng):
    rows = documents(
        raw,
        f"""loai_van_ban in {KINDS} and pham_vi is distinct from 'Địa phương'
            and try_cast(right(ngay_ban_hanh, 4) as int) >= 2018""",
    ).fetchall()
    pools, seen = collections.defaultdict(list), set()
    for doc_id, number, kind, title, field, date, markup in rows:
        code = sector(kind, field)
        if not code or not number:
            continue
        for article, heading, body in articles(plain_text(markup)):
            key = hashlib.sha256(body.encode()).hexdigest()
            if not usable(heading, body) or key in seen:
                continue
            seen.add(key)
            topic = "GOV-PROC" if PROCEDURE.search(heading) else code
            pools[topic].append(
                {"set": topic, "doc_id": doc_id, "doc": f"{kind} số {number}", "doc_title": title, "date": date,
                 "article": article, "title": heading.rstrip("."), "text": body}
            )  # fmt: skip
    print("documents", len(rows), "usable articles", {k: len(v) for k, v in sorted(pools.items())})
    picked = []
    for code in sorted(pools):
        rng.shuffle(pools[code])
        per_doc = collections.Counter()
        chosen = []
        for a in pools[code]:  # at most three articles per document, for variety
            if per_doc[a["doc_id"]] < 3 and len(chosen) < per_sector:
                per_doc[a["doc_id"]] += 1
                chosen.append(a)
        picked += chosen
    return picked


def body_key(body):
    return hashlib.sha256(re.sub(r"\W+", "", body).lower().encode()).digest()[:12]


def part_of_articles(job):
    raw, part, parts = job
    kinds = (*KINDS, "Pháp lệnh", "Nghị quyết", "Quyết định", "Thông tư liên tịch", "Chỉ thị")
    rows = documents(raw, f"loai_van_ban in {kinds} and hash(m.id) % {parts} = {part}").fetchall()
    return [
        {"set": "GOV-PROC" if PROCEDURE.search(heading) else sector(kind, field) or "GOV-OTHER", "doc_id": doc_id,
         "doc": f"{kind} số {number}", "doc_title": title, "date": date,
         "article": article, "title": heading.rstrip("."), "text": body}
        for doc_id, number, kind, title, field, date, markup in rows
        if number
        for article, heading, body in articles(plain_text(markup))
        if usable(heading, body, 60, 4000)
    ]  # fmt: skip


def every_article(raw):
    """Every article of the documents in force, central and local. Read in parts: they do not fit in memory."""
    with multiprocessing.Pool(3) as pool:
        for rows in pool.imap(part_of_articles, [(raw, i, 24) for i in range(24)]):
            yield from rows


def codified(raw):
    """Articles of the official codification of the law, which holds only provisions in force."""
    import duckdb

    rows = duckdb.sql(f"""
        select record_id, topic_title_vi, article_title, source_note_text, content_text
        from '{raw}/documents-*.parquet' order by record_id
    """).fetchall()
    for key, topic, heading, note, body in rows:
        found = NOTE.match(note or "")
        heading = re.sub(r"^Điều [\w.]+\. ", "", unicodedata.normalize("NFC", heading or "")).strip()
        body = "\n".join(plain_text(html.escape(body or "").replace("\n", "<br>")))
        if found and usable(heading, body, 60, 4000):
            yield {"set": "GOV-PROC" if PROCEDURE.search(heading) else sector(found[2], topic) or "GOV-OTHER",
                   "doc_id": key, "doc": f"{found[2]} số {found[3]}", "doc_title": topic, "date": "",
                   "article": found[1], "title": heading.rstrip("."), "text": body}  # fmt: skip


def methods_text(value):
    """Rewrite the portal's codes, e.g. "ONLINE — 5 WORKING_DAY — note", in Vietnamese."""
    lines = []
    for line in value.split("\n"):
        where, _, rest = line.partition(" — ")
        rest = re.sub(
            r"\b(\d+) (WORKING_DAY|WORKING_HOUR|DAY|HOUR|MONTH|YEAR)S?\b", lambda m: f"{m[1]} {UNITS[m[2]]}", rest
        )
        lines.append(f"- {CHANNELS[where]}: {rest.strip(' —')}" if where in CHANNELS and rest.strip(" —") else line)
    return "\n".join(lines)


def procedures(raw):
    """Administrative procedures, one row per part. The tax authority's own page wins over the national copy."""
    import duckdb

    found = {}
    columns = ", ".join(PARTS)
    query = (
        f"select code, procedure_name, {columns} from '{raw}/procedures-00000-of-00001.parquet' order by code, doc_name"
    )
    for code, name, *values in duckdb.sql(query).fetchall():
        values[1] = methods_text(values[1] or "")
        found.setdefault(code, (name, [html.escape(v or "").replace("\n", "<br>") for v in values]))
    with gzip.open(TAX_PAGES, "rt", encoding="utf-8") as f:
        for page in map(json.loads, f):
            blocks = dict(re.findall(r'(?s)<div id="(\w+)"[^>]*>(.*?)</div>\s*</div>', page["html"]))
            name = " ".join(plain_text(re.search(r"(?s)<h4[^>]*>(.*?)</h4>", page["html"])[1]))
            found[page["code"]] = (name, [blocks.get(tag, "") for _, tag in PARTS.values()])
    for code, (name, values) in sorted(found.items()):
        name = " ".join(unicodedata.normalize("NFC", name).split()).rstrip(".")
        if not 8 <= len(name) <= 220:
            continue
        for (part, _), value in zip(PARTS.values(), values, strict=True):
            body = "\n".join(plain_text(value))
            private = any(p.search(body + " ") for p in (EMAIL, PHONE, PERSON))
            if 15 <= len(body) <= 4000 and "Không có thông tin" not in body and "�" not in body and not private:
                yield {"set": "GOV-PROC", "doc_id": code, "doc": f"Thủ tục {code}", "part": part,
                       "title": name, "text": body}  # fmt: skip


def some_procedures(raw, count, rng):
    """At most two short parts per procedure; a quarter of them from the tax authority."""
    with gzip.open(TAX_PAGES, "rt", encoding="utf-8") as f:
        tax = {json.loads(line)["code"] for line in f}
    rows = [r for r in procedures(raw) if 60 <= len(r["text"]) <= 750]
    rng.shuffle(rows)
    per, picked = collections.Counter(), []
    room = {True: count // 4, False: count - count // 4}
    for r in rows:
        own = r["doc_id"] in tax
        if per[r["doc_id"]] < 2 and room[own]:
            per[r["doc_id"]] += 1
            room[own] -= 1
            picked.append(r)
    return picked


def fetch_tax_portal(raw):
    """Public procedure pages of the tax authority, one per second. The site asks reusers to name the source."""
    base = SOURCES["tax"]["url"]
    with urllib.request.urlopen(base + "tthc", timeout=30) as r:
        codes = re.findall(r"maTTHC=([\d.]+)", r.read().decode("utf-8"))
    import duckdb

    query = f"select code from '{raw}/procedures-00000-of-00001.parquet' where category_name = 'Thuế' order by 1"
    codes += [r[0] for r in duckdb.sql(query).fetchall()]
    pages = []
    for code in dict.fromkeys(codes):
        time.sleep(1)
        with urllib.request.urlopen(f"{base}chi-tiet-tthc?maTTHC={code}", timeout=30) as r:
            page = r.read().decode("utf-8")
        if 'id="maTTHC"' in page:
            start = page.index('<h4 class="mb-4')
            pages.append(json.dumps({"code": code, "html": page[start:]}, ensure_ascii=False) + "\n")
    TAX_PAGES.write_bytes(gzip.compress("".join(pages).encode(), 9, mtime=0))


def write_full(raw, out, manifest):
    """The full dataset: articles for pre-training and retrieval, chat rows for fine-tuning."""
    held = held_out(load_gov())
    rows, seen = [], set()
    for r in (*sorted(every_article(raw), key=lambda r: r["doc_id"]), *codified(raw)):
        if (key := body_key(r["text"])) not in seen:
            seen.add(key)
            rows.append(r)
    rows += [*procedures(raw), *geo(raw), *general(raw)]
    train, _ = build_gov(rows, held)
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, key, items in (("corpus", "set", rows), ("sft-train", "task", train)):
        path = out / f"{name}.jsonl.gz"
        digest = hashlib.sha256()  # of the uncompressed rows: gzip output depends on the zlib version
        with gzip.GzipFile(path, "wb", 6, mtime=0) as f:
            for r in items:
                line = json.dumps(r, ensure_ascii=False).encode() + b"\n"
                digest.update(line)
                f.write(line)
        counts = dict(sorted(collections.Counter(r[key] for r in items).items()))
        files[path.name] = {"rows": len(items), "counts": counts, "sha256_uncompressed": digest.hexdigest()}
    info = {k: v for k, v in manifest.items() if k not in ("sha256", "counts")}
    info |= {"files": files, "held_out_documents": sorted(held)}
    (out / "MANIFEST.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", "utf-8")
    shutil.copy(GOV / "DATASET_CARD.md", out / "README.md")
    print(json.dumps(files, indent=1))
    expected = json.loads((GOV / "FULL.json").read_text("utf-8"))["sha256_uncompressed"]
    if files["sft-train.jsonl.gz"]["sha256_uncompressed"] != expected:
        raise SystemExit("the result differs from FULL.json; update that file if the change is intended")


def geo(raw, count=None, rng=None):
    with open(raw / "xa-cu-moi.csv", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["quan_huyen_cu"]]
    old = collections.defaultdict(list)
    for r in rows:
        old[r["ten_xa_cu"], r["quan_huyen_cu"], r["tinh_cu"]].append([r["ten_xa_moi"], r["ten_tinh"], r["pham_vi"]])
    keys = sorted(old)
    return [
        {"set": "GOV-GEO", "old": k[0], "district": k[1], "province": k[2], "new": old[k]}
        for k in (rng.sample(keys, count) if count else keys)
    ]


def general(raw, count=None, rng=None):
    import duckdb

    rows = duckdb.sql(f"""
        select inputs, targets from '{raw}/train-00000-of-00001.parquet'
        where language = 'Vietnamese' and annotation_type = 'original-annotations' order by inputs, targets
    """).fetchall()
    good = []
    for q, a in rows:
        q, a = (unicodedata.normalize("NFC", x).strip() for x in (q, a))
        if 12 <= len(q) <= 400 and 60 <= len(a) <= 700 and not any(p.search(q + a) for p in (EMAIL, PHONE)):
            good.append({"set": "GENERAL", "q": q, "a": a})
    return rng.sample(good, count) if count else good


def download(url, path):
    for attempt in range(8):
        try:
            urllib.request.urlretrieve(url, path.with_suffix(".part"))
            path.with_suffix(".part").rename(path)
            return
        except OSError as error:  # the hub limits anonymous downloads for a while
            print(url, error, flush=True)
            time.sleep(30 * (attempt + 1))
    raise SystemExit(f"could not download {url}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--refresh-tax", action="store_true", help="fetch the tax portal pages again")
    ap.add_argument("--version", default="1.0.0")
    ap.add_argument("--full", type=Path, metavar="OUT", help="write the full dataset instead of data/gov")
    args = ap.parse_args()
    args.raw.mkdir(parents=True, exist_ok=True)
    if args.refresh_tax:
        fetch_tax_portal(args.raw)
    for src in SOURCES.values():
        src["sha256"] = {}
        for file in src["files"]:
            path = TAX_PAGES if "url" in src else args.raw / Path(file).name
            if args.download and not path.exists():
                download(f"{HUB}/{src['name']}/resolve/{src['revision']}/{file}", path)
            with open(path, "rb") as f:
                src["sha256"][file] = hashlib.file_digest(f, "sha256").hexdigest()
    if args.full:
        write_full(args.raw, args.full, json.loads((GOV / "MANIFEST.json").read_text("utf-8")))
        return
    rng = random.Random(20261230)
    rows = [
        *legal(args.raw, 130, rng),
        *some_procedures(args.raw, 280, rng),
        *geo(args.raw, 260, rng),
        *general(args.raw, 450, rng),
    ]
    blob = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode()
    GOV.mkdir(parents=True, exist_ok=True)
    (GOV / "corpus.jsonl.gz").write_bytes(gzip.compress(blob, 9, mtime=0))
    manifest = {
        "version": args.version,
        "sha256": hashlib.sha256(blob).hexdigest(),
        "counts": dict(sorted(collections.Counter(r["set"] for r in rows).items())),
        "sources": SOURCES,
        "rejected": REJECTED,
    }
    (GOV / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(json.dumps(manifest["counts"]))


if __name__ == "__main__":
    main()
