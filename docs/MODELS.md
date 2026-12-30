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
- Mô hình 6B và 8B được đo trên ít câu hơn, nên sai số lớn hơn.
- Các điểm này không so được với MMLU hay VMLU.

Bản chính thức chỉ được phát hành khi không kém mô hình gốc ở các tiêu chí chính, không bịa giá quá 5% số câu hỏi về giá và không từ chối quá 25% số câu trả lời được. Bản thử nghiệm luôn được phát hành kèm điểm thật.

## Từng mô hình

<!-- models:start -->
### HiTechCloud-Assistant-1.7B

Phát triển từ `Qwen/Qwen3-1.7B` · mô hình gốc theo apache-2.0 · bản chính thức · GGUF Q4 1.1 GB

[Tải v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-1.7b-v1.0.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 60 | 57% | **98%** |
| Ghi đúng nguồn | 60 | 12% | **100%** |
| Từ chối khi tài liệu không có câu trả lời | 60 | 70% | **100%** |
| Không bịa giá | 60 | 88% | **100%** |
| Đưa đường dẫn không tồn tại ↓ | 60 | 90% | **43%** |
| Kiến thức chung | 24 | 100% | **92%** |

Đã học 435.871 token trong 229 bước (0.72 epoch).

### HiTechCloud-Assistant-4B

Phát triển từ `Qwen/Qwen3-4B` · mô hình gốc theo apache-2.0 · bản chính thức

Chưa phát hành.

### HiTechCloud-Assistant-6B-Experimental

Phát triển từ `01-ai/Yi-1.5-6B-Chat` · mô hình gốc theo apache-2.0 · bản thử nghiệm

[Tải v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-6b-experimental-v1.0.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 12 | 33% | **66%** |
| Ghi đúng nguồn | 12 | 0% | **0%** |
| Từ chối khi tài liệu không có câu trả lời | 12 | 0% | **0%** |
| Không bịa giá | 12 | 75% | **83%** |
| Đưa đường dẫn không tồn tại ↓ | 12 | 0% | **42%** |
| Kiến thức chung | 12 | 67% | **75%** |

Đã học 196.743 token trong 69 bước (0.27 epoch).

### HiTechCloud-Assistant-8B-Experimental

Phát triển từ `Qwen/Qwen3-8B` · mô hình gốc theo apache-2.0 · bản thử nghiệm

[Tải v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-assistant-8b-experimental-v1.0.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 12 | 72% | **74%** |
| Ghi đúng nguồn | 12 | 42% | **67%** |
| Từ chối khi tài liệu không có câu trả lời | 12 | 100% | **100%** |
| Không bịa giá | 12 | 100% | **100%** |
| Đưa đường dẫn không tồn tại ↓ | 12 | 67% | **67%** |
| Kiến thức chung | 12 | 100% | **100%** |

Đã học 47.682 token trong 26 bước (0.08 epoch).

### HiTechCloud-Open-0.5B

Phát triển từ `dphn/dolphin-2.9.3-qwen2-0.5b` · mô hình gốc theo apache-2.0 · bản chính thức · GGUF Q4 0.4 GB

[Tải v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-open-0.5b-v1.0.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 60 | 11% | **95%** |
| Ghi đúng nguồn | 60 | 0% | **93%** |
| Từ chối khi tài liệu không có câu trả lời | 60 | 7% | **100%** |
| Không bịa giá | 60 | 95% | **100%** |
| Đưa đường dẫn không tồn tại ↓ | 60 | 0% | **43%** |
| Kiến thức chung | 24 | 46% | **33%** |

Đã học 1.520.184 token trong 816 bước (2.55 epoch).

### HiTechCloud-Open-1.5B

Phát triển từ `dphn/dolphin-2.9.3-qwen2-1.5b` · mô hình gốc theo apache-2.0 · bản chính thức · GGUF Q4 1.0 GB

[Tải v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-open-1.5b-v1.0.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 60 | 7% | **89%** |
| Ghi đúng nguồn | 60 | 3% | **92%** |
| Từ chối khi tài liệu không có câu trả lời | 60 | 0% | **98%** |
| Không bịa giá | 60 | 100% | **100%** |
| Đưa đường dẫn không tồn tại ↓ | 60 | 0% | **23%** |
| Kiến thức chung | 24 | 12% | **17%** |

Đã học 422.620 token trong 225 bước (0.7 epoch).

### HiTechCloud-Open-2B

Phát triển từ `2Beyes/Aurum-2B-v1-Uncensored` · mô hình gốc theo apache-2.0 · bản thử nghiệm · GGUF Q4 1.3 GB

[Tải v1.0.0](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/hitechcloud-open-2b-v1.0.0)

| Tiêu chí | Số câu | Mô hình gốc | Sau tinh chỉnh |
|---|---:|---:|---:|
| Trả lời đúng theo tài liệu (F1) | 60 | 60% | **100%** |
| Ghi đúng nguồn | 60 | 27% | **100%** |
| Từ chối khi tài liệu không có câu trả lời | 60 | 95% | **100%** |
| Không bịa giá | 60 | 22% | **100%** |
| Đưa đường dẫn không tồn tại ↓ | 60 | 70% | **12%** |
| Kiến thức chung | 24 | 96% | **100%** |

Đã học 1.436.942 token trong 800 bước (2.5 epoch).

### Llama-HiTechCloud-Open-3B

Phát triển từ `dphn/Dolphin3.0-Llama3.2-3B` · mô hình gốc theo llama3.2 · bản chính thức

Chưa phát hành.
<!-- models:end -->

## Dòng Large

HiTechCloud-Large 14B, 27B và 32B đã có cấu hình, chưa huấn luyện. Cần GPU từ 24 GB VRAM cho bản 14B và từ 48 GB cho bản 27B, 32B.
