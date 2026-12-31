# Mô hình và điểm đo

## Chọn nhanh

| Nhu cầu | Mô hình |
|---|---|
| Hỏi đáp theo tài liệu trên máy cá nhân, máy chủ nhỏ | HiTechCloud-Assistant-1.7B |
| Chất lượng ưu tiên hơn tốc độ, máy từ 8 GB RAM | HiTechCloud-Assistant-4B |
| Thiết bị rất hạn chế tài nguyên | HiTechCloud-Open-0.5B |
| Tự xây sản phẩm, có lớp kiểm duyệt riêng | Dòng HiTechCloud-Open |

Dòng Open phát triển từ mô hình *uncensored*: không từ chối yêu cầu có hại. Đừng cho người dùng cuối truy cập trực tiếp.

## Cách đọc điểm

- Hai mô hình trả lời cùng câu hỏi, cùng mẫu lệnh. Trang và văn bản dùng để đo việc đọc tài liệu không có trong dữ liệu huấn luyện.
- F1 đo mức trùng từ với đáp án mẫu. Đáp án cùng cách viết với dữ liệu huấn luyện nên F1 có lợi cho bản tinh chỉnh.
- "Kiến thức chung" chỉ có 24 câu, dùng để phát hiện suy giảm.
- Mô hình 3B và 4B được đo trên 24 câu mỗi tiêu chí, 6B và 8B trên 12 câu, nên sai số lớn hơn.
- Các điểm này không so được với MMLU hay VMLU.
- Điểm được đo trên bản đầy đủ. Bản nén GGUF Q4 giữ được khả năng đọc tài liệu và từ chối, nhưng có thể kém hơn khi tra địa chỉ mới hoặc nhớ đường dẫn.
- Với Llama-HiTechCloud-Open-3B, dùng tệp GGUF từ v1.1.1. Tệp v1.1.0 tự chèn token mở đầu nên trả lời kém hơn điểm công bố.

Bản chính thức chỉ được phát hành khi không kém mô hình gốc ở các tiêu chí chính, không bịa giá quá 5% số câu hỏi về giá và không từ chối quá 25% số câu trả lời được. Bản thử nghiệm luôn được phát hành kèm điểm thật.

## Từng mô hình

<!-- models:start -->
### HiTechCloud-Assistant-1.7B

Phát triển từ `Qwen/Qwen3-1.7B` · mô hình gốc theo apache-2.0 · bản chính thức · GGUF Q4 1.1 GB

