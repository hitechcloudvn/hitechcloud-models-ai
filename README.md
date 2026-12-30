<p align="center">
  <img src="assets/banner.svg" alt="HiTechCloud Models: mô hình ngôn ngữ tiếng Việt, chạy trên hạ tầng của bạn" width="100%">
</p>

<p align="center">
  <a href="https://hitechcloud.vn/">Trang chủ</a> ·
  <a href="https://github.com/hitechcloudvn/hitechcloud-models-ai/releases">Tải mô hình</a> ·
  <a href="#dùng-thử">Dùng thử</a> ·
  <a href="docs/DEVELOPMENT.md">Tài liệu kỹ thuật</a>
</p>

HiTechCloud Models là họ mô hình ngôn ngữ nhỏ gọn do HiTechCloud tinh chỉnh để trả lời bằng tiếng Việt về dịch vụ và chính sách của HiTechCloud. Bạn tải về và chạy ngay trên máy của mình, nên câu hỏi và tài liệu không phải gửi cho bên thứ ba.

## Mô hình được dạy những gì

- **Trả lời theo tài liệu:** đọc đoạn tài liệu bạn đưa vào, trả lời và ghi nguồn.
- **Biết nói "không có thông tin":** được dạy từ chối khi tài liệu không chứa câu trả lời.
- **Không đoán giá:** dẫn người hỏi tới trang giá hiện hành.
- **Đọc văn bản nhà nước:** từ v1.1, trích đúng số hiệu và Điều trong luật, nghị định, thông tư, thủ tục hành chính bạn đưa vào; đối chiếu địa chỉ cũ với xã, phường mới.
- **Hiểu danh mục HiTechCloud:** hơn 900 trang về cloud server, GPU, lưu trữ, tên miền, bảo mật và phần mềm doanh nghiệp.

Mỗi bản phát hành kèm bảng điểm so với mô hình gốc trên cùng bộ câu hỏi, để bạn tự đánh giá trước khi dùng.

## Chọn mô hình

### Assistant: trợ lý hỏi đáp

| Mô hình | Phù hợp với | Phát triển từ |
|---|---|---|
| **HiTechCloud-Assistant-1.7B** | Lựa chọn mặc định; laptop và máy chủ nhỏ | Qwen3-1.7B |
| **HiTechCloud-Assistant-4B** | Chất lượng ưu tiên hơn tốc độ; máy từ 8 GB RAM | Qwen3-4B |
| **HiTechCloud-Assistant-6B-Experimental** | Nghiên cứu, thử nghiệm | Yi-1.5-6B-Chat |
| **HiTechCloud-Assistant-8B-Experimental** | Nghiên cứu, thử nghiệm | Qwen3-8B |

### Open: nền tảng cho nhà phát triển

| Mô hình | Phù hợp với | Phát triển từ |
|---|---|---|
| **HiTechCloud-Open-0.5B** | Thiết bị rất hạn chế tài nguyên | Dolphin 2.9.3 Qwen2 0.5B |
| **HiTechCloud-Open-1.5B** | Máy cá nhân | Dolphin 2.9.3 Qwen2 1.5B |
| **HiTechCloud-Open-2B** (thử nghiệm) | Máy cá nhân | Aurum 2B v1 Uncensored |
| **Llama-HiTechCloud-Open-3B** | Máy trạm, máy chủ | Dolphin 3.0 Llama 3.2 3B |

> [!WARNING]
> Dòng Open phát triển từ các mô hình *uncensored*, không từ chối yêu cầu có hại. Hãy đặt lớp kiểm duyệt riêng trước khi cho người dùng truy cập.

### Large: đang chuẩn bị

HiTechCloud-Large 14B, 27B và 32B, phát triển từ Qwen3, Qwen3.5 và Qwen3.6, dành cho máy chủ GPU. Chưa có bản tải về.

Mô hình đã sẵn sàng sẽ xuất hiện ở trang [Tải mô hình](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases).

## Dùng thử

Tải toàn bộ tệp của một mô hình vào thư mục `model`, rồi chọn một trong hai cách.

**Máy cá nhân, với [Ollama](https://ollama.com/):**

```bash
cd model && ollama create hitechcloud-assistant-1.7b -f Modelfile
```

```bash
ollama run hitechcloud-assistant-1.7b "HiTechCloud cung cấp dịch vụ gì?"
```

**Máy chủ GPU NVIDIA, với API tương thích OpenAI:**

```bash
API_KEY=dat-khoa-cua-ban docker compose -f deploy/compose.yml up
```

Bản 6B và 8B chỉ gồm phần tinh chỉnh (adapter); cách nạp nằm trong model card. Bản 4B có tệp GGUF chia phần; model card có lệnh ghép lại.

### Để có câu trả lời tốt nhất

Đưa tài liệu hiện hành vào câu hỏi theo mẫu sau:

```text
TÀI LIỆU:
[Tên trang] (đường dẫn)
Nội dung…

CÂU HỎI: …
```

## Định dạng

| Tệp | Dùng với |
|---|---|
| Safetensors | Transformers, vLLM, Hugging Face |
| GGUF Q4 (và Q8 cho bản đủ nhỏ) | Ollama, llama.cpp, LM Studio |

Mỗi bản có model card, giấy phép, ghi công, bảng điểm và mã kiểm tra SHA-256. Bố cục model card tham khảo Model Card++ của NVIDIA; NVIDIA không chứng nhận hay bảo trợ các mô hình này.

## Giới hạn

- Mô hình nhỏ có thể trả lời sai hoặc đưa đường dẫn không tồn tại. Hãy kiểm tra thông tin quan trọng tại [hitechcloud.vn](https://hitechcloud.vn/).
- Mô hình không biết giá hiện hành, trạng thái dịch vụ hay tài khoản của bạn.
- Mô hình không nhớ chính xác điều luật. Khi hỏi về pháp luật, hãy đưa văn bản đang có hiệu lực vào câu hỏi.
- Không dùng để thay tư vấn pháp lý, y tế hoặc tài chính.

## Dữ liệu và quyền riêng tư

Dữ liệu huấn luyện gồm nội dung đã công bố trên website HiTechCloud và, từ v1.1, các nguồn mở có giấy phép rõ ràng: văn bản pháp luật, thủ tục hành chính, địa giới hành chính 2025 và hỏi đáp tiếng Việt. Danh sách nguồn, phiên bản và giấy phép nằm trong [MANIFEST.json](data/gov/MANIFEST.json); [bộ dữ liệu đầy đủ](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/gov-dataset-v1.0.0) với hơn 250.000 mẫu có thể tải về. Không có dữ liệu khách hàng, yêu cầu hỗ trợ, hoá đơn hay hội thoại.

## Giấy phép

Mã nguồn theo Apache-2.0. Các mô hình theo Apache-2.0, riêng Llama-HiTechCloud-Open-3B theo Llama 3.2 Community License (**Built with Llama**). Nội dung website trong `data/raw` thuộc bản quyền HiTechCloud; `data/gov` theo giấy phép của từng nguồn. Chi tiết trong [NOTICE](NOTICE).
