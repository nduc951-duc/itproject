# Bài 09 — Walkthrough ba cách chia cùng một đoạn tiếng Việt

**Cập nhật:** 17/11/2026 — PASS WITH OPEN ITEMS qua 2 vòng Reviewer. Ví dụ tự soạn; không phải benchmark và không lấy từ corpus dữ liệu.

## Mục tiêu

Nhìn trực tiếp thấy cách ranh giới chunk ảnh hưởng đến ngữ cảnh, độ lặp và khả năng truy về nguồn. Các số đếm dưới đây là **whitespace units** để giải thích thuật toán, không phải tokenizer tokens.

## Đoạn mẫu

```text
# Học bổng
Sinh viên năm nhất được xét học bổng khuyến khích khi có điểm trung bình từ 8,0 trở lên.
Hồ sơ gồm đơn đăng ký và bảng điểm học kỳ.
Sinh viên phải nộp hồ sơ trước ngày 15 tháng 9 tại Phòng Công tác sinh viên.
Trường không xét hồ sơ nộp sau hạn.
```

Parser giả định tạo block `B01` (heading), rồi `B02`–`B05` (mỗi paragraph một block). Bản mẫu không có lỗi parser.

| Block | Nội dung | Số whitespace units | Ký tự |
|---|---|---:|---:|
| B01 | Học bổng | 2 | 8 |
| B02 | Sinh viên năm nhất... trở lên. | 19 | 88 |
| B03 | Hồ sơ gồm... học kỳ. | 11 | 42 |
| B04 | Sinh viên phải... sinh viên. | 17 | 76 |
| B05 | Trường không xét... sau hạn. | 8 | 35 |
| **Tổng** | | **57** | |

Câu hỏi giả định: **“Điều kiện để sinh viên năm nhất được xét học bổng khuyến khích là gì, hồ sơ gồm giấy tờ nào, và phải nộp trước ngày nào tại đâu?”** Để làm ví dụ phủ bằng chứng, đáp án cần đồng thời ba source ranges:

- A: B02 `[0, 88)` — toàn câu, giữ cả đối tượng “sinh viên năm nhất”, loại học bổng và ngưỡng điểm.
- B: B03 `[0, 42)` — toàn câu về thành phần hồ sơ.
- C: B04 `[25, 76)` — `trước ngày 15 tháng 9 tại Phòng Công tác sinh viên.`

Range tính theo ký tự Unicode trong block chuẩn hóa, đầu có lấy/cuối không lấy. Đây là gold minh họa do người viết tự đặt, chưa có người duyệt và không được dùng chấm hệ thống.

## A. Paragraph-aware window hiện có

Dùng đúng quy tắc trong `rag_study/chunking.py`: flatten các token khớp `\S+`; `max_units=25`, `overlap_units=5`; trong cửa sổ tối đa, ưu tiên ranh giới Block ở sau phần overlap; `source_spans` giữ start/end theo block. Đây là 25 whitespace units, không phải 25 model tokens.

| Chunk | Khoảng token toàn tài liệu | Text được tạo | Source spans |
|---|---|---|---|
| C1 | `[0,21)` — 21 units | B01 toàn bộ + B02 toàn bộ | B01 `[0,8)`; B02 `[0,88)` |
| C2 | `[16,32)` — 16 units | `bình từ 8,0 trở lên.` + toàn B03 | B02 `[68,88)`; B03 `[0,42)` |
| C3 | `[27,49)` — 22 units | `và bảng điểm học kỳ.` + toàn B04 | B03 `[22,42)`; B04 `[0,76)` |
| C4 | `[44,57)` — 13 units | `Phòng Công tác sinh viên.` + toàn B05 | B04 `[51,76)`; B05 `[0,35)` |

### Walkthrough ranh giới

Tổng có 57 units. Ranh giới Block nằm sau các vị trí toàn tài liệu 2, 21, 32, 49 và 57. Cửa sổ đầu dự kiến kết thúc ở 25, nhưng boundary mới nhất trước 25 là 21, nên C1 chỉ có 21 units. Cửa sổ kế tiếp bắt đầu `21−5=16`, kết thúc tối đa ở 41; boundary hợp lệ là 32, tạo C2. Lặp quy tắc cho ra C3 `[27,49)` và phần cuối C4 `[44,57)`.

Chunker không làm mất source text ở ví dụ này, nhưng overlap lặp lại 5 units tại ba biên: 15 units được index thêm, tổng payload là 72 units so với 57 units gốc (1.263×, khoảng +26.3%). Chênh với xấp xỉ +25% theo công thức vì biên được kéo về ranh giới Block.

