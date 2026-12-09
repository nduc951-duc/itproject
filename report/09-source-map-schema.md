# Mốc 17 — Chốt schema source map và kế hoạch nối chunk với BM25

**Trạng thái: PASS WITH OPEN ITEMS qua confirmation review; design accepted, chưa triển khai.**

## Quyết định thiết kế

- Dùng `decoded_text_codepoint_v1`: raw SHA-256 nhận diện bytes; offset ký tự tính trên UTF-8-SIG decoded text, BOM bị bỏ, newline gốc giữ nguyên, ranges half-open.
- Parser lưu piecewise source map từ Block text chuẩn hóa về source. Text map 1:1; một LF chuẩn hóa map về LF hoặc CRLF nguồn. Marker bị bỏ/whitespace bị trim không map.
- Chunk hit giữ nhiều `SourceRange`; separator `\n\n` do chunker ghép là synthetic, không mang range nguồn. Ranges duplicate/overlap được union idempotently; gap không được lấp.
- Metric mới dùng strict source coverage v2, giữ logic AND/OR của nhãn. Paragraph baseline và artifacts cũ giữ nguyên.
- Lượt đầu tích hợp evaluation chỉ dùng TXT; unit mapping vẫn bao gồm Markdown structures. PDF/OCR cần page/bbox riêng.

Chi tiết học: [Bài 11](../docs/hoc-cung-du-an/11-source-map-schema.md). Kế hoạch code/test-first: [Chunk BM25 Source Map](../docs/superpowers/plans/2026-11-17-chunk-bm25-source-map.md).

## Cổng và giới hạn

Chưa sửa code, không thêm/chạy tests, chưa tạo run/retrieval/benchmark. AC-C01, AC-P02, AC-M03 chưa đạt. Kế hoạch yêu cầu reviewer xác nhận schema trước khi code. Metric v2 strict range có thể từ chối coverage nếu gold anchor gồm source gap mà chunk không trả; không tự nới anchor. Reviewer vòng 1 còn yêu cầu policy newline ngoài LF/CRLF, source extent validation và gắn scheme cho schema-v2 anchors; Dev đã cập nhật trong Bài 11/plan; Reviewer vòng 2 xác nhận 17/17 hash, không còn finding trong phạm vi. Implementation/evidence chưa có.

## Kết quả Reviewer

`PASS WITH OPEN ITEMS`; Reviewer vòng 2 chấp nhận thiết kế, 17/17 hash khớp và không còn finding trong phạm vi. Xem [review vòng 1](../docs/reviews/moc-17-review-round-1.md) và [confirmation](../docs/reviews/moc-17-confirmation-review.md).
## Rủi ro

RV-03/RV-05 còn mở cho tới implementation, test evidence, versioned metric và review. RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 giữ nguyên như [sổ rủi ro](../docs/RUI_RO.md).
