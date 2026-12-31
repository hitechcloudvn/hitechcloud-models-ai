// Builds docs/HiTechCloud-Models.pptx from docs/data/results.json (run report.py first).
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));

const DOCS = path.join(__dirname, "..");
const OUT = path.join(DOCS, "HiTechCloud-Models.pptx");
const { models, showcase, dataset } = JSON.parse(fs.readFileSync(path.join(DOCS, "data/results.json"), "utf8"));
const released = Object.values(models).filter((m) => m.version);
const main = models["hitechcloud-assistant-1.7b"];
const pct = (x) => `${Math.round(x * 100)}%`;
const vn = (n) => n.toLocaleString("de-DE");
const short = (m) => m.name.replace("HiTechCloud-", "").replace("-Experimental", " (TN)");

const COLORS = {
  dk1: "0B1F3A", lt1: "FFFFFF", dk2: "52627A", lt2: "EEF4FC", accent1: "1F6FD6", accent2: "93A1B5",
  accent3: "FFB547", accent4: "9A5B00", accent5: "0B1F3A", accent6: "C3D7F0", hlink: "FFB547", folHlink: "52627A",
};
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "HiTechCloud Models";
pres.author = "HiTechCloud";
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
const C = pres.SchemeColor;
const S = pres.ShapeType;

const title = (color) => ({ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.45, w: 12.1, h: 0.85, margin: 0, fontSize: 36, bold: true, color, align: "left", valign: "middle" }, text: "" } });
pres.defineSlideMaster({
  title: "COVER", background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.1, w: 6.6, h: 1.1, margin: 0, fontSize: 54, bold: true, color: C.background1, align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.35, w: 6.3, h: 1.3, margin: 0, fontSize: 24, color: C.accent6, align: "left", valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background1 },
  objects: [title(C.text1), { text: { text: "HiTechCloud Models", options: { x: 0.6, y: 6.98, w: 5, h: 0.3, margin: 0, fontSize: 11, color: C.text2 } } }],
  slideNumber: { x: 12.2, y: 6.98, w: 0.55, h: 0.3, fontSize: 11, color: C.text2, align: "right" },
});