C1 chứa trọn range A; C2 chứa trọn B; C3 chứa trọn C. Tuy vậy C2 riêng lẻ **không** chứa cả A: phần điều kiện đầu `điểm trung bình` đang nằm trong C1. Một phép chấm phải hợp source ranges, không suy từ một vài từ overlap rằng evidence đầy đủ.

## B. Sentence-packed window

Giữ nguyên câu, đóng gói tuần tự đến tối đa 25 whitespace units. Heading `Học bổng` lưu trong `heading_path` metadata, không tính vào body dưới đây. Nếu khi truy hồi hệ thống prefix heading vào text thì phải cộng tokens đó vào context budget.

| Chunk | Câu/block | Units | Source span |
|---|---|---:|---|
| S1 | B02 | 19 | B02 `[0,88)` |
| S2 | B03 | 11 | B03 `[0,42)` |
| S3 | B04 + B05 | 25 | B04 `[0,76)`; B05 `[0,35)` |

B02+B03 = 30 units, vượt 25 nên không ghép. B04+B05 = 25, vừa đủ. Ba evidence ranges A/B/C mỗi range nằm trọn trong một chunk; B05 vẫn đi kèm S3 dù không cần trả lời câu hỏi này.

## C. Structure-first child chunks

Section cha là `Học bổng`; mỗi paragraph là một child. Giới hạn child 25 units nên không cần cắt block nào. Heading path gắn vào từng child; parent không được nhét nguyên văn vào context mặc định.

| Child | Block | Units | Vai trò với câu hỏi |
|---|---|---:|---|
| H1.1 | B02 | 19 | chứa A |
| H1.2 | B03 | 11 | chứa B |
| H1.3 | B04 | 17 | chứa C |
| H1.4 | B05 | 8 | ngoại lệ sau hạn, có thể liên quan tùy câu hỏi |

Lợi ích là điều kiện/giấy tờ/hạn ở riêng từng child và có thể truy ngược heading cha. Chi phí là muốn trả lời câu hỏi tổng hợp phải lấy nhiều child. Nếu mở parent để thêm ngữ cảnh, phải tính ngân sách và tránh gửi lặp toàn section.

## So sánh trong ví dụ này

| Cách chia | Số chunk | Indexed body units | Chunk mang evidence A/B/C | Điểm cần lưu ý |
|---|---:|---:|---|---|
| Paragraph-aware 25/5 | 4 | 72 | C1 / C2 / C3 | Overlap giúp sát biên nhưng lặp 15 units; C4 không cần cho câu hỏi |
| Sentence-packed 25/0 | 3 | 55 | S1 / S2 / S3 | Giữ nguyên câu, nhưng S3 ghép thêm block ngoại lệ B05 |
| Structure-first, child 25/0 | 4 | 55 | H1.1 / H1.2 / H1.3 | Ranh giới trong sáng và heading rõ; câu hỏi tổng hợp cần ba child |

Đây **không** phải retrieval score: chưa chạy retriever nên chưa biết chunk nào thực tế được xếp cao. Đếm units cũng không thay thế phép so với model tokenizer. Ba cách có ranh giới/candidate count khác nhau, vì vậy khi benchmark cần cả top-k cố định lẫn cùng context-token budget.

## Điều ví dụ chứng minh — và không chứng minh

- Bằng chứng có thể trải trên nhiều Block; chunk chỉ là cách đóng gói, không được biến gold source range.
- Overlap tăng payload, nhưng không sinh bằng chứng mới.
- Chunker cấu trúc giúp giữ hierarchy; nó không tự đảm bảo retriever lấy đủ các child liên quan.
- Sentence packing giữ câu, nhưng các câu liên tiếp không nhất thiết cùng trả lời một query.
- Không kết luận một cách chia tốt hơn từ một đoạn được tự soạn. Muốn so chất lượng cần gold độc lập, corpus đa dạng, cùng retriever/tokenizer và phép đo đã khóa.

## Tự kiểm tra

1. Vì sao C2 có từ “trở lên” nhưng chưa đủ một mình cho range A?
2. Tính phần overlap duy nhất của C1–C4 và giải thích vì sao tổng 72 units không có nghĩa văn bản gốc dài 72 units.
3. Nếu top-3 chunk khác nhau về độ dài, điều kiện nào giúp so công bằng hơn top-3 đơn thuần?
4. Nếu B03 là bảng hai cột thay vì câu văn, điều gì phải đổi trong parser/chunker?
5. Vì sao gold ranges A/B/C phải giữ nguyên khi đổi từ window sang structure-first?

## Phạm vi

M15 chỉ walkthrough bằng ví dụ tổng hợp. Không sửa code, không sinh benchmark, không kiểm tra chất lượng tiếng Việt bằng người thứ hai, không tick AC-C01..C06 hoặc AC-L01..L03.