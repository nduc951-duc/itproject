# Bài 02 — Vì sao phải kiểm tra parser và overlap trước khi đo RAG?

Cập nhật: 15/11/2026. Đây là kết quả kiểm tra phần mềm; chưa phải so sánh chất lượng retrieval.

## 1. Lỗi nhỏ ở đầu vào có thể làm mất bằng chứng

Parser trước đây biến tiêu đề “Ngôn ngữ C#” thành “Ngôn ngữ C”. Nó nhầm dấu # thuộc từ với dấu đóng heading.

Khi heading nhảy từ cấp 1 sang cấp 3, hai mục cấp 3 có thể bị gắn nhầm quan hệ cha/con. Cách sửa là nhớ cả cấp và tên heading, chỉ giữ các heading có cấp thấp hơn heading mới.

Khối code cũng có thông tin cần bảo toàn. Parser cũ xóa khoảng trắng đầu code và đóng code khi thấy một dấu fence ngắn hơn fence mở. Các lỗi này đã có ví dụ tái hiện trước khi sửa.

Khi kiểm tra quy tắc Markdown, tham chiếu CommonMark 0.31.2: fence đóng phải cùng loại và không ngắn hơn fence mở; phần đóng không có nội dung chữ. Parser hiện chỉ hỗ trợ một tập con Markdown, không tuyên bố tuân thủ toàn bộ CommonMark. [Nguồn chính thức](https://spec.commonmark.org/0.31.2/#fenced-code-blocks)

## 2. Lỗi overlap vừa được sửa

Nguồn ví dụ có hai Block:

    Block A: 0 1 2
    Block B: 3 4 5 6 7 8 9 10 11

Giới hạn 6 đơn vị, overlap 2.

Thuật toán cũ có thể tạo chunk “0 1 2”, rồi “1 2”. Chunk thứ hai không mang nội dung mới; nó chỉ lặp phần cuối chunk trước.

Nếu index các đoạn như vậy, số lượng chunk và độ lặp tăng vô ích. Đây là nguy cơ làm lệch phép đo chi phí và độ đa dạng bằng chứng, chưa phải kết luận đã đo ảnh hưởng Recall.

Phiên bản mới tạo:

    0 1 2
    1 2 | 3 4 5 6
    5 6 7 8 9 10
    9 10 11

Dấu | chỉ ranh giới Block để minh họa, không phải nội dung chèn vào chunk.

Quy tắc mới:
- Mỗi cửa sổ tối đa max-units.
- Ưu tiên kết thúc ở ranh giới Block nếu cửa sổ vẫn dài hơn overlap.
- Nếu ranh giới đó khiến chunk chỉ lặp nội dung, cắt tới giới hạn thay vì quay lại ranh giới cũ.
- Cửa sổ tiếp theo bắt đầu tại end - overlap.
- Đơn vị vẫn là khoảng trắng, chưa phải tokenizer model.

## 3. Vì sao phải đặt phiên bản?

Converter mới có tên markdown_v2, chunker mới là paragraph_aware_window_v2. Tên mới cho phép phân biệt kết quả trước và sau thay đổi.

Document ID vẫn là hash nội dung file, không tự thay theo parser. Vì vậy khi lưu nhãn/cache phải lưu cả phiên bản converter; Block ID một mình chưa đủ để phân biệt hai cách parse khác nhau. Việc bổ sung neo bằng chứng độc lập parser vẫn là bước kế tiếp.

## 4. Phần nào đã kiểm tra?

Bộ kiểm tra tăng từ 18 lên 30. Các kiểm tra mới gồm:
- Heading C#, dấu đóng heading và heading nhảy cấp.
- Fence ngắn hơn, khác loại, có chữ phía sau và chưa đóng.
- Giữ thụt đầu dòng code trong Block.
- Chunk qua nhiều Block có nội dung mới, đúng overlap và không vượt giới hạn.
- Ghép các source span để tái tạo đúng nội dung từng chunk.

Đã chạy lại convert/chunk/validate-eval. Mẫu OCR tạo 6 Block, 3 Chunk với số đơn vị 54, 60, 43.

Giới hạn còn lại: chưa kiểm tra toàn bộ Markdown; chưa có PDF/OCR; source_line của span vẫn là phạm vi toàn Block. Chunking có thể thay đổi khoảng trắng ngoài ranh giới từ, nên dùng Block/bản gốc để đọc code đầy đủ.

## 5. Tự kiểm tra

1. Vì sao chunk chỉ chứa overlap là vấn đề?
2. Giới hạn chunk quá nhỏ so với bảng thì nguy cơ gì?
3. Document ID không đổi nhưng parser đổi thì nhãn có còn chắc chắn đúng không?
4. 30 tests đạt có chứng minh RAG trả lời tốt không?

Bước tiếp theo là giữ bằng chứng gốc độc lập với cách chia chunk, rồi mới xây benchmark thực.