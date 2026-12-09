# Review lượt 1 — mốc 10: audit Basic Vietnamese

**Kết luận Reviewer:** `PASS WITH OPEN ITEMS` trong phạm vi audit; chưa nghiệm thu OCR hoặc gold.

- Snapshot ban đầu: `moc-10-review-scope.json`; Reviewer xác minh 19/19 SHA-256 trước và sau; HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`. Scope SHA-256 `580217d4863568a8f19ffac69141ca4f8960545ec5d1dde8153ec081f5d55307`.
- Reviewer kiểm tra trực tiếp source PDF hash `749aba2c7f6d8d583de68a9966aa80ba7eaa072ee7c24253e40f2f10b83963ed`, 6,622,946 bytes, PDF 1.7, 354 trang.
- PyMuPDF 2.1: p76→printed 66 có 853 ký tự/126 word boxes/0 raster/3 vector drawings; p119→printed 109 có 889/169/0/1. Reviewer render lại PNG 300 DPI; hashes khớp manifest và nội dung khớp text drafts. Hai trang nhìn trực quan là text/bullets/vector background.
- License: CC BY-NC 4.0 except where otherwise noted; Image Credits có third-party cover assets; các media attribution khác tồn tại ở trang khác. Attribution mẫu phù hợp phạm vi hai trang. Truy cập web trực tiếp PDF/image credits gặp 403; PDF local được kiểm tra.
- Không tuyên bố OCR/CER/WER/benchmark; rasterization sạch được gọi scan mô phỏng; text draft chưa human verified; AC-P01..P07 chưa tick; RV-08 chỉ giảm cho hai trang.
- **Finding LOW — Bài 07 chưa đồng bộ M10:** phần mở đầu dòng 7 còn ghi chưa tải, kết luận dòng 160 còn nói chỉ có protocol và nguồn ứng viên, trái với audit sample đã hoàn tất ở M10. Dev cần cập nhật hai đoạn để phân biệt Bài 07 lý thuyết với phụ lục audit 2 trang, đồng thời nhắc rõ chưa có converter tích hợp/gold/OCR/metrics. Liên quan AC-P01..P05, RV-08.

Không có finding High/Medium/Critical. Review không duyệt gold hay nghiệm thu benchmark.
