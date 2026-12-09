# Handoff review — M14: phương pháp chunking và thiết kế so sánh

- Review các thuật toán/trade-off và bảng quyết định trong `docs/hoc-cung-du-an/08-chunking.md`.
- Kiểm tra tính chính xác của các số được lấy từ bốn nguồn: NAACL Findings 2025 (evidence F1@5), Bhat et al. arXiv:2505.21700 (Recall@1 theo kích thước), Stabler et al. DLR/COINS 2025 (token IoU), Günther et al. Late Chunking (ví dụ cosine). Phân biệt rõ author-reported literature với kết quả repo; xem nguồn gốc và phạm vi metric/dataset.
- Kiểm tra công thức ước lượng overlap, complexity claims, phân biệt late chunking với boundary algorithms, fairness protocol (same source/labels/retriever/tokenizer/context budget), AC-C01..C06/AC-L01..L03 và risk statements.
- Xác nhận report và bài học nhất quán với TIEN_DO, RUI_RO, reading matrix; CSV 6 cột; không thay đổi UI/corpus/manifest.
- M14 chỉ là literature review/protocol. Chưa chạy code, tests, benchmark, OCR hoặc retrieval; nhãn hiện tại còn draft và AC-C01/C02/C04/C05/C06 chưa đạt.
- Reviewer chỉ đọc; kiểm tra HEAD và input hashes trước/sau, nêu severity/path/evidence/AC/RV; không sửa file hay chạy tests.