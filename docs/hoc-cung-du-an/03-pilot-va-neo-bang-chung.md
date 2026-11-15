# Bài 03 — Xây pilot và giữ bằng chứng khi đổi Chunk

## Pilot là gì?

Pilot là một bộ thử nhỏ để phát hiện lỗi trong cách chuẩn bị dữ liệu và cách chấm trước khi mở rộng nghiên cứu. Nó không phải bằng chứng rằng một phương pháp đã tốt nhất.

Pilot v1 có 10 file tiếng Việt về AI/học máy và 40 câu nháp. Xem data/pilot/README.md để mở bản duyệt từng câu.

## Từ nguồn công khai tới bản dùng nghiên cứu

1. API trả revision ID của một bài.
2. Tải HTML phần mở đầu theo đúng revision đó; lưu raw JSON.
3. Trích các paragraph đủ dài, loại reference marker/lỗi hiển thị/bảng/media và gộp khoảng trắng.
4. Lưu TXT cố định, hash cả TXT lẫn raw snapshot trong manifest.
5. Viết câu hỏi/đáp án nháp, neo quote vào TXT.
6. Kiểm tra tự động; sau đó người duyệt kiểm tra ý nghĩa.

Nguồn và lịch sử tác giả được giữ trong ATTRIBUTION.md. Nội dung dẫn xuất và nhãn có trích văn bản dùng CC BY-SA 4.0. Không lấy giấy phép văn bản áp dụng cho ảnh.

## Vì sao thay nhãn Block bằng neo nguồn?

Nhãn cũ nói “quote nằm trong Block b0004”. Nếu đổi parser, b0004 có thể là đoạn khác.

Nhãn mới nói “trong file có hash H, từ ký tự a tới b đúng bằng quote Q”. Khi chỉ đổi cách chia đoạn/chunk trên cùng TXT, H/a/b/Q không đổi.

Ví dụ minh họa, không lấy từ benchmark:

    Văn bản: AI học từ dữ liệu.
    Quote:   học từ dữ liệu.
    Khoảng:  [3, 18)

Cần xác nhận chỉ số trên chuỗi thật bằng Python, không tự đếm byte UTF-8. Một ký tự tiếng Việt có thể chiếm nhiều byte; checksum tính trên byte, offset trong schema này tính trên ký tự.

Trong pilot, “nguồn” ở phép neo là TXT dẫn xuất cố định, không phải HTML nguyên bản; raw HTML và revision được giữ để truy ngược. Chưa có ánh xạ trang/vùng PDF.

## Câu cần nhiều bằng chứng

Giả sử đáp án cần A và B:
- evidence_sets = [[A, B]]: phải đủ A và B.
- evidence_sets = [[A, B], [C]]: đủ A+B hoặc đủ C.

Không cộng trùng một bằng chứng vì nhiều chunk overlap chứa nó. Nếu chunk chỉ có một nửa quote thì không tự coi đã đủ cả quote; bước retrieval/evaluation sau phải tính độ phủ nguồn.

## Draft khác approved thế nào?

Draft: agent đã soạn, kiểm tra quote khớp nhưng chưa có người duyệt độc lập.

Approved: người có tên đã đối chiếu câu hỏi, đáp án, toàn bộ bằng chứng và ghi ngày duyệt. Đây là thông tin do người duyệt khai báo; chương trình kiểm tra đủ trường, không xác thực danh tính ngoài hệ thống.

Lệnh thường kiểm tra cấu trúc/nguồn. --require-reviewed còn chặn draft. Hiện 40 câu bị chặn là đúng trạng thái.

## Bạn cần hiểu được

- Vì sao model không tìm thấy chưa chứng minh corpus không có đáp án?
- Vì sao bộ 40 câu nhỏ chưa đủ để chọn công nghệ cho mọi bài toán?
- Vì sao đổi parser có thể đổi Block ID nhưng không cần đổi quote trong TXT cố định?
- Vì sao có đủ trích dẫn chưa chắc câu trả lời đúng nghĩa?
- Vì sao không dùng điểm test để chọn tham số?

Bước tiếp theo: duyệt nhãn, cải thiện chất lượng/độ khó câu hỏi và mở rộng loại tài liệu trước khi kết luận bằng benchmark.