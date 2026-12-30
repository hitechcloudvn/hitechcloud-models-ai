# Tài liệu kỹ thuật

## Quy trình

1. `pipeline.data` dựng tập huấn luyện và bộ câu hỏi đo từ `data/`.
2. `pipeline.train` tinh chỉnh LoRA hoặc QLoRA theo `configs/*.yaml`, dừng khi hết số epoch hoặc hết thời gian cho phép.
3. `pipeline.evaluate` đo mô hình gốc và bản tinh chỉnh trên cùng câu hỏi.
4. `pipeline.export` gộp trọng số, viết model card, giấy phép và ghi công.

Bản chính thức bị chặn nếu kém mô hình gốc ở các chỉ số chính, bịa giá hoặc từ chối quá nhiều (`gate` trong `pipeline/evaluate.py`). Bản thử nghiệm luôn được phát hành dạng *pre-release* kèm điểm thật.

Để phát hành phiên bản mới, đổi `VERSION` trên nhánh `main`. Mô hình 27B–32B cần máy có nhãn `self-hosted, gpu`, từ 48 GB VRAM, và phải chạy tay theo tên cấu hình.

Nếu chỉ bước đóng gói lỗi, chạy lại *Train and release* với `model` và `run_id` của lần đã huấn luyện để phát hành mà không phải huấn luyện lại. Nếu model chưa đạt cổng chất lượng vì học chưa đủ, dùng `resume_run_id` để học tiếp từ lần đó. Nếu chỉ phần benchmark lỗi hoặc quá giờ, dùng `bench_run_id`.

## Dữ liệu

| Nguồn | Dùng cho |
|---|---|
| `https://hitechcloud.vn/llms-full.txt`, bản chụp trong `data/raw` | Hỏi đáp về dịch vụ, trả lời theo tài liệu, từ chối khi thiếu thông tin |
| Tên các chính sách và điều khoản đã công bố trên website | Chỉ đường tới văn bản, không trích nội dung |

Giá bị loại khỏi câu trả lời học thuộc vì sẽ lỗi thời. Một phần tám số trang được giữ riêng để đo. Repo này công khai: không thêm ticket, hoá đơn, hội thoại, thông tin khách hàng hay tài liệu nội bộ.

`train.jsonl` theo dạng `{"messages": [...]}`, dùng được với TRL và NVIDIA NeMo.

Cập nhật dữ liệu:

```bash
python -m pipeline.data --refresh --out build/data
```

## Chạy tại chỗ

```bash
pip install torch -r requirements.txt pytest && pytest
```

```bash
python -m pipeline.data --out build/data && python -m pipeline.train --config configs/hitechcloud-assistant-1.7b.yaml --data build/data --out build/adapter
```

## Đăng lên Hugging Face

Các tệp của mỗi bản phát hành là nội dung hoàn chỉnh của một repo Hugging Face; `README.md` là model card.

```bash
hf upload TEN_TO_CHUC/HiTechCloud-Assistant-1.7B model
```

## Đặt tên và ghi công

Tên có thể đổi trong `configs/`, nhưng model card và `NOTICE` phải ghi mô hình gốc. Giấy phép Llama 3.2 buộc tên bắt đầu bằng "Llama" và phải có dòng "Built with Llama".
