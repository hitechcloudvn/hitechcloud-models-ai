# Tài liệu kỹ thuật

![Quy trình từ nguồn dữ liệu tới bản phát hành](../assets/pipeline.svg)

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `configs/` | Mỗi mô hình một tệp: mô hình gốc, phiên bản ghim, giấy phép, tham số huấn luyện |
| `pipeline/sources.py` | Tải, lọc và dựng dữ liệu mở |
| `pipeline/data.py` | Dựng tập huấn luyện và bộ câu hỏi đo |
| `pipeline/train.py` | Tinh chỉnh LoRA hoặc QLoRA |
| `pipeline/evaluate.py` | Chấm điểm và cổng chất lượng |
| `pipeline/export.py` | Gộp trọng số, viết model card, giấy phép, ghi công |
| `docs/tools/` | Dựng lại số liệu, hình ảnh và bài trình bày |

## Chạy tại chỗ

```bash
pip install torch -r requirements.txt pytest && pytest
```

```bash
python -m pipeline.data --out build/data --config configs/hitechcloud-assistant-1.7b.yaml
```

```bash
python -m pipeline.train --config configs/hitechcloud-assistant-1.7b.yaml --data build/data --out build/adapter
```

```bash
python -m pipeline.evaluate --config configs/hitechcloud-assistant-1.7b.yaml --data build/data --adapter build/adapter --out build/tuned.json
```

Huấn luyện dừng khi hết số epoch hoặc hết `minutes`. `train.jsonl` theo dạng `{"messages": [...]}`, dùng được với TRL và NVIDIA NeMo.

## Phát hành phiên bản mới

Đổi `VERSION` trên nhánh `main`. Mọi mô hình không cần GPU chưa có bản phát hành cho phiên bản đó sẽ được huấn luyện, đo và phát hành.

- `eval.shards` chia bộ câu hỏi đo cho nhiều máy chạy song song; kết quả gộp giống như đo một lượt.
- `rounds` nối nhiều vòng liên tiếp; `resume_run_id` học tiếp từ bản trước. Mỗi vòng rút `dataset_rows` mẫu khác nhau từ bộ đầy đủ.
- Mô hình 14B, 27B và 32B phải chạy tay theo tên cấu hình, trên máy có nhãn `self-hosted, gpu`.

Khi một bước lỗi, chạy tay *Train and release* với `model` và:

| Tình huống | Tham số |
|---|---|
| Chỉ lỗi đóng gói hoặc phát hành | `run_id` |
| Chỉ lỗi hoặc quá giờ khi đo | `bench_run_id` |
| Chưa đạt cổng chất lượng vì học chưa đủ | `resume_run_id` |
| Vá cách đóng gói của một bản đã phát hành | `run_id` và `version`, ví dụ `1.1.1` |

## Cập nhật dữ liệu

Website HiTechCloud:

```bash
python -m pipeline.data --refresh --out build/data
```

Dữ liệu mở, phần trong repo:

```bash
pip install duckdb && python -m pipeline.sources --raw build/raw --download
```

Bộ đầy đủ:

```bash
python -m pipeline.sources --raw build/raw --full build/dataset
```

Khi thay đổi bộ đầy đủ, tăng `version`, sửa `url` và mã kiểm tra trong `data/gov/FULL.json`. Chỉ thêm nguồn vào `SOURCES` nếu giấy phép cho phép phát hành mô hình phái sinh. Repo này công khai: không thêm ticket, hoá đơn, hội thoại, thông tin khách hàng hay tài liệu nội bộ.

## Cập nhật tài liệu

Lấy lại điểm, hình và ví dụ từ các bản phát hành:

```bash
python docs/tools/report.py
```

Dựng lại PowerPoint (cần `npm install pptxgenjs`), rồi xuất PDF:

```bash
node docs/tools/deck.js && soffice --headless --convert-to pdf --outdir docs docs/HiTechCloud-Models.pptx
```

## Đăng lên Hugging Face

Các tệp của mỗi bản phát hành là nội dung hoàn chỉnh của một repo Hugging Face; `README.md` là model card.

```bash
hf upload TEN_TO_CHUC/HiTechCloud-Assistant-1.7B model
```

## Đặt tên và ghi công

Tên có thể đổi trong `configs/`, nhưng model card và `NOTICE` phải ghi mô hình gốc, và bản phát hành phải kèm giấy phép của mô hình gốc (`LICENSE-BASE-MODEL`). Giấy phép Llama 3.2 buộc tên bắt đầu bằng "Llama" và phải có dòng "Built with Llama".
