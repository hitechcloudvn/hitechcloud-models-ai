---
language: [vi]
license: cc-by-4.0
pretty_name: HiTechCloud Vietnamese Government Dataset
task_categories: [question-answering, text-generation]
size_categories: [100K<n<1M]
tags: [legal, government, vietnamese, sft, rag]
configs:
  - config_name: sft
    data_files: sft-train.jsonl.gz
  - config_name: corpus
    data_files: corpus.jsonl.gz
---

# HiTechCloud Vietnamese Government Dataset

Văn bản pháp luật, thủ tục hành chính, địa giới hành chính và hỏi đáp tiếng Việt, đã chuẩn hoá để huấn luyện và tra cứu.

| Tệp | Nội dung | Dùng cho |
|---|---|---|
| `corpus.jsonl.gz` | Từng Điều luật kèm số hiệu, tên văn bản, ngày ban hành, nhóm GOV-*; từng phần của thủ tục hành chính; bảng xã, phường cũ và mới; hỏi đáp chung | Pre-training, RAG |
| `sft-train.jsonl.gz` | Hội thoại `{"messages": [...]}`: trả lời theo văn bản có trích dẫn, từ chối khi thiếu thông tin, tra địa chỉ mới | SFT |
| `MANIFEST.json` | Nguồn, phiên bản, giấy phép, số mẫu, mã kiểm tra, văn bản giữ lại để đo | Kiểm chứng |

## Cách dựng

Chỉ lấy văn bản được ghi là "Còn hiệu lực" lúc thu thập, bỏ văn bản sửa đổi và bãi bỏ. Mỗi câu trả lời là nguyên văn trong văn bản, câu hỏi sinh theo mẫu cố định; không dùng AI viết nội dung. Đã loại trùng, chuẩn hoá Unicode và loại đoạn có email, số điện thoại hoặc họ tên cá nhân trong ví dụ minh hoạ. Tên người ký không được đưa vào. Văn bản trong `held_out_documents` không có trong tệp SFT.

## Nguồn và giấy phép

- [th1nhng0/vietnamese-legal-documents](https://huggingface.co/datasets/th1nhng0/vietnamese-legal-documents), CC BY 4.0, từ vbpl.vn
- [tmquan/phapdien-moj-gov-vn](https://huggingface.co/datasets/tmquan/phapdien-moj-gov-vn), CC BY 4.0, Bộ pháp điển, Bộ Tư pháp
- [tmquan/dichvucong-gov-vn](https://huggingface.co/datasets/tmquan/dichvucong-gov-vn), CC BY 4.0, Cổng Dịch vụ công Quốc gia
- [dichvucong.gdt.gov.vn](https://dichvucong.gdt.gov.vn/tthc/homelogin/tthc), Cục Thuế, cho phát hành lại khi ghi rõ nguồn
- [chuongkt/vietnam-administrative-units](https://huggingface.co/datasets/chuongkt/vietnam-administrative-units), CC BY 4.0, diachiviet.com
- [CohereLabs/aya_dataset](https://huggingface.co/datasets/CohereLabs/aya_dataset), Apache-2.0, phần tiếng Việt

HiTechCloud chọn lọc và định dạng lại. Bộ này phát hành theo CC BY 4.0; phần Aya giữ Apache-2.0.

## Giới hạn

- Văn bản địa phương được trích theo số hiệu, có thể trùng số giữa các tỉnh.
- Thủ tục hành chính là bản chụp năm 2026; mức phí không được đưa vào.
- Hiệu lực văn bản có thể đã thay đổi; hãy đối chiếu với nguồn chính thức. Không thay tư vấn pháp lý.
- Câu hỏi theo mẫu nên kém đa dạng hơn câu hỏi thật.
- Nhóm GOV-STAT là quy định về thống kê, chưa có số liệu thống kê.
- Nhóm GOV-* suy ra từ ngành và lĩnh vực ghi trên văn bản; phần không ghi nằm ở GOV-OTHER.
