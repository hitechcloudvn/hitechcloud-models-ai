# HiTechCloud Models

Tinh chỉnh, đo và phát hành các mô hình ngôn ngữ mang tên HiTechCloud bằng GitHub Actions. Dữ liệu huấn luyện chỉ gồm nội dung HiTechCloud đã công bố.

## Mô hình

| Tên | Mô hình gốc | Giấy phép | Chạy ở |
|---|---|---|---|
| HiTechCloud-Assistant-1.7B (chính) | Qwen3-1.7B | Apache-2.0 | GitHub |
| HiTechCloud-Assistant-6B-Experimental | Yi-1.5-6B-Chat, QLoRA | Apache-2.0 | GitHub |
| HiTechCloud-Open-0.5B ⚠️ | Dolphin 2.9.3 Qwen2 0.5B | Apache-2.0 | GitHub |
| HiTechCloud-Open-1.5B ⚠️ | Dolphin 2.9.3 Qwen2 1.5B | Apache-2.0 | GitHub |
| HiTechCloud-Open-2B ⚠️ (thử nghiệm) | Aurum 2B v1 Uncensored | Apache-2.0 | GitHub |
| Llama-HiTechCloud-Open-3B ⚠️ | Dolphin 3.0 Llama 3.2 3B | Llama 3.2 | GitHub |
| HiTechCloud-Large-27B-Q35, 27B-Q36, 32B | Qwen3.5-27B, Qwen3.6-27B, Qwen3-32B, QLoRA | Apache-2.0 | GPU riêng |

⚠️ Mô hình gốc là bản *uncensored*, không từ chối yêu cầu có hại. Phải có lớp kiểm duyệt trước khi cho người dùng truy cập.

Tên có thể đổi trong `configs/`, nhưng model card và `NOTICE` luôn phải ghi mô hình gốc. Giấy phép Llama 3.2 còn buộc tên bắt đầu bằng "Llama" và phải có dòng "Built with Llama".

## Phát hành

Sửa `VERSION` rồi push. Workflow *Train and release* huấn luyện mọi mô hình chưa có bản phát hành cho phiên bản đó, đo bản gốc và bản tinh chỉnh trên cùng câu hỏi, rồi mới phát hành. Bản nào kém bản gốc ở các chỉ số chính, bịa giá hoặc từ chối quá nhiều sẽ bị chặn (`gate` trong `pipeline/evaluate.py`). Bản thử nghiệm không bị chặn mà được đánh dấu *pre-release* kèm điểm số thật.

Runner miễn phí chỉ có CPU, nên mỗi lần huấn luyện dừng ở mức 5 giờ và có thể chưa hết số epoch. Mô hình 27B–32B cần runner riêng có nhãn `self-hosted, gpu` (nên từ 48 GB VRAM), chạy tay bằng *Run workflow* với tên cấu hình, ví dụ `hitechcloud-large-32b`.

## Đăng lên Hugging Face

Các tệp của mỗi bản phát hành chính là nội dung một repo Hugging Face hoàn chỉnh (`README.md` là model card).

```bash
gh release download hitechcloud-assistant-1.7b-v1.0.0 --repo hitechcloudvn/hitechcloud-models-ai --dir model
```

```bash
hf upload TEN_TO_CHUC/HiTechCloud-Assistant-1.7B model
```

## Triển khai

- **Máy cá nhân:** `ollama create hitechcloud-assistant-1.7b -f Modelfile` trong thư mục `model`.
- **GPU NVIDIA:** xem `deploy/compose.yml` (vLLM, API tương thích OpenAI).

Tệp huấn luyện `train.jsonl` theo dạng `{"messages": [...]}`, dùng được với TRL và NVIDIA NeMo. Bố cục model card tham khảo Model Card++ của NVIDIA. Các mô hình này chưa được NVIDIA chứng nhận và chưa được thử trên GPU.

## Dữ liệu

| Nguồn | Dùng cho |
|---|---|
| `https://hitechcloud.vn/llms-full.txt`, bản chụp trong `data/raw` | Hỏi đáp về trang dịch vụ, trả lời theo tài liệu, từ chối khi thiếu thông tin |
| Danh mục văn bản đã công bố, tra qua MCP quản trị HiTechCloud | Chỉ tên văn bản, không lấy nội dung hay văn bản riêng tư |

Repo này công khai, vì vậy không đưa vào đây ticket, hoá đơn, hội thoại, thông tin khách hàng hay tài liệu nội bộ. Giá bị loại khỏi câu trả lời học thuộc vì sẽ lỗi thời.

Một phần tám số trang được giữ riêng để đo. Cập nhật dữ liệu: `python -m pipeline.data --refresh --out build/data`.

## Chạy tại chỗ

```bash
pip install torch -r requirements.txt pytest && pytest
```

```bash
python -m pipeline.data --out build/data && python -m pipeline.train --config configs/hitechcloud-assistant-1.7b.yaml --data build/data --out build/adapter
```
