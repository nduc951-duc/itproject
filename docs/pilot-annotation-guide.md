# Chuẩn bị pilot: gán nhãn bằng chứng trước khi benchmark

Trạng thái mốc 03: đã có pilot nháp 10 TXT / 40 câu, chưa có câu được người duyệt độc lập. Mở ../data/evaluation/pilot-v1-review.md để xem.
Quy mô mục tiêu ban đầu: 10–15 tài liệu và khoảng 40 câu hỏi. Chỉ quyết định cấu hình sau khi pilot cho thấy schema và cách đo phù hợp.

## Chọn tài liệu

Chọn một miền tiếng Việt có nguồn công khai và điều kiện dùng rõ ràng. Tài liệu cần đủ loại cấu trúc để kiểm tra câu hỏi tra cứu, diễn đạt lại, nhiều đoạn, bảng/hình/scan. Hai câu OCR demo hiện tại không được coi là pilot.

Mỗi nguồn ghi: source_id, tên, URL/xuất xứ, quyền dùng, ngày lấy, SHA-256, loại file, ngôn ngữ, converter/version và hạn chế đọc. Không dùng tên file làm định danh duy nhất.

## Phân bố câu hỏi tham khảo

| Nhóm | Số câu dự kiến |
| --- | --- |
| Tra cứu trực tiếp | 8 |
| Diễn đạt lại | 8 |
| Tên riêng/mã/số chính xác | 6 |
| Tổng hợp nhiều đoạn | 6 |
| Bảng/hình/scan | 6 |
| Không có đáp án trong corpus | 6 |

Tổng 40, nhưng phân bố có thể điều chỉnh theo nội dung thực. Loại câu hỏi có thể có nhãn phụ; khi báo cáo không cộng các nhãn chồng lặp như các nhóm độc lập.

## Mỗi câu cần lưu gì?

- ID, câu hỏi, nhóm, độ khó, split.
- Có thể trả lời từ corpus hay không.
- Đáp án tham chiếu và các ý bắt buộc.
- Tập bằng chứng đủ trả lời, cùng các tập thay thế nếu có.
- Mỗi bằng chứng neo vào tài liệu gốc: checksum/version và trang/vùng hoặc khoảng ký tự bản gốc.
- Quote được người kiểm tra đối chiếu. Block/Chunk ID chỉ là ánh xạ của converter/chunker hiện tại.
- Người kiểm tra, ngày kiểm tra, ghi chú bất đồng và trường hợp chưa chắc chắn.

Schema v2 đã hỗ trợ checksum/offset TXT, các tập bằng chứng thay thế và review gate. Nhãn v1 gắn Block vẫn giữ cho mẫu cũ. Neo TXT chưa thay thế neo trang/vùng gốc khi đánh giá converter PDF.

## Tránh rò rỉ đánh giá

Chọn nhóm câu hỏi tương tự vào cùng split. Khóa test trước khi dùng điểm để chọn tham số. Tài liệu test vẫn phải có trong index khi đánh giá retrieval; điều cần giữ kín khỏi quá trình chọn cấu hình là đáp án và điểm test.

Câu không có đáp án phải được kiểm tra trên toàn corpus; không phải cứ retriever không tìm ra thì coi là không có đáp án.

## Chấm bằng chứng thế nào?

Ví dụ câu hỏi yêu cầu cả điều kiện A và ngoại lệ B: tìm được A nhưng không có B không đủ để coi thành công toàn bộ.

Nếu hai chunk overlap cùng chứa A, không tính A hai lần. Khi đổi chunker, giữ nguyên bằng chứng gốc rồi tính lại ánh xạ, tránh việc đổi cách chia làm thay luôn ground truth.

Với bảng, giữ tên cột/hàng để hiểu đúng giá trị. Với hình, kiểm tra ý nghĩa/quan hệ chứ không chỉ sự xuất hiện của chữ.

## Cổng sẵn sàng

- Nguồn được ghi và file/checksum khớp.
- Mỗi câu có đáp án/bằng chứng được người kiểm tra xác nhận.
- Câu ngoài phạm vi đã kiểm tra trên corpus.
- Split không trộn câu gần trùng.
- Validator chạy đạt nhưng không được thay thế kiểm tra ý nghĩa.
- Cách tính metric và ngân sách thí nghiệm được ghi trước khi chạy.

Chưa đạt các điều kiện này thì chỉ chạy kiểm tra luồng dữ liệu, chưa đưa số vào kết luận nghiên cứu.