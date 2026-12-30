<p align="center"><img src="docs/presentation/images/banner-vi.png" alt="HiTechCloud Models: Mô hình ngôn ngữ tiếng Việt nhỏ gọn, trả lời theo tài liệu của bạn, chạy ngay trên máy của bạn"></p>

# HiTechCloud Models

[English](README.md) · **Tiếng Việt**

HiTechCloud Models là họ mô hình ngôn ngữ nhỏ, trả lời bằng tiếng Việt theo tài liệu bạn đưa vào. Mô hình chạy trên laptop hoặc máy chủ của bạn, nên câu hỏi và tài liệu không phải gửi cho bên thứ ba. Phần tinh chỉnh dạy ba thói quen: ghi nguồn, nói rõ khi tài liệu không có câu trả lời và không đoán giá. Dữ liệu huấn luyện, điểm đo và cả ví dụ trả lời sai đều được công bố.

**Showcase**: [tính năng, luồng xử lý, thành phần](docs/presentation/SHOWCASE.vi.md) · **Bài giới thiệu**: [PowerPoint](docs/presentation/hitechcloud-models-ai-vi.pptx), [PDF](docs/presentation/hitechcloud-models-ai-vi.pdf)

<p align="center"><img src="docs/presentation/images/features-vi.png" alt="Mô hình được dạy điều gì: Trả lời theo tài liệu; Biết nói không biết; Không bịa giá; Văn bản nhà nước"></p>

<p align="center">
<img src="docs/presentation/images/shot-showcase.png" width="49%" alt="Câu trả lời thật trước và sau tinh chỉnh">
<img src="docs/presentation/images/shot-scores.png" width="49%" alt="Điểm của các mô hình trước và sau tinh chỉnh">
</p>

## Cách hoạt động

<p align="center"><img src="docs/presentation/images/flow-vi.png" alt="Thu thập → Chuẩn bị → Tinh chỉnh → Đo → Phát hành"></p>

## Khác gì mô hình gốc

Ví dụ và điểm của HiTechCloud-Assistant-1.7B nằm ở hình phía trên. Xem thêm câu trả lời thật, gồm cả ví dụ trả lời sai, ở [Showcase](docs/SHOWCASE.md).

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

Các bản đã phát hành: xem [Releases](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases).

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

## Tài liệu

- [Hướng dẫn sử dụng](docs/USAGE.md)
- [Showcase](docs/SHOWCASE.md)
- [Mô hình và điểm đo](docs/MODELS.md)
- [Dữ liệu huấn luyện](docs/DATASET.md)
- [Tài liệu kỹ thuật](docs/DEVELOPMENT.md): tự huấn luyện và đóng góp
- Bản trình bày chi tiết: [PowerPoint](docs/HiTechCloud-Models.pptx), [PDF](docs/HiTechCloud-Models.pdf)

## Giấy phép

Mã nguồn, tài liệu, hình ảnh và phần tinh chỉnh của HiTechCloud trong các mô hình phát hành kèm hai tệp này áp dụng **đồng thời** hai giấy phép:

- [MIT + No Claude License (MITNC-1.0)](LICENSE): không cấp quyền cho Anthropic và các hệ thống hoạt động vì lợi ích của Anthropic.
- [MIT + No Capture License (MITNC-1.1)](LICENSE-MITNC-1.1): không cấp quyền cho các đơn vị làm AI hạn chế nghiên cứu công khai hoặc chỉ mở mô hình mạnh cho nhóm được chọn.

Mọi người khác được dùng, sửa đổi và thương mại hoá tự do. Đây là giấy phép công khai mã nguồn, không phải giấy phép nguồn mở theo OSI.

Mô hình gốc vẫn theo Apache-2.0, riêng Llama-HiTechCloud-Open-3B theo Llama 3.2 Community License (**Built with Llama**). Phiên bản và mô hình phát hành không kèm hai tệp này giữ giấy phép ghi trong bản đó. Nội dung website trong `data/raw` thuộc bản quyền HiTechCloud; `data/gov` theo giấy phép của từng nguồn. Chi tiết trong [NOTICE](NOTICE).

## Tài liệu dự án

[Giấy phép](LICENSE) · [Thông báo pháp lý](NOTICE) · [Chính sách bảo mật](SECURITY.md) · [Đóng góp](CONTRIBUTING.md) · [Quy tắc ứng xử](CODE_OF_CONDUCT.md) · [Hỗ trợ](SUPPORT.md)
