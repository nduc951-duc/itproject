# Bài 10 — Từ source span của Chunk tới evidence range của BM25

**Cập nhật:** 17/11/2026 — thiết kế hợp đồng; chưa triển khai, chưa chạy retrieval.

## Mục tiêu

Nối output chunker với BM25 mà vẫn chấm trên evidence gốc như baseline paragraph. Điểm mấu chốt: hai trường cùng tên “offset” có thể thuộc những hệ tọa độ khác nhau.

## Hợp đồng hiện tại

- `chunking.py` tạo `SourceSpan.block_char_start/end`: offset trong `DocumentBlock.text` sau chuẩn hóa.
- `retrieval.py` tạo `Passage.char_start/end`: offset ký tự trong TXT đã decode UTF-8 (BOM bị bỏ khi decode); `source_sha256` lại là hash byte thô.
- `DocumentBlock` chỉ giữ line start/end, chưa giữ offset ký tự tuyệt đối hay phép ánh xạ từ Block về nguồn.
- Parser có thể trim, ghép dòng, bỏ marker Markdown và chuẩn hóa newline. Do đó không thể cộng một hằng số vào Block offset hoặc suy chính xác từ line number.

Ví dụ: `block_char_start=15` không có nghĩa source offset là 15; dòng bắt đầu cũng không đủ vì độ dài dòng, CRLF/LF, trim và phép biến đổi parser khác nhau.

## Hợp đồng đề xuất

1. **Source bất biến:** ghi raw SHA-256, decoder, BOM policy, newline policy và coordinate scheme. Offset ký tự dùng Python Unicode code-point trong chuỗi decode; checksum byte thô là định danh nội dung, không phải đơn vị offset.
2. **Block có source map:** parser tạo ánh xạ biên ký tự Block → vị trí trong chuỗi nguồn ngay khi parse. Map phải phản ánh trim, nối dòng và phần cú pháp bị bỏ; không suy ngược sau đó.
3. **Chunk hit có nhiều source ranges:** chiếu từng `SourceSpan` qua map thành các `SourceRange` tuyệt đối; một chunk qua nhiều Block giữ nhiều range rời nhau. Mỗi range mang source checksum và coordinate scheme/version.
4. **Retrieval và metric:** BM25 xếp hạng chunk text, hit giữ `chunk_id` và source ranges. Evaluator hợp các range của top-k rồi đối chiếu gold ranges nguồn. Baseline paragraph vẫn là đối chứng riêng, không sửa run lịch sử.

Không gộp ranges bằng `[min(start), max(end))`: khoảng giả có thể phủ heading, nội dung giữa hai block, hoặc cú pháp đã bị loại khỏi chunk. Khi thiếu map, source/checksum không khớp hoặc tọa độ không tương thích, adapter phải từ chối rõ ràng, không fallback sang line number.

## Ví dụ

Chunk chứa phần cuối Block A và đầu Block B. Adapter trả `[a1,a2)` và `[b1,b2)` riêng. Top-1 chỉ phủ hai vùng này; không nhận phủ phần source nằm giữa. Chunk đổi theo strategy/overlap thì passages được index phải phản ánh text/ranges mới, nhưng gold source anchors không đổi.

## Lựa chọn và đánh đổi

| Phương án | Đánh giá |
|---|---|
| Ước lượng char offset từ line number | Loại bỏ: sai với độ dài dòng, CRLF, trim và parser transforms. |
| Gộp mọi Block của chunk thành một khoảng min/max | Không chọn: tương thích metric cũ nhưng tạo false coverage. |
| Parser lưu source map; hit trả nhiều source ranges | Chọn: truy nguyên đúng, đổi lại thêm metadata và cần version coordinate/metric. |
| Dùng Block ID làm đơn vị gold | Có thể là metric riêng; không thay thế trực tiếp gold TXT range hiện tại. |

## Cần chốt trước khi code

- Schema `SourceRange`, coordinate scheme/version và cách xử lý BOM/CRLF.
- Source map cho heading, list, table, code fence, paragraph nhiều dòng và trim.
- Metric coverage với nhiều range, separator/partial overlap và version mới theo AC-M03.
- Kiểm tra tích hợp cho substring/range mapping, gold bất biến, index đổi theo chunk config và checksum mismatch bị từ chối.

PDF/OCR sau này cần tọa độ page/bbox; không tái dùng char offset TXT. Đây là giới hạn thiết kế hiện tại.

## Tự kiểm tra

1. Vì sao Block offset 15 không thể dùng trực tiếp làm source offset 15?
2. Vì sao chunk qua hai Block giữ hai ranges thay vì lấy min/max?
3. Checksum byte thô có thể cùng tồn tại với offset ký tự decoded không? Có, nếu khai báo decoder và coordinate scheme.
4. Khi parser bỏ `# ` trước tiêu đề, range của title phải trỏ vào phần title thực trong source.
5. Checksum mismatch phải khiến adapter dừng, không đoán.

## Phạm vi

Chỉ thiết kế dữ liệu cho chunk retrieval. Chưa sửa code, chưa thêm/chạy tests, chưa chạy retrieval/benchmark, chưa tick AC-C01/AC-P02/AC-M03. Implementation phải được viết test-first và kiểm tra trước khi đổi trạng thái AC.
