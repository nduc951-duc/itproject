# Review lượt 1 — mốc 09: chuyển đổi tài liệu

**Kết luận Reviewer:** `PASS WITH OPEN ITEMS` cho phạm vi tài liệu lý thuyết/protocol. Không có finding Critical/High/Medium; 3 finding Low được Dev xử lý trước lượt xác nhận.

- Snapshot review lượt 1: `moc-09-review-scope.json`; 9/9 SHA-256 khớp trước và sau; HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`.
- **LOW 1 — PyMuPDF sort behavior:** phân biệt `blocks` với `text`/`words`, ghi API thay đổi từ v1.24.11, nêu rõ phụ thuộc output/version và vẫn không bảo đảm thứ tự đọc nhiều cột. Đã sửa trong Bài 07 §2 và thêm hàng `PYMUPDF_PAGE` vào reading matrix.
- **LOW 2 — partial OCR citation:** claim đúng nhưng trước đó dẫn Appendix 1 không chứa chi tiết. Đã dẫn API `Page.get_textpage_ocr` chính xác và thêm vào reading matrix.
- **LOW 3 — risk ledger header:** trước đó ghi mốc 08. Đã đổi thành cập nhật mốc 09 sau review lượt 1.
- Reviewer không truy cập được trang chính thức VOER để xác minh license. Đã hạ VOER thành nguồn discovery; license không xác nhận và không dùng cho corpus cho tới khi xác minh theo từng tài liệu/tài sản.
- AC-P01..P07 chưa tick. Chưa có converter, tệp mẫu được audit, gold set hoặc số đo; rasterized paired pages vẫn chỉ là scan mô phỏng.
- Giới hạn và việc còn mở: RV-01/02/03/05/07/08; chưa nghiệm thu nghiên cứu.

Xem snapshot review lượt 1 tại `moc-09-review-scope.json` và handoff tại `moc-09-handoff.md`.
