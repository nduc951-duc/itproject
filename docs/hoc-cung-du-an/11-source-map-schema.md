# Bài 11 — Chốt schema source map và phép phủ evidence

**Cập nhật:** 17/11/2026 — quyết định thiết kế M17; chưa sửa code/chạy tests.

## 1. Mục đích

M16 phát hiện offset của chunk không cùng hệ tọa độ với gold TXT anchors. Reviewer yêu cầu xử lý cụ thể separator `\n\n`, CRLF→LF, ranh giới quanh cú pháp bị bỏ và ranges overlap. Bài này khóa các quy tắc đầu tiên cho TXT/Markdown; PDF/OCR vẫn cần schema riêng cho page/bbox.

## 2. Coordinate scheme duy nhất cho pilot text

`decoded_text_codepoint_v1` nghĩa:

- Byte file được hash nguyên trạng bằng SHA-256.
- Byte được decode bằng UTF-8-SIG, giống validator/source passages hiện tại: BOM đầu file không nằm trong decoded text.
- `char_start/end` là Python Unicode code-point index trong decoded string, end-exclusive. CRLF giữ hai vị trí trong source string; LF giữ một.
- Không dùng byte offset, UTF-16 index, grapheme cluster, line number hay offset trong Block cho trường này.

Với parser/source-map phiên bản đầu, chỉ hỗ trợ source line endings LF và CRLF. Từ chối lone CR và các separator mà `str.splitlines()` xem là ranh giới dòng nhưng không thuộc LF/CRLF (U+000B, U+000C, U+001C–U+001E, U+0085, U+2028, U+2029) trước khi parse. Báo lỗi định dạng rõ ràng; không âm thầm normalize. Chính sách này cần thiết vì parser hiện dùng `splitlines(keepends=True)` nhưng chỉ strip CR/LF.

Hash định danh phiên bản byte; offset định vị ký tự trong decoded text. Cả hai bắt buộc đi cùng nhau.

## 3. Source map theo segment

Mỗi `DocumentBlock` có các segment có thứ tự:

```json
{
  "block_char_start": 0,
  "block_char_end": 3,
  "source_char_start": 0,
  "source_char_end": 3,
  "kind": "text"
}
```

Các segment dùng khoảng half-open. `kind=text` yêu cầu độ dài block bằng độ dài source và ánh xạ tuyến tính 1:1. `kind=line_break` ánh xạ đúng một `\n` trong Block sang một LF hoặc cặp CRLF trong source. Segment phải tăng đơn điệu, không chồng lấn ở block side và nằm trong bounds `block_text_length`/`source_char_length`. Gaps được phép ở source side khi parser bỏ cú pháp hoặc trim; gaps block-side không được phép trong phần text có map. Validation bắt buộc nhận độ dài Block và decoded source, kiểm tra mọi endpoint; không chỉ kiểm tra span được project.

Quy tắc parser:

- Heading: chỉ map phần title; `# ` và cú pháp đóng heading không được map.
- Paragraph nhiều dòng: newline chuẩn hóa trong Block map về đúng LF/CRLF gốc.
- Table và code body: map các ký tự nội dung; fence/marker bị bỏ không map; newline của source được map bằng segment `line_break`.
- List: map các ký tự được giữ nguyên trong block.
- Trim: ký tự bị bỏ không có segment.
- Chunk join: `chunking.py` ghép block text bằng `\n\n`; separator này là ký tự tổng hợp của Chunk, **không** có source range. Các `SourceSpan` per Block mới là nguồn map.

Khi project một span `[a,b)` của Block, lấy giao với từng segment. `text` project tuyến tính; `line_break` chỉ project nguyên ký tự newline vì span theo chỉ số nguyên. Từ chối span không được phủ đủ ở block side. Loại range rỗng, sort theo source offset, gộp overlap/adjacent trong cùng checksum và coordinate scheme.

## 4. Ví dụ có thể tự tính

Source đã decode: `one\r\ntwo`; Block chuẩn hóa: `one\ntwo`.

| Block range | Source range | Giải thích |
|---|---|---|
| `[0,3)` | `[0,3)` | `one`, 1:1 |
| `[3,4)` | `[3,5)` | một LF của Block ứng với CRLF của nguồn |
| `[4,7)` | `[5,8)` | `two`, 1:1 |
| `[1,6)` | `[1,7)` sau khi gộp đoạn kề | `ne`, CRLF, `tw`; đúng chuỗi source `[1,7)` |

