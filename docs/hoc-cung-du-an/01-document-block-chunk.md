# Bài 01 — Từ tài liệu tới Chunk

## Mục đích

Trước khi để AI trả lời, phải biết đọc được gì từ tài liệu và mỗi phần đến từ đâu. Nếu đầu vào mất thông tin, embedding không thể đảm bảo khôi phục thông tin đã mất.

Nguồn demo: data/corpus/ocr_quality.md. Đây là mẫu tự soạn để học, chưa phải benchmark.

## Ba đối tượng

**Document:** cả file, có tên nguồn, định dạng, checksum và danh sách Block. ID hiện tại lấy từ byte file; sửa nội dung hoặc đổi kiểu xuống dòng cũng làm đổi hash.

**Block:** đơn vị có cấu trúc đọc ra: heading, paragraph, table, list, code. Mỗi Block có vị trí dòng và đường dẫn heading. TXT được đọc như chữ thuần.

**Chunk:** phần văn bản được chia cho retrieval. Baseline lấy tối đa một số đơn vị không có khoảng trắng; ưu tiên kết thúc ở ranh giới Block khi có thể. Block dài vẫn bị chia.

Ví dụ nguồn:

    một hai ba bốn năm sáu bảy

Với max-units=3, overlap-units=0:

    một hai ba
    bốn năm sáu
    bảy

Tham số này chưa dùng tokenizer model. Không thể gọi nó là số token của embedding/LLM.

Overlap là phần lặp giữa cửa sổ. Từ mốc 02, paragraph_aware_window_v2 giữ đúng số đơn vị overlap cả khi đi qua nhiều Block; bỏ ranh giới kết thúc khiến chunk không có nội dung mới. Xem bài 02 để biết ví dụ trước/sau.

## Truy nguồn

Chunk lưu block_ids và source_spans. Dùng:

    block.text[span.block_char_start:span.block_char_end]

để lấy lại phần văn bản trong Block. Offset cuối không bao gồm ký tự tại vị trí đó, theo quy tắc Python.

Số dòng trong span hiện tại vẫn là phạm vi của toàn Block, không phải phạm vi chính xác của phần chunk. Chưa có trang/bbox PDF. Schema sẽ tiếp tục phát triển khi thêm converter.

Heading được giữ trong nội dung chunk vì có thể chứa từ khóa riêng. Bảng được giữ thành Block chưa có nghĩa đã hiểu bảng: baseline vẫn có thể cắt bảng dài; thí nghiệm theo cấu trúc cần giữ tiêu đề cột và hàng.

## Nhãn đánh giá

Một câu hỏi có đáp án tham chiếu và evidence. Validator kiểm tra quote tồn tại trong Block. Nó không chứng minh quote đủ trả lời hay đáp án đúng nghĩa; người kiểm tra phải xác nhận.

Nhãn hiện tại gắn phiên bản parser. Khi so các converter, cần neo bằng chứng vào bản gốc độc lập parser.

## Đọc code

Trong rag_study/, đọc theo thứ tự:
1. models.py: dữ liệu có gì?
2. ingest.py: tài liệu thành Block thế nào?
3. chunking.py: Block thành Chunk thế nào?
4. evaluation.py: kiểm tra nhãn ra sao?
5. cli.py: gọi các bước qua console.

## Tự kiểm tra hiểu bài

1. Vì sao một Block không luôn bằng một Chunk?
2. Đổi chunking có nên làm đổi đáp án chuẩn không?
3. Vì sao đơn vị khoảng trắng khác token model?
4. Quote có thật đã đủ chứng minh đáp án đúng chưa?
5. Nếu sai thứ tự cột PDF, phải xem bước nào trước?

Hãy trả lời bằng ví dụ trong JSON demo.