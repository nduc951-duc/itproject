# Pilot v1 — tiếng Việt, AI và học máy

## Có gì trong bộ này?

- 10 tài liệu TXT trích phần mở đầu Wikipedia tiếng Việt, tổng 33 đoạn và 19.365 byte UTF-8.
- 10 raw JSON chứa HTML từ API tại revision cụ thể.
- Manifest có nguồn, revision, checksum TXT/raw và thông tin giấy phép.
- 40 câu hỏi nháp: 13 trực tiếp, 10 diễn đạt lại, 7 từ khóa/mã, 6 nhiều nguồn, 4 không có đáp án.
- 24 câu dev, 16 câu test; câu cùng group_id không đi qua hai split.
- 43 neo bằng chứng gắn checksum và khoảng ký tự trong TXT cố định.
- 0 câu được người duyệt độc lập xác nhận. Không gọi bộ này là benchmark đã sẵn sàng.

## Mở file nào?

1. [Bản xem để duyệt từng câu](../evaluation/pilot-v1-review.md).
2. [Nhãn JSONL](../evaluation/pilot-v1.questions.jsonl).
3. [Manifest](../manifests/pilot-v1.json).
4. [Nguồn và giấy phép](ATTRIBUTION.md).
5. [Báo cáo kiểm tra dữ liệu](../../report/pilot-v1-data-audit.json).

## Bằng chứng neo vào đâu?

source_sha256 là hash chính xác của file TXT dẫn xuất đã lưu. char_start/end là vị trí ký tự trong nội dung decode UTF-8-sig, không đổi CRLF/LF trước khi đếm; end không bao gồm ký tự cuối.

Đây không phải offset trong HTML Wikipedia. Manifest giữ revision và raw snapshot để lần ngược quá trình trích xuất. Các thí nghiệm đổi parser/chunker trên cùng TXT không làm đổi nhãn này. Khi so converter HTML/PDF, cần neo ở artifact gốc tương ứng (HTML/page/bbox), không tự chuyển offset TXT thành offset PDF.

Trong một evidence_set, cần đủ mọi neo (AND). Nhiều evidence_set là các tập thay thế hợp lệ (OR). Pilot hiện có một tập mỗi câu; bộ kiểm tra đã có trường hợp nhiều tập.

## Tái lập offline

Tại root repo:

    .\.venv\Scripts\python.exe -X utf8 scripts/build_pilot_corpus.py
    .\.venv\Scripts\python.exe -X utf8 scripts/build_pilot_questions.py
    .\.venv\Scripts\python.exe -X utf8 scripts/audit_pilot.py
    .\.venv\Scripts\python.exe -X utf8 -m rag_study validate-eval data/evaluation/pilot-v1.questions.jsonl --corpus data/corpus/pilot-v1

Không cần tải lại nếu đã có snapshot. --download của script corpus chỉ lấy snapshot còn thiếu và giãn 3 giây mỗi request. Không có LLM/API có phí.

Các artifact nguồn/nhãn đã tồn tại khác nội dung dự kiến sẽ không bị ghi đè. Nếu đã duyệt/sửa câu hỏi, không chạy builder để “reset”; giữ bản đã sửa và dùng audit_pilot.py. Muốn thay nguồn/thuật toán trích xuất thì tạo version corpus mới.

## Chế độ chặn nhãn nháp

    .\.venv\Scripts\python.exe -X utf8 -m rag_study validate-eval data/evaluation/pilot-v1.questions.jsonl --corpus data/corpus/pilot-v1 --require-reviewed

Hiện lệnh phải trả exit code 1 với 40 câu draft. Đây là cổng chặn hoạt động đúng, không phải 40 lỗi nguồn. Người duyệt đọc nguồn/đáp án rồi cập nhật review trong JSONL; không đổi trạng thái hàng loạt chỉ để qua kiểm tra.

## Giới hạn

- Chỉ có phần mở đầu, tổng dung lượng nhỏ. Chưa phù hợp kết luận về ANN ở quy mô lớn hay long-context.
- Chưa có PDF/DOCX, bảng, ảnh hoặc scan; không đo OCR ở pilot này.
- Một số câu định nghĩa dễ, một số câu nhiều nguồn là câu tổng hợp có cấu trúc do agent soạn. Cần người duyệt điều chỉnh độ tự nhiên/độ khó và bổ sung tập bằng chứng thay thế.
- Wikipedia là dữ liệu truy xuất trong pilot, không thay tài liệu nghiên cứu gốc khi giải thích thuật toán.
- Kiểm tra quote và checksum chỉ chứng minh toàn vẹn dữ liệu; không tự chứng minh đáp án đúng/đủ hoặc câu ngoài phạm vi thật sự không thể trả lời.
- Số liệu audit không phải Recall/MRR hay độ đúng câu trả lời RAG.
## Mẫu chuyển đổi PDF bổ sung — chưa phải benchmark

- [Audit nguồn Basic Vietnamese](raw/msu-basic-vietnamese/README.md): hai trang rasterized từ PDF CC BY-NC 4.0, kèm manifest, SHA-256 và bản text nháp chưa được người kiểm tra.
- Ảnh đầu ra là rasterization sạch từ PDF, không phải ảnh scan tự nhiên. Chưa chạy OCR và chưa đo CER/WER.
- Attribution/license riêng: `raw/msu-basic-vietnamese/ATTRIBUTION.md`. Bản đầy đủ chỉ dùng cho mục đích phi thương mại và các ngoại lệ media phải được tôn trọng.