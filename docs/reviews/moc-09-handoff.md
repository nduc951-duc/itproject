# Handoff review — mốc 09: chuyển đổi PDF, OCR, bảng và hình

- Phạm vi: Bài 07 là bài học lý thuyết + protocol; không code converter, không tải dữ liệu, không chạy OCR hay benchmark.
- Câu trả lời người dùng về mẫu: chưa có tài liệu; đề nghị tìm nguồn công khai phù hợp. Nguồn ứng viên được ghi rõ trạng thái giấy phép và chưa đưa vào corpus.
- Đầu ra chính: `docs/hoc-cung-du-an/07-chuyen-doi-pdf-ocr-bang-hinh.md`; reading matrix; TIEN_DO; RV-08.
- Đề nghị Reviewer xác minh: (1) giới hạn thứ tự đọc PyMuPDF và partial OCR; (2) OCR Tesseract Vietnamese/deskew; (3) mô tả table strategy pdfplumber và Docling/TEDS không phóng đại; (4) metric/tên gọi/giới hạn; (5) license claims Basic Vietnamese/VOER và phân biệt rasterized scan mô phỏng; (6) đủ nhấn mạnh mọi số liệu còn là đề xuất, chưa thực nghiệm; (7) AC-P01..P07 và RV-08 cập nhật chính xác.
- Không tick AC. Chưa có corpus/gold set, source PDF cụ thể chưa được tải/audit, chưa đo chất lượng, thời gian hay chi phí.
- Hạn chế/việc cần tiếp tục: tìm nguồn scan tiếng Việt cho phép sử dụng, kiểm tra license từng tài sản trong PDF, tạo 20–30 trang gold có đại diện, chốt normalization/tokenization và rubric; RV-01/02/03/05/07 tiếp tục mở.
- Repo đóng băng từ lúc tạo `moc-09-review-scope.json` cho đến khi reviewer kết thúc. Tối đa 2 lượt theo quy trình đã thiết lập.
