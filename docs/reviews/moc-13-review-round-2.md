# M13 Reviewer — round 2

**Verdict: PASS WITH OPEN ITEMS.** Finding LOW round 1 đã được xử lý đúng; không có finding mới trong phạm vi xác nhận.

- `report/05-doi-chieu-phuong-phap-bai-rag.md` phân biệt định nghĩa Recall@5 giữa Table 4 và §3.3.5, nêu nguy cơ gold phụ thuộc tài liệu đã truy xuất và giữ rõ phần chưa xác định. Không khẳng định leakage hay số 0,88 sai. Liên quan AC-L01/RV-07/RV-09.
- `TIEN_DO.md`, `docs/RUI_RO.md`, `reference/reading-matrix.csv` thống nhất với giới hạn đã bổ sung. Claim author-reported và giới hạn abstract-only của CTU được giữ nguyên.
- Đầu/cuối review: 7/7 input hashes, handoff hash và HEAD `41befe172e618d9aa1be68d8d530905a05e07c96` khớp. Canonical digest `b7ec3ea2d2cd863afc8d54685df74e00a76dea6ab0c1f3fd987baf675a0a637b`.
- 9/9 artifact corpus v2/manifest giữ nguyên so với M12; CSV vẫn 24 data rows, đủ 6 cột.
- Reviewer không sửa file; không chạy tests, benchmark, OCR, ingestion hoặc retrieval.

**Open items:** AC-L01 chỉ giảm một phần; AC-D10/D11 chưa tick. RV-07/RV-08/RV-09/RV-10, human review và xác minh phương pháp toàn văn CTU tiếp tục mở.