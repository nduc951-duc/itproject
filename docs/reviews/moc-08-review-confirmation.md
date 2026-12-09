# Review xác nhận mốc 08 — lượt 2

- Ngày: 2026-11-15.
- Reviewer: `gpt-6.1-sol`, reasoning `medium`.
- Kết luận: **PASS WITH OPEN ITEMS**; không có finding mới. Hai finding ở lượt 1 được xác nhận đã xử lý.
- Snapshot: `moc-08-followup-scope.json`; SHA-256 `0be20cbf6656619cf7c904842411df76601b2c0c4498a53f7e8a662094625573`.
- Git HEAD: `41befe172e618d9aa1be68d8d530905a05e07c96`; 21/21 file SHA-256 và Git status khớp đầu/cuối review.

## Xác nhận finding

- **AC-L02 / RV-07 — complexity:** đã bổ sung chi phí encoder ký hiệu `C_P/C_Q`, storage dense `O(Md)`/float32 `4Md`, exact scan `O(Md)`, bounded top-K heap `O(M log K)`, full sort `O(M log M)`, DPR batch matrix `O(B²d)` với logits `O(B²)`. Các giả định và phần bị loại khỏi phép đếm được nêu rõ; không gán Big-O chung cho HNSW hoặc wall-clock decoding. Reviewer xác nhận các ước lượng đúng theo giả định.
- **RV-07 — tình trạng nguồn:** đã cập nhật thành “đã giảm, còn mở”: hai paper đã được đọc sâu chọn lọc, nhưng lý thuyết các thành phần khác và dữ liệu/thực nghiệm Việt ngữ còn thiếu.
- Công thức Sequence/Token, loss/in-batch, metric tách biệt và mô tả code hiện có không có finding mới.

## Giới hạn

Không chạy benchmark/test, không tái hiện paper, không duyệt nhãn, không tick AC-L01/L02 thay người. RV-01/RV-02/RV-03/RV-05/RV-07 còn mở; mốc này không nghiệm thu chất lượng RAG hoặc khả năng khái quát sang corpus tiếng Việt.