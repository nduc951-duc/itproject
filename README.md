# Tìm hiểu Retrieval Augmented Generation (RAG)

## Test tay trên Windows

Ở thư mục dự án, mở **Chay-RAG.cmd** để hỏi trực tiếp về tài liệu chính sách cửa hàng. Nhập mỗi câu hỏi trên một dòng, nhấn Enter, gõ `/thoat` để kết thúc. Mỗi câu được truy xuất độc lập. Để hỏi trên tài liệu riêng, chạy `.\Chay-RAG.cmd "C:\duong-dan\tai-lieu.md"` hoặc kéo một file TXT/Markdown vào biểu tượng Chay-RAG.cmd.

Gõ `/nguon S1` để xem nguyên văn đoạn S1 của lượt hỏi gần nhất, vị trí ký tự, hạng và mã chunk. Chạy `/nguon` để liệt kê mã đoạn. Console dùng engine trong thư mục `rag_study` ở gốc dự án, Ollama local ở cổng 11434 và cache riêng theo digest của BGE-M3. Mở Ollama trước khi chạy. Lần đầu chọn tài liệu mới, console tạo index trước khi hiện ô nhập.

Trên máy mới đã có Python 3.11+ và Ollama, chạy từ thư mục gốc bằng PowerShell:

Để chạy console theo cấu hình đo ở mục 3.5, chọn rõ `qwen2.5:3b` bằng lệnh dưới đây. Khi bỏ cờ `--chat-model`, console ưu tiên `qwen3-vl:8b-instruct` nếu đã cài, nếu không sẽ chọn `qwen3:4b`. Tên mô hình thực tế xuất hiện lúc khởi động.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -e ".[e5-tokenizer]"
    .\.venv\Scripts\python.exe -c "from pathlib import Path; from rag_study.e5_tokenizer import download_tokenizer_asset; download_tokenizer_asset(Path('data/processed/multilingual-e5-base-tokenizer.json'))"
    ollama pull bge-m3:latest
    ollama pull qwen2.5:3b
    .\Chay-RAG.cmd --chat-model qwen2.5:3b

Bắt đầu tại [TIEN_DO.md](TIEN_DO.md) để xem trạng thái, bài giải thích và lệnh tự chạy.

Repo này là bộ thực nghiệm chạy bằng console để tìm hiểu sâu từng giai đoạn của RAG trên tài liệu tiếng Việt. Mỗi thử nghiệm cần lưu cấu hình, dữ liệu nguồn, kết quả đo và các trường hợp lỗi để có thể giải thích và tái lập.

Để phát lại phép đo tập phát triển ở mục 3.2–3.4, chạy `.\.venv\Scripts\python.exe scripts/replay_store_retrieval.py --current-dev` từ thư mục gốc sau khi chuẩn bị mô hình và tokenizer. Runner so sánh các cấu hình chia đoạn, đo ba cách truy xuất và chạy ba chế độ ngữ cảnh với Qwen2.5 3B. Console ở mục 3.5 dùng chỉ mục riêng và truy xuất hybrid. Bản ghi đối chiếu nằm ở [report/06](report/06-so-sanh-chunking-va-thiet-ke-danh-gia.md) và [report/14](report/14-danh-gia-generation-faithfulness.md).

## Chạy nhanh

Các lệnh nền tảng dưới đây dùng thư viện chuẩn; console RAG cần thêm tokenizer và Ollama như hướng dẫn bên trên.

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
