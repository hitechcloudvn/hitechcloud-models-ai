<p align="center">
  <img src="assets/banner.svg" alt="HiTechCloud Models: trợ lý tiếng Việt chạy trên máy của bạn" width="100%">
</p>

<p align="center">
  <a href="https://github.com/hitechcloudvn/hitechcloud-models-ai/releases"><b>Tải mô hình</b></a> ·
  <a href="docs/USAGE.md">Hướng dẫn</a> ·
  <a href="docs/SHOWCASE.md">Showcase</a> ·
  <a href="docs/MODELS.md">Điểm đo</a> ·
  <a href="docs/DATASET.md">Dữ liệu</a> ·
  <a href="docs/HiTechCloud-Models.pdf">Giới thiệu (PDF)</a> ·
  <a href="docs/HiTechCloud-Models.pptx">PowerPoint</a>
</p>

HiTechCloud Models là họ mô hình ngôn ngữ nhỏ gọn, trả lời bằng tiếng Việt theo tài liệu bạn đưa vào. Mô hình chạy ngay trên máy của bạn, nên câu hỏi và tài liệu không phải gửi cho bên thứ ba.

- **Trả lời theo tài liệu** và ghi nguồn.
- **Nói rõ khi không có thông tin**, thay vì đoán.
- **Không đoán giá**: dẫn người hỏi tới trang giá hiện hành.
- **Đọc văn bản nhà nước** (từ v1.1): trích đúng số hiệu, Điều và thủ tục hành chính trong tài liệu bạn đưa vào.

## Khác gì mô hình gốc

![Ví dụ câu trả lời trước và sau tinh chỉnh](assets/showcase.svg)

Câu trả lời thật của HiTechCloud-Assistant-1.7B. Xem thêm ở [Showcase](docs/SHOWCASE.md), gồm cả ví dụ trả lời sai.

![Điểm trước và sau tinh chỉnh](assets/scores.svg)

Trang dùng để đo không có trong dữ liệu huấn luyện. Cách đo và bảng điểm đầy đủ nằm ở [Mô hình và điểm đo](docs/MODELS.md).

## Chọn mô hình

| Mô hình | Phù hợp với | Phát triển từ |
|---|---|---|
| **HiTechCloud-Assistant-1.7B** | Lựa chọn mặc định; laptop và máy chủ nhỏ | Qwen3-1.7B |
| **HiTechCloud-Assistant-4B** | Chất lượng ưu tiên hơn tốc độ; máy từ 8 GB RAM | Qwen3-4B |
| **HiTechCloud-Assistant-6B, 8B** (thử nghiệm) | Nghiên cứu | Yi-1.5-6B-Chat, Qwen3-8B |
| **HiTechCloud-Open-0.5B, 1.5B, 2B** | Nhà phát triển, thiết bị ít tài nguyên | Dolphin 2.9.3 Qwen2, Aurum 2B |
| **Llama-HiTechCloud-Open-3B** | Nhà phát triển, máy trạm | Dolphin 3.0 Llama 3.2 3B |
| **HiTechCloud-Large 14B, 27B, 32B** | Máy chủ GPU; đang chuẩn bị | Qwen3, Qwen3.5, Qwen3.6 |

<!-- downloads:start -->
Đã phát hành: [Assistant-1.7B v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-1.7b-v1.0.0) · [Assistant-6B-Experimental v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-6b-experimental-v1.0.0) · [Assistant-8B-Experimental v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-8b-experimental-v1.0.0) · [Open-0.5B v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-open-0.5b-v1.0.0) · [Open-1.5B v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-open-1.5b-v1.0.0) · [Open-2B v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-open-2b-v1.0.0)
<!-- downloads:end -->

> [!WARNING]
> Dòng Open phát triển từ các mô hình *uncensored*, không từ chối yêu cầu có hại. Hãy đặt lớp kiểm duyệt riêng trước khi cho người dùng truy cập.

## Dùng thử

Tải tệp `*-Q4_K_M.gguf` và `Modelfile` của bản 1.7B vào một thư mục, cài [Ollama](https://ollama.com/), rồi chạy trong thư mục đó:

```bash
ollama create hitechcloud-assistant-1.7b -f Modelfile
```

```bash
ollama run hitechcloud-assistant-1.7b "HiTechCloud cung cấp dịch vụ gì?"
```

Máy chủ GPU, Python và mẫu câu hỏi kèm tài liệu: xem [Hướng dẫn sử dụng](docs/USAGE.md).

## Giới hạn

- Mô hình nhỏ có thể trả lời sai hoặc đưa đường dẫn không tồn tại, nhất là khi hỏi mà không kèm tài liệu.
- Mô hình không biết giá hiện hành, trạng thái dịch vụ hay tài khoản của bạn.
- Mô hình không nhớ chính xác điều luật. Khi hỏi về pháp luật, hãy đưa văn bản đang có hiệu lực vào câu hỏi.
- Không dùng để thay tư vấn pháp lý, y tế hoặc tài chính.

## Dữ liệu và quyền riêng tư

Mô hình học từ nội dung đã công bố trên website HiTechCloud và, từ v1.1, các nguồn mở có giấy phép rõ ràng. Không có dữ liệu khách hàng, yêu cầu hỗ trợ, hoá đơn hay hội thoại. Danh sách nguồn và [bộ dữ liệu 282.558 mẫu](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/gov-dataset-v1.0.0) được công bố; xem [Dữ liệu huấn luyện](docs/DATASET.md).

## Giấy phép

Mã nguồn, tài liệu, hình ảnh và phần tinh chỉnh của HiTechCloud trong các mô hình phát hành kèm hai tệp này áp dụng **đồng thời** hai giấy phép:

- [MIT + No Claude License (MITNC-1.0)](LICENSE): không cấp quyền cho Anthropic và các hệ thống hoạt động vì lợi ích của Anthropic.
- [MIT + No Capture License (MITNC-1.1)](LICENSE-MITNC-1.1): không cấp quyền cho các đơn vị làm AI hạn chế nghiên cứu công khai hoặc chỉ mở mô hình mạnh cho nhóm được chọn.

Mọi người khác được dùng, sửa đổi và thương mại hoá tự do. Đây là giấy phép công khai mã nguồn, không phải giấy phép nguồn mở theo OSI.

Mô hình gốc vẫn theo Apache-2.0, riêng Llama-HiTechCloud-Open-3B theo Llama 3.2 Community License (**Built with Llama**). Phiên bản và mô hình phát hành không kèm hai tệp này giữ giấy phép ghi trong bản đó. Nội dung website trong `data/raw` thuộc bản quyền HiTechCloud; `data/gov` theo giấy phép của từng nguồn. Chi tiết trong [NOTICE](NOTICE).

Muốn tự huấn luyện hoặc đóng góp: xem [Tài liệu kỹ thuật](docs/DEVELOPMENT.md).