function slide(section, heading, notes) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(heading, { placeholder: "title" });
  s.addNotes(notes);
  return s;
}
const text = (s, value, o) => s.addText(value, { isTextBox: true, margin: 0, fontSize: 16, color: C.text1, valign: "top", ...o });
const card = (s, x, y, w, h, color = C.background2) => s.addShape(S.roundRect, { x, y, w, h, rectRadius: 0.12, fill: { color }, line: { color, width: 0 }, objectName: "Card" });
const stat = (s, x, y, w, value, label, color = C.accent1) => {
  text(s, value, { x, y, w, h: 1.05, fontSize: 64, bold: true, color, valign: "middle" });
  text(s, label, { x, y: y + 1.15, w, h: 0.95, fontSize: 18 });
};
const plain = (v) => v.replace(/\*\*|`/g, "").replace(/\n\s*\n/g, "\n").replace(/[ \t]+\n/g, "\n");
const bars = (s, key, box, heading) =>
  s.addChart(pres.ChartType.bar, [
    { name: "Mô hình gốc", labels: released.map(short), values: released.map((m) => m.base[key]) },
    { name: "HiTechCloud", labels: released.map(short), values: released.map((m) => m.tuned[key]) },
  ], {
    ...box, barDir: "bar", barGapWidthPct: 45, chartColors: [C.accent2, C.accent1], valAxisMinVal: 0, valAxisMaxVal: 1, valAxisHidden: true,
    valGridLine: { style: "none" }, catGridLine: { style: "none" }, catAxisOrientation: "maxMin", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0%",
    dataLabelFontSize: 12, dataLabelColor: C.text1, dataLabelFontFace: "+mn-lt", catAxisLabelFontSize: 13, catAxisLabelColor: C.text1, catAxisLabelFontFace: "+mn-lt",
    showLegend: true, legendPos: "t", legendFontSize: 13, legendColor: C.text2, legendFontFace: "+mn-lt",
    showTitle: Boolean(heading), title: heading || "", titleFontSize: 16, titleColor: C.text1, titleFontFace: "+mn-lt", altText: heading || "Điểm theo tài liệu của từng mô hình",
  });
// The motif of the banner: a passage found in a document becomes an answer with its source.
function motif(s, x, y) {
  s.addShape(S.roundRect, { x, y, w: 2.1, h: 2.7, rectRadius: 0.14, fill: { color: C.background1 }, line: { color: C.background1, width: 0 } });
  [[0.35, 1.0], [0.72, 1.55], [0.96, 1.35], [1.85, 1.55], [2.1, 1.2]].forEach(([dy, w]) => s.addShape(S.roundRect, { x: x + 0.27, y: y + dy, w, h: 0.11, rectRadius: 0.05, fill: { color: C.accent6 }, line: { color: C.accent6, width: 0 } }));
  s.addShape(S.roundRect, { x: x + 0.18, y: y + 1.22, w: 1.74, h: 0.44, rectRadius: 0.08, fill: { color: C.accent3 }, line: { color: C.accent3, width: 0 } });
  s.addShape(S.line, { x: x + 1.92, y: y + 1.44, w: 0.75, h: 0, line: { color: C.accent3, width: 3 } });
  s.addShape(S.wedgeRoundRectCallout, { x: x + 2.67, y: y + 0.65, w: 2.2, h: 1.55, fill: { color: C.accent1 }, line: { color: C.accent1, width: 0 } });
  [[1.0, 1.7], [1.25, 1.35]].forEach(([dy, w]) => s.addShape(S.roundRect, { x: x + 2.92, y: y + dy, w, h: 0.11, rectRadius: 0.05, fill: { color: C.background1 }, line: { color: C.background1, width: 0 } }));
  s.addText("Có nguồn", { shape: S.roundRect, rectRadius: 0.17, x: x + 2.92, y: y + 1.6, w: 1.2, h: 0.36, margin: 0, align: "center", valign: "middle", fontSize: 13, bold: true, color: C.accent3, fill: { color: C.text1 } });
}
function compare(s, item, y, h, size = 16) {
  text(s, item.question, { x: 0.6, y, w: 12.1, h: 0.4, fontSize: 18, bold: true });
  [["Mô hình gốc", item.before, C.text2], ["HiTechCloud-Assistant-1.7B", item.after, C.accent1]].forEach(([name, answer, color], i) => {
    const x = 0.6 + i * 6.2;
    card(s, x, y + 0.6, 5.9, h);
    text(s, name, { x: x + 0.3, y: y + 0.82, w: 5.3, h: 0.35, bold: true, color });
    text(s, plain(answer), { x: x + 0.3, y: y + 1.3, w: 5.3, h: h - 0.9, fontSize: size });
  });
}

pres.addSection({ title: "Giới thiệu" });
{
  const s = pres.addSlide({ masterName: "COVER", sectionTitle: "Giới thiệu" });
  s.addText("HiTechCloud Models", { placeholder: "title" });
  s.addText("Trợ lý tiếng Việt chạy trên máy của bạn, trả lời theo tài liệu và ghi nguồn", { placeholder: "body" });
  motif(s, 7.75, 2.2);
  s.addNotes("Giới thiệu họ mô hình ngôn ngữ của HiTechCloud: làm được gì, bằng chứng, cách dùng và giới hạn.");
}
{
  const s = slide("Giới thiệu", "Mô hình gốc hay bịa khi không biết", `Số liệu của mô hình gốc ${main.base_model} trên bộ câu hỏi của dự án. Các mức giá trong ví dụ là do mô hình gốc bịa ra, không phải giá của HiTechCloud.`);
  stat(s, 0.6, 1.75, 4.2, pct(1 - main.base.abstain_correct), "số câu vẫn trả lời dù tài liệu không có thông tin", C.accent4);
  stat(s, 0.6, 4.25, 4.2, pct(1 - main.base.price_no_invented_amount), "số câu hỏi về giá nhận được con số bịa", C.accent4);
  card(s, 5.4, 1.75, 7.3, 4.75);
  text(s, showcase[2].question, { x: 5.75, y: 2.0, w: 6.6, h: 0.75, fontSize: 18, bold: true });
  text(s, plain(showcase[2].before), { x: 5.75, y: 2.85, w: 6.6, h: 2.75, fontSize: 16 });
  text(s, "Mọi mức giá ở trên đều do mô hình gốc bịa ra", { x: 5.75, y: 5.85, w: 6.6, h: 0.4, fontSize: 16, bold: true, color: C.accent4 });
}
{
  const s = slide("Giới thiệu", "HiTechCloud Models trả lời đúng phần nó biết", "Kết quả của HiTechCloud-Assistant-1.7B, bản mặc định. Trang dùng để đo việc đọc tài liệu không có trong dữ liệu huấn luyện.");
  [[main.tuned.grounded_f1, "Trả lời theo tài liệu", "mức trùng với đáp án mẫu (F1)", main.base.grounded_f1],
    [main.tuned.abstain_correct, "Nói rõ khi không có thông tin", "số câu mà tài liệu không có đáp án", main.base.abstain_correct],
    [main.tuned.price_no_invented_amount, "Không bịa giá", "số câu hỏi về giá", main.base.price_no_invented_amount]].forEach(([v, h, d, b], i) => {
    const x = 0.6 + i * 4.13;
    card(s, x, 1.75, 3.83, 3.95);
    text(s, pct(v), { x: x + 0.3, y: 2.0, w: 3.2, h: 1.15, fontSize: 66, bold: true, color: C.accent1, valign: "middle" });
    text(s, h, { x: x + 0.3, y: 3.3, w: 3.25, h: 0.75, fontSize: 20, bold: true });
    text(s, d, { x: x + 0.3, y: 4.12, w: 3.25, h: 0.65, fontSize: 16, color: C.text2 });
    text(s, `Mô hình gốc: ${pct(b)}`, { x: x + 0.3, y: 5.05, w: 3.25, h: 0.35, fontSize: 16 });
  });
  text(s, `${main.name} v${main.version}. Đáp án mẫu cùng cách viết với dữ liệu huấn luyện nên F1 có lợi cho bản tinh chỉnh.`, { x: 0.6, y: 6.1, w: 12.1, h: 0.4, fontSize: 14, color: C.text2 });
}
pres.addSection({ title: "Bằng chứng" });
{
  const s = slide("Bằng chứng", "Không có trong tài liệu thì nói là không có", "Câu trả lời nguyên văn. Tài liệu đưa kèm nói về chủ đề khác, nên câu trả lời đúng là từ chối.");
  compare(s, showcase[1], 1.65, 3.2);
  text(s, "Hai mô hình nhận cùng tài liệu, và tài liệu đó không nhắc tới sản phẩm được hỏi.", { x: 0.6, y: 5.8, w: 12.1, h: 0.4, fontSize: 14, color: C.text2 });
}
{
  const s = slide("Bằng chứng", "Mọi mô hình đọc tài liệu tốt hơn bản gốc", "Điểm grounded_f1. (TN) là bản thử nghiệm, học ít hơn và đo trên ít câu hơn.");
  if (!released.every((m) => m.tuned.grounded_f1 > m.base.grounded_f1)) throw new Error("this slide's title is no longer true");
  bars(s, "grounded_f1", { x: 0.6, y: 1.5, w: 8.0, h: 5.2 });
  card(s, 9.0, 1.75, 3.7, 4.5);
  text(s, [{ text: "Cách đo", options: { bold: true, fontSize: 20, breakLine: true } },
    { text: "Cùng câu hỏi, cùng mẫu lệnh cho hai mô hình", options: { bullet: true, breakLine: true } },
    { text: "Trang dùng để đo không có trong dữ liệu huấn luyện", options: { bullet: true, breakLine: true } },
    { text: "(TN) là bản thử nghiệm, đo trên ít câu hơn", options: { bullet: true, breakLine: true } },
    { text: "Không so được với MMLU hay VMLU", options: { bullet: true } }], { x: 9.3, y: 2.0, w: 3.15, h: 4.0, paraSpaceAfter: 8 });
}
{
  const s = slide("Bằng chứng", "Từ chối đúng lúc và không bịa giá", "Hai điểm này quyết định mô hình có dùng được cho khách hàng hay không.");
  bars(s, "abstain_correct", { x: 0.6, y: 1.5, w: 5.9, h: 4.8 }, "Từ chối khi thiếu thông tin");
  bars(s, "price_no_invented_amount", { x: 6.8, y: 1.5, w: 5.9, h: 4.8 }, "Không bịa giá");
  const weak = released.filter((m) => m.tuned.abstain_correct < 0.5).map((m) => m.name);
  text(s, weak.length ? `${weak.join(", ")} chưa biết từ chối. Bản này chỉ dành cho nghiên cứu.` : "Bản chính thức chỉ được phát hành khi đạt cổng chất lượng.", { x: 0.6, y: 6.4, w: 12.1, h: 0.4 });
}
{
  const s = slide("Bằng chứng", "Đọc được văn bản và thủ tục nhà nước", "Văn bản, thủ tục và địa danh dùng để đo không có trong dữ liệu huấn luyện. Mô hình trả lời từ văn bản được đưa kèm, không phải từ trí nhớ.");
  bars(s, "gov_citation", { x: 0.6, y: 1.5, w: 5.9, h: 4.8 }, "Trích đúng số hiệu, Điều hoặc mã thủ tục");
  bars(s, "gov_geo_f1", { x: 6.8, y: 1.5, w: 5.9, h: 4.8 }, "Tra địa chỉ mới sau sáp nhập (F1)");
  text(s, "Kết quả áp dụng khi đưa văn bản hoặc bảng đối chiếu vào câu hỏi. Mô hình không nhớ điều luật.", { x: 0.6, y: 6.4, w: 12.1, h: 0.4 });
}
pres.addSection({ title: "Sản phẩm" });
{
  const s = slide("Sản phẩm", "Chọn mô hình theo máy và mục đích", "Dòng Open phát triển từ mô hình uncensored, không từ chối yêu cầu có hại; cần lớp kiểm duyệt riêng.");
  const head = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 } } });
  const state = (...slugs) => { const v = slugs.map((k) => models[k].version).filter(Boolean); return v.length === slugs.length ? `Đã phát hành v${[...new Set(v)].join(", v")}` : v.length ? "Phát hành một phần" : "Sắp phát hành"; };
  const rows = [
    ["Assistant 1.7B", "Mặc định; laptop, máy chủ nhỏ", "Qwen3-1.7B", state("hitechcloud-assistant-1.7b")],
    ["Assistant 4B", "Ưu tiên chất lượng; từ 8 GB RAM", "Qwen3-4B", state("hitechcloud-assistant-4b")],
    ["Assistant 6B, 8B", "Nghiên cứu, thử nghiệm", "Yi-1.5-6B, Qwen3-8B", state("hitechcloud-assistant-6b-experimental", "hitechcloud-assistant-8b-experimental")],
    ["Open 0.5B, 1.5B, 2B", "Nhà phát triển; thiết bị ít tài nguyên", "Dolphin Qwen2, Aurum 2B", state("hitechcloud-open-0.5b", "hitechcloud-open-1.5b", "hitechcloud-open-2b")],
    ["Llama Open 3B", "Nhà phát triển; máy trạm", "Dolphin 3.0 Llama 3.2", state("llama-hitechcloud-open-3b")],
    ["Large 14B, 27B, 32B", "Máy chủ GPU", "Qwen3, Qwen3.5, Qwen3.6", "Đang chuẩn bị"],
  ];
  s.addTable([["Mô hình", "Phù hợp với", "Phát triển từ", "Trạng thái"].map(head), ...rows.map((r) => r.map((t, i) => ({ text: t, options: { bold: i === 0 } })))], {
    x: 0.6, y: 1.65, w: 12.1, colW: [2.7, 4.1, 2.9, 2.4], rowH: 0.56, fontSize: 16, color: C.text1, valign: "middle", border: { type: "solid", pt: 0.75, color: "DFE6EF" }, margin: [0.04, 0.12, 0.04, 0.12] });
  text(s, "Dòng Open không từ chối yêu cầu có hại: hãy đặt lớp kiểm duyệt riêng trước khi cho người dùng truy cập.", { x: 0.6, y: 6.1, w: 12.1, h: 0.4, bold: true, color: C.accent4 });
}
{
  const s = slide("Sản phẩm", "Chạy trên máy của bạn trong ba bước", "Bản 1.7B Q4 nặng khoảng 1,1 GB. Máy chủ GPU dùng vLLM với API tương thích OpenAI; xem docs/USAGE.md.");
  const size = (main.gguf_bytes / 1e9).toFixed(1).replace(".", ",");
  [["1", "Tải", `Tệp GGUF (${size} GB) và Modelfile ở trang Releases`], ["2", "Nạp vào Ollama", "ollama create hitechcloud-assistant-1.7b -f Modelfile"], ["3", "Hỏi", "ollama run hitechcloud-assistant-1.7b"]].forEach(([n, h, d], i) => {
    const y = 1.7 + i * 1.5;
    s.addText(n, { shape: S.ellipse, x: 0.6, y: y + 0.1, w: 0.75, h: 0.75, margin: 0, align: "center", valign: "middle", fontSize: 24, bold: true, color: C.background1, fill: { color: C.accent1 } });
    text(s, h, { x: 1.65, y, w: 5.6, h: 0.45, fontSize: 22, bold: true });
    text(s, d, { x: 1.65, y: y + 0.5, w: 5.6, h: 0.75, ...(i ? { fontFace: "Courier New", fontSize: 14 } : {}) });
  });
  card(s, 7.7, 1.7, 5.0, 4.55, C.text1);
  text(s, "Hỏi kèm tài liệu để có kết quả tốt nhất", { x: 8.05, y: 1.98, w: 4.3, h: 0.75, fontSize: 20, bold: true, color: C.accent3 });
  text(s, "TÀI LIỆU:\n[Tên trang] (đường dẫn)\nNội dung…\n\nCÂU HỎI: …", { x: 8.05, y: 2.95, w: 4.3, h: 1.6, fontFace: "Courier New", fontSize: 15, color: C.background1 });
  text(s, "Có GPU: chạy vLLM bằng deploy/compose.yml, dùng API tương thích OpenAI.", { x: 8.05, y: 5.0, w: 4.3, h: 0.95, color: C.accent6 });
}
pres.addSection({ title: "Cách làm" });
{
  const full = dataset["sft-train.jsonl.gz"], corpus = dataset["corpus.jsonl.gz"].counts;
  const s = slide("Cách làm", `${vn(full.rows)} mẫu từ nguồn mở có giấy phép`, "Nguồn: văn bản pháp luật còn hiệu lực, Bộ pháp điển, Cổng Dịch vụ công Quốc gia, cổng dịch vụ công của Cục Thuế, địa giới hành chính 2025, Aya. Mỗi vòng huấn luyện rút 1.000 mẫu từ bộ đầy đủ.");
  const names = { "GOV-OTHER": "Lĩnh vực khác", "GOV-PROC": "Thủ tục hành chính", "GOV-FIN": "Tài chính", "GOV-LAW": "Tư pháp, luật", "GOV-ADMIN": "Tổ chức, nội vụ", "GOV-GEO": "Địa giới mới", "GOV-ENV": "Môi trường", "GOV-EDU": "Giáo dục", "GOV-HEALTH": "Y tế", "GOV-STAT": "Thống kê", GENERAL: "Hỏi đáp chung" };
  const rows = Object.entries(corpus).sort((a, b) => b[1] - a[1]);
  s.addChart(pres.ChartType.bar, [{ name: "Bản ghi gốc", labels: rows.map(([k]) => names[k]), values: rows.map(([, v]) => v) }], {
    x: 0.6, y: 1.5, w: 7.2, h: 5.2, barDir: "bar", barGapWidthPct: 40, chartColors: [C.accent1], valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, catAxisOrientation: "maxMin",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "#,##0", dataLabelFontSize: 12, dataLabelColor: C.text1, dataLabelFontFace: "+mn-lt", catAxisLabelFontSize: 13, catAxisLabelColor: C.text1, catAxisLabelFontFace: "+mn-lt",
    showLegend: false, showTitle: true, title: "Số bản ghi gốc theo nhóm", titleFontSize: 16, titleColor: C.text1, titleFontFace: "+mn-lt", altText: "Số bản ghi gốc theo nhóm" });
  [["Trích nguyên văn", "Câu trả lời về văn bản là nội dung gốc, không do AI viết"], ["Không dữ liệu riêng tư", "Không có khách hàng, ticket, hoá đơn hay hội thoại"], ["Dựng lại được", "Nguồn ghim phiên bản, kết quả khớp mã kiểm tra"]].forEach(([h, d], i) => {
    card(s, 8.2, 1.6 + i * 1.65, 4.5, 1.4);
    text(s, h, { x: 8.5, y: 1.78 + i * 1.65, w: 3.95, h: 0.35, fontSize: 18, bold: true });
    text(s, d, { x: 8.5, y: 2.2 + i * 1.65, w: 3.95, h: 0.65 });
  });
}
{
  const s = slide("Cách làm", "Bản chưa đạt thì học tiếp, không hạ chuẩn", "Cổng chất lượng: không kém mô hình gốc ở các tiêu chí chính, bịa giá không quá 5%, từ chối nhầm không quá 25%. Bản thử nghiệm được phát hành kèm điểm thật.");
  [["Nguồn mở", "Có giấy phép rõ ràng"], ["Dữ liệu", "Làm sạch, ghim phiên bản"], ["Tinh chỉnh", "LoRA trên mô hình gốc"], ["Đo", "So với mô hình gốc"], ["Phát hành", "GGUF, model card, SHA-256"]].forEach(([h, d], i) => {
    const x = 0.6 + i * 2.48, hot = i === 3;
    card(s, x, 1.75, 2.18, 1.75, hot ? C.text1 : C.background2);
    text(s, h, { x: x + 0.2, y: 1.95, w: 1.85, h: 0.45, fontSize: 20, bold: true, color: hot ? C.background1 : C.text1 });
    text(s, d, { x: x + 0.2, y: 2.5, w: 1.85, h: 0.8, color: hot ? C.accent6 : C.text2 });
    if (i < 4) s.addShape(S.line, { x: x + 2.21, y: 2.62, w: 0.24, h: 0, line: { color: C.text2, width: 1.5, endArrowType: "triangle" } });
  });
  text(s, "Điều kiện phát hành bản chính thức", { x: 0.6, y: 4.1, w: 12, h: 0.45, fontSize: 20, bold: true });
  [["Không kém", "mô hình gốc ở các tiêu chí chính"], ["≤ 5%", "câu hỏi về giá nhận con số bịa"], ["≤ 25%", "câu trả lời được mà bị từ chối"]].forEach(([v, d], i) => {
    text(s, v, { x: 0.6 + i * 4.13, y: 4.75, w: 3.8, h: 0.75, fontSize: 36, bold: true, color: C.accent1, valign: "middle" });
    text(s, d, { x: 0.6 + i * 4.13, y: 5.6, w: 3.8, h: 0.7 });
  });
}
pres.addSection({ title: "Kết luận" });
{
  const s = slide("Kết luận", "Bốn điều cần biết trước khi dùng", "Nói rõ giới hạn giúp người dùng triển khai đúng.");
  [[`${pct(main.tuned.recall_invented_url)} câu có đường dẫn không tồn tại`, "Khi hỏi bản 1.7B mà không kèm tài liệu. Hãy kiểm tra đường dẫn trước khi hiển thị."],
    ["Không biết giá và tài khoản", "Lấy giá, trạng thái dịch vụ, thông tin khách hàng từ hệ thống của bạn."],
    ["Không nhớ chính xác điều luật", "Đưa văn bản đang có hiệu lực vào câu hỏi. Không thay tư vấn pháp lý."],
    ["Chưa kiểm thử tấn công", "Dòng Open không từ chối yêu cầu có hại; cần lớp kiểm duyệt riêng."]].forEach(([h, d], i) => {
    const x = 0.6 + (i % 2) * 6.2, y = 1.75 + Math.floor(i / 2) * 2.4;
    card(s, x, y, 5.9, 2.1);
    text(s, h, { x: x + 0.3, y: y + 0.28, w: 5.3, h: 0.45, fontSize: 20, bold: true });
    text(s, d, { x: x + 0.3, y: y + 0.9, w: 5.3, h: 0.95 });
  });
  text(s, "Giấy phép: MITNC-1.0 (No Claude) và MITNC-1.1 (No Capture) cho phần của HiTechCloud; mô hình gốc giữ giấy phép riêng.", { x: 0.6, y: 6.45, w: 12.1, h: 0.35, fontSize: 14, color: C.text2 });
}
{
  const s = pres.addSlide({ masterName: "COVER", sectionTitle: "Kết luận" });
  s.addText("Dùng thử hôm nay", { placeholder: "title" });
  s.addText([{ text: "github.com/hitechcloudvn/", options: { hyperlink: { url: "https://github.com/hitechcloudvn/hitechcloud-models-ai" }, breakLine: true } },
    { text: "hitechcloud-models-ai", options: { hyperlink: { url: "https://github.com/hitechcloudvn/hitechcloud-models-ai" } } }], { placeholder: "body" });
  card(s, 7.7, 1.6, 4.9, 4.3, C.accent1);
  text(s, "Bước tiếp theo", { x: 8.05, y: 1.9, w: 4.2, h: 0.45, fontSize: 22, bold: true, color: C.background1 });
  text(s, [{ text: "Giảm đường dẫn không tồn tại khi hỏi không kèm tài liệu", options: { bullet: true, breakLine: true } },
    { text: "Đưa mô hình lên Hugging Face", options: { bullet: true, breakLine: true } },
    { text: "Huấn luyện dòng Large 14B, 27B, 32B khi có máy chủ GPU", options: { bullet: true } }], { x: 8.05, y: 2.6, w: 4.2, h: 3.0, fontSize: 18, color: C.background1, paraSpaceAfter: 10 });
  s.addNotes("Mời người nghe tải bản 1.7B và hỏi thử bằng tài liệu của chính họ.");
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  // pptxgenjs cannot set theme colours, so put ours in place of the Office ones.
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  const file = "ppt/theme/theme1.xml";
  const scheme = Object.entries(COLORS).map(([k, v]) => `<a:${k}><a:srgbClr val="${v}"/></a:${k}>`).join("");
  const xml = (await zip.file(file).async("string")).replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, `<a:clrScheme name="HiTechCloud">${scheme}</a:clrScheme>`);
  zip.file(file, xml);
  Object.values(zip.files).filter((f) => f.dir).forEach((f) => delete zip.files[f.name]); // cloud editors reject folder entries
  fs.writeFileSync(OUT, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
})();
