# Handoff review — M13 round 2 (xác nhận sửa finding LOW)

- Finding round 1: `docs/reviews/moc-13-review-round-1.md` ghi nguy cơ gold Recall@5 được tạo từ tài liệu đã truy xuất và khác biệt định nghĩa giữa Table 4 và §3.3.5.
- Dev đã sửa `report/05-doi-chieu-phuong-phap-bai-rag.md`: nêu cả hai cách định nghĩa, mô tả đúng câu chữ về retrieved legal document, diễn đạt retriever-dependence là nguy cơ chưa xác định, không khẳng định leakage và không gọi 0,88 sai.
- Đồng bộ TIEN_DO, RV-07/RV-09 và reading matrix. AC-L01 chỉ partial; AC-D10/D11 còn unchecked. Corpus v2/manifest/summaries không đổi; UI không đổi.
- Xin xác nhận finding đã được xử lý chính xác, phạm vi hóa thận trọng, artifacts nhất quán và HEAD/hashes khớp trước/sau. Reviewer chỉ đọc, không sửa file; không tests, benchmark, OCR, ingestion hoặc retrieval.