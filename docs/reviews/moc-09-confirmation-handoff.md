# Handoff xác nhận review — mốc 09

- Phạm vi lượt 2: chỉ xác nhận ba finding Low từ `moc-09-review.md` và cập nhật trạng thái VOER sau khi URL chính thức không truy cập được.
- Đã sửa: PyMuPDF `sort` mô tả riêng theo output/version và thêm ghi chú thay đổi v1.24.11; partial OCR dẫn API `Page.get_textpage_ocr`; header `docs/RUI_RO.md` chuyển từ mốc 08 sang mốc 09.
- Đã hạ claim VOER: license chưa xác minh, không có item/file nào được đưa vào corpus. Basic Vietnamese vẫn chỉ là ứng viên; chưa audit PDF/tài sản nhúng.
- Review lượt 1 và kết luận được ghi tại `moc-09-review.md`; snapshot gốc tại `moc-09-review-scope.json`.
- Vui lòng đọc lại đúng các đoạn và xác minh tất cả SHA-256 trong `moc-09-confirmation-scope.json` trước/sau review. Không sửa file, không chạy tests/benchmark, không tick AC.
- Giới hạn còn lại không thuộc finding xác nhận: chưa converter, corpus, gold set hay phép đo; AC-P01..P07 chưa tick; RV-01/02/03/05/07/08 vẫn mở.
