# Hướng dẫn sử dụng

## 1. Tải và kiểm tra

Tải các tệp của một mô hình ở trang [Releases](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases) vào thư mục `model`. Chỉ dùng Ollama thì cần ba tệp: `*-Q4_K_M.gguf`, `Modelfile` và `SHA256SUMS`.

```bash
cd model && sha256sum --check --ignore-missing SHA256SUMS
```

Nếu tệp GGUF được chia thành các phần `.part-*`, ghép lại trước khi kiểm tra; lệnh ghép có trong model card.

## 2. Chạy

### Máy cá nhân, với Ollama

```bash
ollama create hitechcloud-assistant-1.7b -f Modelfile
```

```bash
ollama run hitechcloud-assistant-1.7b "HiTechCloud cung cấp dịch vụ gì?"
```

### Máy chủ GPU NVIDIA, API tương thích OpenAI

Chạy từ thư mục gốc của repo; thư mục `model` cần có các tệp safetensors và tokenizer.

```bash
API_KEY=dat-khoa-cua-ban docker compose -f deploy/compose.yml up
```

API chỉ mở trên máy đó, tại `http://127.0.0.1:8000/v1`:

```bash
curl http://127.0.0.1:8000/v1/chat/completions \
  -H "Authorization: Bearer dat-khoa-cua-ban" -H "Content-Type: application/json" \
  -d '{"model": "hitechcloud-assistant", "temperature": 0.2, "messages": [{"role": "user", "content": "HiTechCloud cung cấp dịch vụ gì?"}]}'
```

### Python, với Transformers

```python
from transformers import pipeline

chat = pipeline("text-generation", model="./model")
out = chat([{"role": "user", "content": "HiTechCloud cung cấp dịch vụ gì?"}], max_new_tokens=256)
print(out[0]["generated_text"][-1]["content"])
```

Bản 6B và 8B chỉ gồm phần tinh chỉnh (adapter) và cần tải thêm mô hình gốc. Mã nạp nằm trong model card của từng bản.

## 3. Hỏi kèm tài liệu

Đây là cách dùng cho kết quả tốt nhất. Mô hình được dạy trả lời theo đúng mẫu này, ghi nguồn, và nói rõ khi tài liệu không có câu trả lời.

Lời nhắc hệ thống:

```text
Bạn là HiTechCloud Assistant, trợ lý AI của HiTechCloud. Trả lời ngắn gọn, đúng sự thật; không bịa giá, số liệu hoặc cam kết. Chỉ dùng thông tin trong phần TÀI LIỆU và ghi nguồn. Nếu tài liệu không có câu trả lời, hãy nói rõ là không có thông tin.
```

Câu hỏi:

```text
TÀI LIỆU:
[Tên trang] (đường dẫn)
Nội dung…

CÂU HỎI: …
```

Với văn bản nhà nước (từ v1.1), ghi số hiệu và Điều ở đầu mỗi đoạn:

```text
TÀI LIỆU:
[Nghị định số …/…/NĐ-CP, Điều 5. Tên điều]
Nội dung…

CÂU HỎI: …
```

## 4. Trước khi đưa vào sản phẩm

- Kiểm tra đường dẫn trong câu trả lời; mô hình có thể đưa đường dẫn không tồn tại.
- Lấy giá, tình trạng dịch vụ và thông tin tài khoản từ hệ thống của bạn, không hỏi mô hình.
- Đưa văn bản đang có hiệu lực vào câu hỏi pháp luật; không dùng câu trả lời thay tư vấn.
- Với dòng Open, đặt lớp kiểm duyệt trước mô hình.
