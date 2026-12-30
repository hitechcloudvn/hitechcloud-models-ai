# Dữ liệu huấn luyện

| Phần | Nội dung | Quy mô |
|---|---|---|
| Website HiTechCloud | Hỏi đáp về dịch vụ, trả lời theo tài liệu, từ chối khi thiếu thông tin | Hơn 900 trang |
| `data/gov` trong repo | Phần chọn lọc của dữ liệu mở, dùng cho mọi lần huấn luyện và để đo | Khoảng 2.000 bản ghi |
| [Bộ đầy đủ](https://github.com/hitechcloudvn/hitechcloud-models-ai/releases/tag/gov-dataset-v1.0.0) | Văn bản pháp luật, thủ tục hành chính, địa giới, hỏi đáp chung | 282.558 mẫu hội thoại, 207.584 bản ghi gốc |

Mỗi vòng huấn luyện dùng toàn bộ hai phần đầu và 1.000 mẫu rút ngẫu nhiên từ bộ đầy đủ. Các mô hình v1.0 chỉ học từ website HiTechCloud; dữ liệu mở được dùng từ v1.1.

## Nguồn mở

| Nhóm | Nội dung | Nguồn | Giấy phép |
|---|---|---|---|
| GOV-LAW, ADMIN, EDU, ENV, FIN, HEALTH, STAT, OTHER | Điều luật nguyên văn từ văn bản được ghi là còn hiệu lực | [vietnamese-legal-documents](https://huggingface.co/datasets/th1nhng0/vietnamese-legal-documents), [Bộ pháp điển](https://huggingface.co/datasets/tmquan/phapdien-moj-gov-vn) | CC BY 4.0 |
| GOV-PROC | Hồ sơ, trình tự, thời hạn, điều kiện, kết quả của thủ tục hành chính | [Cổng Dịch vụ công Quốc gia](https://huggingface.co/datasets/tmquan/dichvucong-gov-vn) | CC BY 4.0 |
| GOV-PROC, phần thuế | 137 thủ tục thuế | [Cổng dịch vụ công của Cục Thuế](https://dichvucong.gdt.gov.vn/tthc/homelogin/tthc) | Cho phát hành lại khi ghi rõ nguồn |
| GOV-GEO | Xã, phường cũ và đơn vị mới từ 01/07/2025 | [vietnam-administrative-units](https://huggingface.co/datasets/chuongkt/vietnam-administrative-units) | CC BY 4.0 |
| GENERAL | Hỏi đáp do người Việt viết | [Aya](https://huggingface.co/datasets/CohereLabs/aya_dataset) | Apache-2.0 |

GOV-STAT hiện chỉ có quy định về thống kê, chưa có số liệu.

## Nguyên tắc

1. **Giấy phép trước, dữ liệu sau.** Chỉ dùng nguồn cho phép phát hành mô hình phái sinh. Nguồn đã xem nhưng không dùng, kèm lý do, nằm trong [MANIFEST.json](../data/gov/MANIFEST.json).
2. **Trích nguyên văn.** Câu trả lời về văn bản và thủ tục là nội dung gốc, không do AI viết.
3. **Không có dữ liệu riêng tư.** Không dùng dữ liệu khách hàng, ticket, hoá đơn hay hội thoại. Đoạn có email, số điện thoại hoặc họ tên cá nhân trong ví dụ bị loại.
4. **Không dạy thông tin mau lỗi thời.** Giá dịch vụ bị loại khỏi câu trả lời học thuộc; mức phí thủ tục không được đưa vào.
5. **Tách phần đo.** Một phần tám số trang, văn bản và địa danh được giữ lại để đo, không có trong bất kỳ tệp huấn luyện nào.
6. **Dựng lại được.** Nguồn được ghim phiên bản; kết quả phải khớp mã kiểm tra trong [FULL.json](../data/gov/FULL.json).