Trong file `A\r\n# Title\r\nBody`, Block heading `Title` map `[0,5)` → `[5,10)`, body `Body` map `[0,4)` → `[12,16)`. Marker và line separators ngoài text không tự biến thành evidence.

## 5. Hit và metric

`ChunkPassage` giữ `passage_id`, `chunk_id`, `source_name`, `text`, danh sách `source_ranges` và metadata chunk. `BM25Index` chỉ cần ID/text để xếp hạng. Paragraph `Passage` cũ vẫn giữ một khoảng contiguous; không đổi schema run lịch sử.

Metric `source_range_coverage_v2`:

Schema-v2 gold chưa lưu scheme tường minh. Chỉ sau khi validator xác minh raw checksum và `quote == decoded_source[char_start:char_end]` với UTF-8-SIG, runner mới gắn scheme ngầm định `decoded_text_codepoint_v1`; không áp dụng suy đoán này cho schema khác.

1. Lấy hit top-k theo hạng, flatten source ranges; xác minh checksum và coordinate scheme với gold.
2. Hợp các khoảng overlap hoặc kề nhau cùng source; chunk overlap và trùng text không cộng điểm lần nữa.
3. Một gold anchor `[s,e)` được phủ khi hợp khoảng liên tục phủ đủ toàn bộ `[s,e)`. Phần source gap không có trong hit vẫn là chưa phủ; không tự bỏ qua newline/separator.
4. Giữ nguyên AND trong mỗi evidence set và OR giữa các alternative sets; cùng macro aggregation hiện hành.
5. Source-document recall/RR vẫn chỉ là proxy; không đổi tên thành passage MRR hoặc answer accuracy.

Gold anchors chỉ đổi khi người duyệt sửa nhãn, không tự sinh lại từ chunk. Nếu một bằng chứng cần nhiều đoạn rời, biểu diễn chúng thành nhiều anchors AND trong một evidence set; không gộp thành envelope. M16 synthetic example vẫn không phải qrel.

## 6. Lỗi phải dừng sớm

Adapter/validator từ chối checksum sai, coordinate scheme không hỗ trợ, span out-of-bounds, segment source endpoint vượt `source_char_length`, Block endpoint vượt `len(block.text)`, source map thiếu/không đơn điệu, map không phủ toàn span, hoặc segment có độ dài sai với `kind`. `Document` lưu `source_char_length = len(decoded_source)` để adapter kiểm tra extent. Không fallback sang line numbers; không đổi raw source hay labels để “làm metric pass”.

## 7. Phạm vi implementation đầu tiên

- Evaluation mode giữ baseline paragraph hiện tại làm default và bổ sung mode chunk.
- Runner chunk đầu tiên giới hạn corpus `.txt` để neo vào schema-v2 labels hiện có; parser source-map unit cases bao gồm Markdown heading/table/code/trim.
- Mỗi run mới ghi strategy/parameters, coordinate scheme, source-map version, metric version, passage count và source checksums. Run cũ không sửa.
- Chưa benchmark chính thức: chỉ integration preview trên draft dev sau khi test/code gates đạt và trước khi tuyên bố AC.

## Tự kiểm tra

1. Vì sao CRLF source `[3,5)` được biểu diễn bởi một ký tự LF trong Block?
2. Separator `\n\n` nào có map: newline trong nội dung block hay newline do ghép các block của Chunk?
3. Hai hit overlap cùng phủ `[10,20)` có tính hai lần không? Không; union range là idempotent.
4. Một gold anchor `[10,30)` chỉ được phủ `[10,19)` và `[21,30)` có đạt không? Không, vì gap `[19,21)` vẫn thiếu.
5. Nếu parser bỏ `# `, anchor bắt đầu ở title source index, không phải Block index zero hay ký tự marker.

## Trạng thái

Reviewer vòng 2 xác nhận thiết kế (`PASS WITH OPEN ITEMS`), không còn finding trong phạm vi. Implementation chưa bắt đầu; xem các rủi ro bên dưới. Chưa sửa code, không thêm/chạy tests, chưa tạo run/retrieval/benchmark, AC-C01/AC-P02/AC-M03 vẫn chưa đạt. Xem kế hoạch triển khai kế bên.
