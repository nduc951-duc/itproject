# M18 — Chunk BM25 với source map và metric nhiều source range

**Ngày:** 17/11/2026
**Phạm vi:** nối chunking hiện có vào BM25 evaluation trên TXT; ánh xạ hit về tọa độ source; giữ nguyên đường chạy paragraph mặc định.
**Trạng thái:** tích hợp tại `study/foundation` commit `6fda7a0`; hai vòng review PASS WITH OPEN ITEMS; full suite integrated 118 passed + 18 subtests. Chưa nghiệm thu nghiên cứu.

## Câu hỏi kỹ thuật

Nếu parser chuẩn hóa nội dung và chunker ghép nhiều Block, làm sao biết hit bao phủ chính xác ký tự nào trong tài liệu gốc? Nếu gộp các vùng rời thành một khoảng min–max, evaluator có thể tính nhầm phần syntax hoặc nội dung bị bỏ là bằng chứng. Mốc này giữ nhiều source range rời cho từng chunk và chỉ union range thực sự được truy xuất.

## Đã cài

1. **Coordinate contract:** SHA-256 tính trên byte nguồn; offsets là Python Unicode code points sau UTF-8-SIG decode (BOM bỏ khỏi text view), half-open. Document giữ chiều dài decoded source.
2. **Parser source map:** mỗi Block lưu map piecewise về source. Text thường ánh xạ 1:1; Block LF chuẩn hóa ánh xạ về LF/CRLF nguồn; heading syntax và whitespace bị trim không được map. Parser từ chối lone CR, VT, FF, U+001C–U+001E, NEL, U+2028 và U+2029.
3. **Chunk passage adapter:** tạo passage BM25 xác định từ chunk + document; kiểm tra checksum syntax + identity `doc_<checksum-prefix>`, scheme, spans, map và text tái tạo. Chunk qua Block giữ nhiều range; separator `\n\n` sinh thêm không có range.
4. **Metric v2:** union range trùng/chồng/kề nhau cùng source; không lấp gap. Hỗ trợ AND trong một evidence set và OR giữa alternatives. Metric v1 giữ giới hạn một range cho mỗi hit.
5. **Runner/CLI:** `evaluate-bm25 --segmentation chunks --max-units N --overlap-units M`. Default vẫn `paragraphs`. Manifest chunk khai báo `bm25_chunks_v1`, `source_range_coverage_v2`, map/coordinate scheme, chiến lược và unit limits. “Unit” ở đây là whitespace-delimited, không phải model token.
6. **Fail-closed follow-up:** metric từ chối range có checksum khác passage và passage chunk rỗng; coalesce xác thực kiểu/field trước sort. Các finding vòng 1 đã có regression tests.
7. **Type contract:** BM25Index dùng `TextPassage` Protocol với `passage_id` và `text`; cả paragraph Passage lẫn ChunkPassage đều thỏa hình dạng runtime.

## Kiểm chứng

- Baseline trước implementation: **83 passed, 9 subtests passed**.
- Sau Tasks 1–4: lần lượt 88, 100, 100, 106 tests passed; 18 subtests sau parser.
- Thêm 4 CLI integration/parser tests, 5 runner tests, 1 type introspection regression test và replay check.
- Suite sau review vòng 1 fixes: **118 passed, 18 subtests passed** trên Python 3.14.5 / pytest 9.2.0.
- Synthetic runner chứng minh đổi `max_units` làm đổi số passage index, giữ nguyên evidence anchors; replay giữ cùng hits và metrics.
- `git diff --check` không báo whitespace errors; Git có cảnh báo chuẩn hóa line ending CRLF→LF trên một số file.

## Giới hạn và tiêu chí

- Chỉ kiểm tra software contract bằng fixture tổng hợp. Không chạy corpus dự án, không chấm nhãn draft, không mở test split, không tạo kết luận retrieval/chunking, không benchmark latency.
- TXT là input duy nhất cho chunk evaluation hiện tại. Parser Markdown có source-map unit tests nhưng chưa có nhãn/run Markdown được review.
- PDF/DOCX/OCR, ảnh/bảng có cấu trúc, tokenizer model, semantic chunking và vector retrieval nằm ngoài mốc.
- AC-C01 và AC-M03 đạt; AC-P02 đạt trong phạm vi source mapping TXT/Markdown. PDF/OCR page/bbox chưa được hỗ trợ. AC-C02..C06 cùng các tiêu chí nghiên cứu khác vẫn mở.
- Review vòng 1 phát hiện 2 Important + 2 Minor đã sửa; confirmation PASS WITH OPEN ITEMS, 29/29 hash khớp; xem [round 1](../docs/reviews/moc-18-review-round-1.md) và [confirmation](../docs/reviews/moc-18-confirmation-review.md). RV-03 đóng cho software integration; RV-05 đóng cho separator/range metric implementation. RV-01 (nhãn/corpus), RV-02 (clean setup/recovery), RV-07 (độ sâu lý thuyết), RV-08 (quyền/scan/OCR), RV-09 (độ phủ corpus/nguồn), RV-10 (human review bản dịch/tóm lược) vẫn mở.

## Artifact

- Kế hoạch: [2026-11-17-chunk-bm25-source-map.md](../docs/superpowers/plans/2026-11-17-chunk-bm25-source-map.md)
- Bài học schema: [11-source-map-schema.md](../docs/hoc-cung-du-an/11-source-map-schema.md)
- Tiến độ: [TIEN_DO.md](../TIEN_DO.md)
- Risk ledger: [RUI_RO.md](../docs/RUI_RO.md)

**Bước tiếp:** học embedding tiếng Việt; trước benchmark xử lý nhãn/corpus review, clean setup/recovery và các protocol gates còn mở.
