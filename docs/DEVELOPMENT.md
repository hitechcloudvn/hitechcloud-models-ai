# Tài liệu kỹ thuật

## Quy trình

1. `pipeline.data` dựng tập huấn luyện và bộ câu hỏi đo từ `data/`.
2. `pipeline.train` tinh chỉnh LoRA hoặc QLoRA theo `configs/*.yaml`, dừng khi hết số epoch hoặc hết thời gian cho phép. `rounds` nối nhiều lượt liên tiếp; `resume_run_id` học tiếp từ bản trước.
3. `pipeline.evaluate` đo mô hình gốc và bản tinh chỉnh trên cùng câu hỏi.
4. `pipeline.export` gộp trọng số, viết model card, giấy phép và ghi công.

Bản chính thức bị chặn nếu kém mô hình gốc ở các chỉ số chính, bịa giá hoặc từ chối quá nhiều (`gate` trong `pipeline/evaluate.py`). Bản thử nghiệm luôn được phát hành dạng *pre-release* kèm điểm thật.

Để phát hành phiên bản mới, đổi `VERSION` trên nhánh `main`. Mô hình 14B (từ 24 GB VRAM) và 27B–32B (từ 48 GB VRAM) cần máy có nhãn `self-hosted, gpu` và phải chạy tay theo tên cấu hình.

Nếu chỉ bước đóng gói lỗi, chạy lại *Train and release* với `model` và `run_id` của lần đã huấn luyện để phát hành mà không phải huấn luyện lại. Nếu model chưa đạt cổng chất lượng vì học chưa đủ, dùng `resume_run_id` để học tiếp từ lần đó. Nếu chỉ phần benchmark lỗi hoặc quá giờ, dùng `bench_run_id`.

## Dữ liệu

| Nguồn | Dùng cho |
|---|---|
| `https://hitechcloud.vn/llms-full.txt`, bản chụp trong `data/raw` | Hỏi đáp về dịch vụ, trả lời theo tài liệu, từ chối khi thiếu thông tin |
| Tên các chính sách và điều khoản đã công bố trên website | Chỉ đường tới văn bản, không trích nội dung |
| `data/gov`: văn bản pháp luật, địa giới hành chính, hỏi đáp chung | Đọc văn bản nhà nước, trích dẫn đúng số hiệu và Điều, tra địa chỉ mới |

Giá bị loại khỏi câu trả lời học thuộc vì sẽ lỗi thời. Một phần tám số trang được giữ riêng để đo. Repo này công khai: không thêm ticket, hoá đơn, hội thoại, thông tin khách hàng hay tài liệu nội bộ.

### Bộ dữ liệu mở `data/gov`

| Mã | Nội dung | Nguồn |
|---|---|---|
| GOV-LAW, GOV-ADMIN, GOV-STAT, GOV-EDU, GOV-ENV, GOV-HEALTH, GOV-FIN | Điều luật trích nguyên văn từ luật, nghị định, thông tư trung ương ban hành từ 2018, được ghi là còn hiệu lực | `th1nhng0/vietnamese-legal-documents`, CC BY 4.0 |
| GOV-PROC | Thủ tục hành chính: hồ sơ, trình tự, thời hạn, điều kiện, kết quả, cơ quan, căn cứ pháp lý; thủ tục thuế lấy từ cổng của Cục Thuế | `tmquan/dichvucong-gov-vn`, CC BY 4.0; dichvucong.gdt.gov.vn, ghi rõ nguồn |
| Chỉ trong bộ đầy đủ | Bộ pháp điển, văn bản địa phương | `tmquan/phapdien-moj-gov-vn`, CC BY 4.0 |
| GOV-GEO | Xã, phường cũ và đơn vị mới từ 01/07/2025 | `chuongkt/vietnam-administrative-units`, CC BY 4.0 |
| GENERAL | Hỏi đáp tiếng Việt do người viết | `CohereLabs/aya_dataset`, Apache-2.0 |

GOV-QA không phải nguồn riêng: đó là các câu hỏi sinh từ những nhóm trên, một phần tám số văn bản được giữ lại để đo (`gov_*`). GOV-STAT hiện chỉ có quy định về thống kê, chưa có số liệu thống kê.

`pipeline.sources` làm các bước: tải theo phiên bản cố định, đối chiếu giấy phép, tách văn bản thành Điều, chuẩn hoá Unicode, loại trùng và thông tin liên hệ, rồi đóng gói. `data/gov/MANIFEST.json` ghi nguồn, phiên bản, giấy phép, mã kiểm tra, số mẫu và **các nguồn đã xem nhưng không dùng kèm lý do**. Câu trả lời luôn là nguyên văn trong văn bản, không do AI viết.

```bash
pip install duckdb && python -m pipeline.sources --raw build/raw --download
```

Repo chỉ giữ một phần nhỏ để dựng lại được kết quả. Bộ đầy đủ (hơn 250.000 mẫu SFT) nằm ở bản phát hành `gov-dataset-v1.0.0`; địa chỉ và mã kiểm tra trong `data/gov/FULL.json`. `dataset_rows` trong `configs/` là số mẫu lấy từ bộ này, mỗi vòng một phần khác nhau. Dựng lại bộ đầy đủ:

```bash
python -m pipeline.sources --raw build/raw --full build/dataset
```

Mức phí không được đưa vào vì sẽ lỗi thời. Các trang .gov.vn chặn truy cập tự động thì không vượt qua; tin bài trên các cổng cần được cơ quan chủ quản cho phép.

Thêm nguồn mới vào `SOURCES` chỉ khi giấy phép cho phép phát hành mô hình phái sinh.

`train.jsonl` theo dạng `{"messages": [...]}`, dùng được với TRL và NVIDIA NeMo.

Cập nhật dữ liệu:

```bash
python -m pipeline.data --refresh --out build/data
```

## Chạy tại chỗ

```bash
pip install torch -r requirements.txt pytest && pytest
```

```bash
python -m pipeline.data --out build/data && python -m pipeline.train --config configs/hitechcloud-assistant-1.7b.yaml --data build/data --out build/adapter
```

## Đăng lên Hugging Face

Các tệp của mỗi bản phát hành là nội dung hoàn chỉnh của một repo Hugging Face; `README.md` là model card.

```bash
hf upload TEN_TO_CHUC/HiTechCloud-Assistant-1.7B model
```

## Đặt tên và ghi công

Tên có thể đổi trong `configs/`, nhưng model card và `NOTICE` phải ghi mô hình gốc. Giấy phép Llama 3.2 buộc tên bắt đầu bằng "Llama" và phải có dòng "Built with Llama".
