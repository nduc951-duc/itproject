# Mốc 16 — Thiết kế ánh xạ source range cho chunk retrieval

**Trạng thái: thiết kế; chưa triển khai.**

## Kết quả

Đối chiếu `SourceSpan` của chunker (offset trong Block chuẩn hóa) với `Passage` BM25 (offset trong chuỗi TXT decode; checksum trên bytes). Parser trim/ghép dòng/bỏ cú pháp nên không có phép cộng offset đơn giản để nối hai hệ tọa độ.

Thiết kế chọn source map được tạo lúc parse và nhiều source ranges trên mỗi chunk hit. BM25 xếp hạng chunk text; evaluator so các ranges top-k với gold source anchors. Không gộp ranges rời bằng min/max vì tạo false coverage. Giữ baseline paragraph và run lịch sử riêng.

Chi tiết: [Bài 10](../docs/hoc-cung-du-an/10-source-range-cho-chunk-retrieval.md).

## Bằng chứng và giới hạn

- Đã đọc models, ingest, chunking, retrieval, retrieval runner, tiêu chí nghiệm thu và sổ rủi ro.
- Đây là suy luận từ code hiện tại, không phải kết quả thực nghiệm.
- Chưa sửa code; không thêm/chạy tests; không tạo run/retrieval/benchmark.
- Chưa tick AC-C01, AC-P02, AC-M03. PDF/OCR cần tọa độ page/bbox và nằm ngoài thiết kế này.

## Việc cần làm tiếp

Chốt schema/coordinate version, parser source map cho BOM/CRLF/heading/list/table/code/multi-line, và metric nhiều ranges. Sau đó implement test-first; chứng minh mapping đúng, gold không đổi, index theo chunk config, và checksum mismatch bị từ chối.

## Rủi ro còn mở

RV-03 vẫn mở: chunker chưa nối BM25. RV-05 vẫn mở: range/separator/metric chưa khóa. RV-01/RV-08/RV-09/RV-10 chặn kết luận benchmark/corpus; RV-02 còn clean setup/recovery. Xem [sổ rủi ro](../docs/RUI_RO.md).
## Kết quả Reviewer

`PASS WITH OPEN ITEMS`; không có finding lỗi mới, 11/11 hash khớp trước/sau. Reviewer yêu cầu schema kế tiếp ghi rõ separator `\n\n` do chunker sinh, CRLF→LF, half-open boundaries quanh syntax bị bỏ, và ranges lặp/chồng lấn. Chi tiết: [review M16](../docs/reviews/moc-16-review.md).