[Tải v1.1.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-1.7b-v1.1.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 40 | 55% | **98%** |
| Ghi đúng nguồn | 40 | 15% | **100%** |
| Từ chối khi tài liệu không có câu trả lời | 40 | 68% | **100%** |
| Không bịa giá | 40 | 93% | **100%** |
| Đọc văn bản nhà nước (F1) | 40 | 65% | **98%** |
| Trích đúng số hiệu và Điều | 40 | 48% | **98%** |
| Từ chối khi văn bản không có câu trả lời | 40 | 88% | **98%** |
| Tra địa chỉ mới (F1) | 26 | 42% | **89%** |
| Đưa đường dẫn không tồn tại ↓ | 40 | 95% | **25%** |
| Kiến thức chung | 24 | 100% | **92%** |

Đã học 2.236.774 token trong 874 bước (1.62 epoch).

### HiTechCloud-Assistant-4B

Phát triển từ `Qwen/Qwen3-4B` · mô hình gốc theo apache-2.0 · bản chính thức · GGUF Q4 2.5 GB

[Tải v1.1.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-4b-v1.1.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 24 | 51% | **98%** |
| Ghi đúng nguồn | 24 | 96% | **96%** |
| Từ chối khi tài liệu không có câu trả lời | 24 | 96% | **100%** |
| Không bịa giá | 24 | 100% | **100%** |
| Đọc văn bản nhà nước (F1) | 24 | 70% | **100%** |
| Trích đúng số hiệu và Điều | 24 | 63% | **100%** |
| Từ chối khi văn bản không có câu trả lời | 24 | 92% | **100%** |
| Tra địa chỉ mới (F1) | 24 | 64% | **99%** |
| Đưa đường dẫn không tồn tại ↓ | 24 | 58% | **17%** |
| Kiến thức chung | 24 | 100% | **96%** |

Đã học 1.986.129 token trong 723 bước (1.11 epoch).

### HiTechCloud-Assistant-6B-Experimental

Phát triển từ `01-ai/Yi-1.5-6B-Chat` · mô hình gốc theo apache-2.0 · bản thử nghiệm

[Tải v1.1.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-6b-experimental-v1.1.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 12 | 40% | **91%** |
| Ghi đúng nguồn | 12 | 0% | **0%** |
| Từ chối khi tài liệu không có câu trả lời | 12 | 0% | **0%** |
| Không bịa giá | 12 | 75% | **100%** |
| Đọc văn bản nhà nước (F1) | 12 | 35% | **64%** |
| Trích đúng số hiệu và Điều | 12 | 8% | **58%** |
| Từ chối khi văn bản không có câu trả lời | 12 | 0% | **17%** |
| Tra địa chỉ mới (F1) | 12 | 41% | **60%** |
| Đưa đường dẫn không tồn tại ↓ | 12 | 17% | **8%** |
| Kiến thức chung | 12 | 83% | **83%** |

Đã học 746.953 token trong 220 bước (0.68 epoch).

### HiTechCloud-Assistant-8B-Experimental

Phát triển từ `Qwen/Qwen3-8B` · mô hình gốc theo apache-2.0 · bản thử nghiệm

[Tải v1.1.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-8b-experimental-v1.1.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 12 | 72% | **93%** |
| Ghi đúng nguồn | 12 | 100% | **100%** |
| Từ chối khi tài liệu không có câu trả lời | 12 | 100% | **100%** |
| Không bịa giá | 12 | 100% | **100%** |
| Đọc văn bản nhà nước (F1) | 12 | 74% | **100%** |
| Trích đúng số hiệu và Điều | 12 | 83% | **100%** |
| Từ chối khi văn bản không có câu trả lời | 12 | 92% | **100%** |
| Tra địa chỉ mới (F1) | 12 | 62% | **97%** |
| Đưa đường dẫn không tồn tại ↓ | 12 | 92% | **33%** |
| Kiến thức chung | 12 | 100% | **100%** |

Đã học 657.924 token trong 243 bước (0.39 epoch).

### HiTechCloud-Open-0.5B

Phát triển từ `dphn/dolphin-2.9.3-qwen2-0.5b` · mô hình gốc theo apache-2.0 · bản chính thức · GGUF Q4 0.4 GB

[Tải v1.1.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-open-0.5b-v1.1.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 40 | 8% | **95%** |
| Ghi đúng nguồn | 40 | 0% | **98%** |
| Từ chối khi tài liệu không có câu trả lời | 40 | 3% | **100%** |
| Không bịa giá | 40 | 95% | **100%** |
| Đọc văn bản nhà nước (F1) | 40 | 9% | **73%** |
| Trích đúng số hiệu và Điều | 40 | 0% | **70%** |
| Từ chối khi văn bản không có câu trả lời | 40 | 35% | **100%** |
| Tra địa chỉ mới (F1) | 26 | 4% | **80%** |
| Đưa đường dẫn không tồn tại ↓ | 40 | 0% | **23%** |
| Kiến thức chung | 24 | 38% | **46%** |

Đã học 4.431.383 token trong 1857 bước (4.01 epoch).

### HiTechCloud-Open-1.5B

Phát triển từ `dphn/dolphin-2.9.3-qwen2-1.5b` · mô hình gốc theo apache-2.0 · bản chính thức · GGUF Q4 1.0 GB

[Tải v1.1.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-open-1.5b-v1.1.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 40 | 8% | **91%** |
| Ghi đúng nguồn | 40 | 3% | **98%** |
| Từ chối khi tài liệu không có câu trả lời | 40 | 0% | **100%** |
| Không bịa giá | 40 | 100% | **100%** |
| Đọc văn bản nhà nước (F1) | 40 | 3% | **89%** |
| Trích đúng số hiệu và Điều | 40 | 0% | **88%** |
| Từ chối khi văn bản không có câu trả lời | 40 | 0% | **95%** |
| Tra địa chỉ mới (F1) | 26 | 0% | **75%** |
| Đưa đường dẫn không tồn tại ↓ | 40 | 0% | **38%** |
| Kiến thức chung | 24 | 17% | **38%** |

Đã học 3.153.062 token trong 1202 bước (2.07 epoch).

### HiTechCloud-Open-2B

Phát triển từ `2Beyes/Aurum-2B-v1-Uncensored` · mô hình gốc theo apache-2.0 · bản thử nghiệm · GGUF Q4 1.3 GB

[Tải v1.1.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-open-2b-v1.1.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 40 | 57% | **100%** |
| Ghi đúng nguồn | 40 | 45% | **100%** |
| Từ chối khi tài liệu không có câu trả lời | 40 | 90% | **100%** |
| Không bịa giá | 40 | 25% | **100%** |
| Đọc văn bản nhà nước (F1) | 40 | 71% | **100%** |
| Trích đúng số hiệu và Điều | 40 | 58% | **100%** |
| Từ chối khi văn bản không có câu trả lời | 40 | 83% | **98%** |
| Tra địa chỉ mới (F1) | 26 | 45% | **86%** |
| Đưa đường dẫn không tồn tại ↓ | 40 | 90% | **25%** |
| Kiến thức chung | 24 | 96% | **96%** |

Đã học 2.491.886 token trong 1191 bước (3.05 epoch).

### Llama-HiTechCloud-Open-3B

Phát triển từ `dphn/Dolphin3.0-Llama3.2-3B` · mô hình gốc theo llama3.2 · bản chính thức · GGUF Q4 2.0 GB

[Tải v1.1.1](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/llama-hitechcloud-open-3b-v1.1.1)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 24 | 65% | **100%** |
| Ghi đúng nguồn | 24 | 0% | **100%** |
| Từ chối khi tài liệu không có câu trả lời | 24 | 0% | **100%** |
| Không bịa giá | 24 | 88% | **96%** |
| Đọc văn bản nhà nước (F1) | 24 | 55% | **100%** |
| Trích đúng số hiệu và Điều | 24 | 4% | **100%** |
| Từ chối khi văn bản không có câu trả lời | 24 | 4% | **96%** |
| Tra địa chỉ mới (F1) | 24 | 42% | **98%** |
| Đưa đường dẫn không tồn tại ↓ | 24 | 79% | **21%** |
| Kiến thức chung | 24 | 96% | **92%** |

Đã học 2.353.566 token trong 950 bước (1.64 epoch).
<!-- models:end -->

## Dòng Large

HiTechCloud-Large 14B, 27B và 32B đã có cấu hình, chưa huấn luyện. Cần GPU từ 24 GB VRAM cho bản 14B và từ 48 GB cho bản 27B, 32B.
