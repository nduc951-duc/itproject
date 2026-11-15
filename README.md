# Tìm hiểu Retrieval Augmented Generation (RAG)

Bắt đầu tại [TIEN_DO.md](TIEN_DO.md) để xem trạng thái, bài giải thích và lệnh tự chạy.

Repo này là bộ thực nghiệm chạy bằng console để tìm hiểu sâu từng giai đoạn của RAG trên tài liệu tiếng Việt. Mỗi thử nghiệm cần lưu cấu hình, dữ liệu nguồn, kết quả đo và các trường hợp lỗi để có thể giải thích và tái lập.

Giai đoạn nền tảng hiện thực hóa luồng **tài liệu Markdown/TXT → Document/Block → Chunk có nguồn gốc** và quy tắc gán nhãn câu hỏi tham chiếu. Chưa chọn model hay vector store thay người học; các thành phần đó sẽ được thêm thành từng thí nghiệm độc lập.

## Chạy nhanh

Yêu cầu Python 3.11 trở lên. Các chức năng hiện tại chỉ dùng thư viện chuẩn.

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -e .
    rag-study inspect data/corpus/ocr_quality.md
    rag-study chunk data/corpus/ocr_quality.md --max-units 60 --overlap-units 10
    rag-study validate-eval data/evaluation/questions.example.jsonl --corpus data/corpus

Có thể dùng python -m rag_study thay cho lệnh rag-study.

## Lệnh console

- inspect <file>: chuyển đổi và in Document/Block cùng vị trí nguồn.
- convert <file> --output <json>: lưu biểu diễn Document đã chuẩn hóa.
- chunk <file>: tạo chunk theo baseline giữ ranh giới đoạn; kích thước đếm bằng đơn vị tách theo khoảng trắng, không giả làm token của một model cụ thể.
- validate-eval <jsonl> [--corpus <dir>]: kiểm tra bộ câu hỏi, đáp án, bằng chứng và đối chiếu trích dẫn với tài liệu gốc.

Các bản chuyển đổi và kết quả thử nghiệm nên lưu trong data/processed/ hoặc runs/; chúng được loại khỏi Git theo mặc định. Dữ liệu đánh giá có đáp án chuẩn cần được quản lý riêng và không dùng để điều chỉnh trên tập kiểm tra cuối.

## Lộ trình nghiên cứu

1. Kiểm tra chuyển đổi: Markdown/TXT, rồi PDF có lớp chữ, PDF scan/OCR, DOCX, bảng và hình.
2. So sánh chunking: theo độ dài, theo đoạn/đệ quy, theo cấu trúc và semantic; đo độ phủ bằng chứng, độ chính xác truy xuất, độ trễ và kích thước chỉ mục.
3. So sánh embedding tiếng Việt/đa ngôn ngữ với cùng bộ câu hỏi và cùng các lựa chọn truy xuất.
4. So sánh BM25, dense, hybrid, các kiểu vector index và reranker.
5. Đánh giá sinh câu trả lời, độ trung thành với nguồn, trích dẫn và khả năng từ chối khi thiếu bằng chứng.
6. Phân tích lỗi và lập báo cáo dựa trên kết quả đo; không chọn cấu hình chỉ theo cảm nhận.

Thiết kế dữ liệu và quy trình đánh giá nằm trong docs/data-contract.md và docs/study-method.md.
## Baseline truy xuất và đo kết quả (mốc 04)

Đọc docs/hoc-cung-du-an/04-bm25-va-cach-do-retrieval.md.

    .\.venv\Scripts\python.exe -X utf8 -m rag_study search-bm25 "Học tăng cường là gì?" --corpus data/corpus/pilot-v1 --k 3
    .\.venv\Scripts\python.exe -X utf8 -m rag_study evaluate-bm25 data/evaluation/pilot-v1.questions.jsonl --corpus data/corpus/pilot-v1 --output-dir runs/my-bm25-dev-preview --split dev --allow-draft

Lệnh evaluate mặc định yêu cầu nhãn approved; chỉ cho preview draft trên dev. Mỗi lần chạy chọn thư mục mới. Hiện pilot chưa được duyệt nên số preview không phải benchmark chính thức.
## Nghiệm thu và review

- Review hiện tại: [Tổng kết 15/11/2026](report/2026-11-15-review-tong-ket.md).
- Hợp đồng cho mốc sau: [Tiêu chí nghiệm thu](docs/TIEU_CHI_NGHIEM_THU.md).
- Trạng thái hiện tại là nền nghiên cứu/preview; chưa đủ kết luận chất lượng RAG.