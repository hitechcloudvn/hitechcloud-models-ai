<p align="center"><img src="images/banner-vi.png" alt="HiTechCloud Models"></p>

# Showcase: HiTechCloud Models

[English](SHOWCASE.md) · **Tiếng Việt** · [Về README](../../README.vi.md)

Mô hình ngôn ngữ tiếng Việt nhỏ gọn, trả lời theo tài liệu của bạn, chạy ngay trên máy của bạn.

Tải về: [PowerPoint](hitechcloud-models-ai-vi.pptx) · [PDF](hitechcloud-models-ai-vi.pdf)

## Vì sao cần mô hình nhỏ của riêng mình

| Trước đây | Với dự án này |
| --- | --- |
| Không phải tài liệu nào cũng gửi ra dịch vụ AI bên ngoài được | Mô hình chạy trên máy của bạn, bằng CPU hoặc GPU |
| Mô hình chung hay đoán khi không biết | Mô hình này được dạy nói rõ là tài liệu không có thông tin |
| Giá ghi trong câu trả lời nhanh lỗi thời | Mô hình dẫn tới trang giá hiện hành thay vì đưa ra con số |

## Mô hình được dạy điều gì

<img src="images/features-vi.png" alt="Trả lời theo tài liệu; Biết nói không biết; Không bịa giá; Văn bản nhà nước">

## Hình ảnh thực tế

**Câu trả lời thật trước và sau tinh chỉnh**

<img src="../../docs/presentation/images/shot-showcase.png" alt="Câu trả lời thật trước và sau tinh chỉnh">

**Điểm của các mô hình trước và sau tinh chỉnh**

<img src="../../docs/presentation/images/shot-scores.png" alt="Điểm của các mô hình trước và sau tinh chỉnh">

## Từ trang web tới bản phát hành

<img src="images/flow-vi.png" alt="Thu thập → Chuẩn bị → Tinh chỉnh → Đo → Phát hành">

## Chọn mô hình nào

| Thành phần | Nhiệm vụ |
| --- | --- |
| Assistant-1.7B | Lựa chọn mặc định cho laptop, máy chủ nhỏ; từ Qwen3-1.7B |
| Assistant-4B | Ưu tiên chất lượng hơn tốc độ, máy từ 8 GB RAM; từ Qwen3-4B |
| Assistant-6B, 8B | Bản thử nghiệm để nghiên cứu; từ Yi-1.5-6B-Chat và Qwen3-8B |
| Open-0.5B, 1.5B, 2B | Cho nhà phát triển, thiết bị ít tài nguyên; từ Dolphin 2.9.3 Qwen2, Aurum 2B |
| Llama-Open-3B | Cho nhà phát triển, máy trạm; từ Dolphin 3.0 Llama 3.2 3B |
| Large 14B, 27B, 32B | Cho máy chủ GPU, đang chuẩn bị; từ Qwen3, Qwen3.5, Qwen3.6 |

## Dùng thử bản 1.7B

1. Tải tệp Q4_K_M và Modelfile ở mục Releases
2. Cài Ollama rồi chạy hai lệnh ở trên
3. Đưa tài liệu vào câu hỏi theo mẫu trong docs/USAGE.md
4. Thử câu hỏi của bạn và so với bảng điểm trong docs/MODELS.md

```bash
# put *-Q4_K_M.gguf and Modelfile of the 1.7B release
# in one folder, install Ollama, then run there:
ollama create hitechcloud-assistant-1.7b -f Modelfile

ollama run hitechcloud-assistant-1.7b \
  "HiTechCloud cung cấp dịch vụ gì?"
```

## Đọc trước khi dùng

- **Mô hình nhỏ vẫn trả lời sai.** Có thể sai hoặc đưa đường dẫn không tồn tại, nhất là khi hỏi mà không kèm tài liệu.
- **Câu hỏi chung giảm điểm nhẹ.** Bản 1.7B giảm từ 100 còn 92 phần trăm ở các câu không liên quan tới HiTechCloud.
- **Dòng Open không có lớp kiểm duyệt.** Phát triển từ mô hình uncensored, không từ chối yêu cầu có hại. Cần tự đặt lớp kiểm duyệt.
- **Không thay tư vấn chuyên môn.** Hỏi về pháp luật thì đưa văn bản đang có hiệu lực vào câu hỏi và kiểm tra lại câu trả lời.

## Xem trước bài giới thiệu

[<img src="images/deck-vi.png" alt="Xem trước bài giới thiệu">](hitechcloud-models-ai-vi.pdf)
