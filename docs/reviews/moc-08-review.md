# Review mốc 08 — lượt 1

- Ngày: 2026-11-15.
- Reviewer: `gpt-6.1-sol`, reasoning `medium`.
- Snapshot: `moc-08-review-scope.json`, SHA-256 `5d58eac9c752bf7a04073f926f331e0d078ca8dcb584711b5044942e3fb59928`; 19/19 file hash khớp tại review.
- Kết luận: **PASS WITH OPEN ITEMS**; không có finding BLOCKER/HIGH.
- Review tĩnh bài học, matrix, tiến độ, AC/rủi ro, code liên quan và PDF chính thức RAG/DPR; không sửa file, không chạy benchmark/test.

## Findings và xử lý

1. **MEDIUM — AC-L02/RV-07: bài còn thiếu phân tích độ phức tạp.** Đã thêm bảng nêu biến `M,d,K,B,N`, chi phí encode, lưu vector, exact scan/top-K, ma trận DPR in-batch, giới hạn không nêu Big-O chung cho HNSW và chi phí top-K decoding theo paper. Mỗi phép tính nêu phần bỏ qua/giả định; không tuyên bố đây là benchmark.
2. **LOW — RV-07: sổ rủi ro còn ghi RAG/DPR chỉ mới xem abstract.** Đã cập nhật RV-07 thành “đã giảm, còn mở”: chọn lọc đã đọc phần RAG/DPR, nhưng còn thiếu chiều sâu các thành phần khác và chưa có thực nghiệm Việt ngữ.

## Đã xác minh

- RAG-Sequence/Token đặt tổng và tích đúng; DPR dual encoder/loss/in-batch negatives khớp Eq. (1)/(2) và phần tương ứng.
- Ví dụ xác suất tính đúng; DPR top-K retrieval và RAG QA EM không bị nhập làm một.
- Không thấy overclaim về code hoặc AC; AC-L01/L02 chưa tick đạt.

## Còn giới hạn

Chưa tái hiện paper; chưa đánh giá toàn bộ phụ lục; chưa chứng minh hiệu quả với corpus tiếng Việt. Reviewer yêu cầu kiểm tra lại complexity estimates và RV-07 sau khi sửa ở lượt 2.