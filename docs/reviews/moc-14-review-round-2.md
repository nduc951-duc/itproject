# M14 Reviewer — round 2

**Verdict: PASS WITH OPEN ITEMS.** Hai finding LOW của round 1 đã được xử lý đúng; không có finding mới trong phạm vi xác nhận.

- `docs/hoc-cung-du-an/08-chunking.md` và `report/06-so-sanh-chunking-va-thiet-ke-danh-gia.md` ghi đủ các tổ hợp DLR: text-embedding-3-small + SentenceSplitter 512/200 → 0.099; mxbai-embed-large + TokenTextSplitter 1024/0 → 0.093; all-minilm + SentenceSplitter 512/200 → 0.092. Ghi rõ không quy chênh lệch 0.006 riêng cho splitter vì embedder cũng đổi. Liên quan AC-L01/L03, AC-C05, RV-07.
- `TIEN_DO.md` tách đúng delimiter `---`, dòng trống và heading M13; link artifact/review tồn tại, trạng thái khớp sổ rủi ro.
- Đầu/cuối review: 10/10 input hashes, handoff hash và HEAD `41befe172e618d9aa1be68d8d530905a05e07c96` khớp. Canonical digest `ab5d47fae09c14e8c8aa85791ed39c5e641bbc5b14983a787f373b9cd478c5db`. 15/15 artifact corpus/manifest giữ nguyên so với M12.
- Reviewer không sửa file; không chạy tests, benchmark, OCR, ingestion hoặc retrieval.

**Open items:** AC-C01/C02/C04/C05/C06 và AC-L01/L02/L03 chưa tick; AC-C03 mới ở mức literature. RV-01/RV-03/RV-05/RV-07 và human gold review còn mở; M14 không đóng RV-08/RV-09/RV-10.