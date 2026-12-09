# Xác nhận review lượt 2 — mốc 09

**Kết luận Reviewer:** `PASS WITH OPEN ITEMS` trong phạm vi snapshot xác nhận.

- Snapshot: `moc-09-confirmation-scope.json`; Reviewer xác minh **12/12 SHA-256** khớp trước/sau; HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`.
- Các finding Low đã xử lý: mô tả PyMuPDF `sort` trong §2 theo output/version (bao gồm thay đổi v1.24.11); partial OCR dẫn đúng API; header risk ledger cập nhật mốc 09; license VOER không còn được khẳng định và đang ở trạng thái chưa xác minh.
- **Finding Low còn lại tại dòng 150 trong snapshot:** mục nguồn PyMuPDF vẫn viết “`sort` chỉ là sắp tọa độ”, chưa đồng nhất với §2. API hiện hành phân biệt output block với `text`/`words`. Sau khi Reviewer kết thúc, Dev đã sửa mục nguồn theo nuance output/version và bỏ khẳng định quá mức. Sửa trực tiếp này không thuộc snapshot và chưa được Reviewer kiểm tra thêm; không mở lượt review thứ ba theo quy trình tối đa hai lượt.
- AC-P01..P07 vẫn chưa tick. Không có xác nhận converter, dataset/gold set, benchmark hay số đo.
- Rủi ro còn mở: RV-01/02/03/05/07/08. Review không phải nghiệm thu nghiên cứu.

Xem kết quả reviewer gốc trong nhật ký lượt xác nhận; snapshot và handoff: `moc-09-confirmation-scope.json`, `moc-09-confirmation-handoff.md`.
## Ghi nhận sau khi snapshot review kết thúc

- Sau khi lượt 2 kết thúc, Dev sửa mục nguồn PyMuPDF theo finding Low còn lại; đồng thời đổi mô tả Basic Vietnamese từ “ứng viên PDF born-digital” thành “ứng viên cần tải và kiểm tra text layer” vì file PDF chưa được mở/audit.
- Các sửa đổi sau snapshot ảnh hưởng `docs/hoc-cung-du-an/07-chuyen-doi-pdf-ocr-bang-hinh.md` và `TIEN_DO.md`; do đó snapshot lượt 2 hiện không khớp 2 input đã thay đổi. Reviewer đã xác nhận 12/12 trước/sau review tại thời điểm review, không xác minh hai sửa đổi cuối.
- `git diff --check` không báo lỗi whitespace ở lần kiểm tra cuối; không chạy tests, OCR hay benchmark.
