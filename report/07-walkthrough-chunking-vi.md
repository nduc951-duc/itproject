# M15 — Walkthrough chunking trên đoạn tiếng Việt tổng hợp

**Ngày:** 17/11/2026
**Trạng thái:** PASS WITH OPEN ITEMS qua 2 vòng Reviewer. Ví dụ minh họa, không phải benchmark.
**Phạm vi:** áp dụng thủ công ba cách chia trên cùng đoạn tự soạn; đếm whitespace units và ký tự để giải thích source ranges. Không sửa code, UI, corpus/manifest; không chạy retrieval/tests.

## Kết quả

Dùng 5 blocks: heading 2 units, các paragraph lần lượt 19, 11, 17, 8 units; tổng 57. Chọn `max_units=25`, overlap 5 cho `paragraph_aware_window_v2`. Chunk hiện có tạo 4 spans `[0,21)`, `[16,32)`, `[27,49)`, `[44,57)`. Tổng payload 72 units, 15 units bị lặp do overlap, tương ứng +26.3% so với source units.

Sentence packing ở giới hạn 25/no overlap tạo 3 body chunks (19, 11, 25 units); structure-first giữ 4 child chunks theo paragraph (19, 11, 17, 8). Đáp án giả định cần ba source ranges: B02 `[0,88)`, B03 `[0,42)`, B04 `[25,76)`; A giữ cả đối tượng/điều kiện của câu và C giữ từ “trước”. Mỗi phương pháp vẫn đòi nhiều chunk để ghép đủ; output boundaries khác nhau nhưng gold không đổi.

Các con số chỉ là walkthrough định lượng trên ví dụ được viết để minh họa. Không có ranking/retrieval nào chạy; không dùng chúng để kết luận chọn chunker nào tốt.

## Artifact và trạng thái

- [Bài 09 — walkthrough](docs/hoc-cung-du-an/09-walkthrough-chunking.md) ghi text mẫu, token/block counts, chunk outputs và source ranges theo block.
- M14 literature review vẫn là nguồn lý thuyết; M15 kiểm tra cách tự áp dụng rule của chunker hiện có.
- AC-C01..C06 và AC-L01..L03 chưa tick; RV-03 (adapter runner), RV-05 (metric/range) và nhãn draft tiếp tục chặn benchmark. RV-07 chỉ được hỗ trợ bằng walkthrough giảng giải, chưa giảm đến kết luận thực nghiệm.
- UI/corpus giữ nguyên. Không chạy tests, OCR, indexing, retrieval hay benchmark.

## Bước tiếp theo

Reviewer round 2 xác nhận evidence A/C đã mở rộng; không có finding mới. Bước tiếp theo là xử lý adapter source-range để nối chunker với BM25 runner; trước benchmark vẫn phải xử lý nhãn, tokenizer, metrics và gates trong `docs/TIEU_CHI_NGHIEM_THU.md`.