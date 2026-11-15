# Data contract: Document, Block, Chunk và câu hỏi đánh giá

## Document

Một Document biểu diễn một phiên bản nội dung nguồn đã đọc. document_id được sinh từ SHA-256 của byte file; thay đổi nội dung tạo ID khác. content_sha256 giữ toàn bộ checksum để phát hiện trùng lặp và xác nhận phiên bản. Bản chuẩn hóa lưu tên file, định dạng, ngôn ngữ nếu biết, bộ chuyển đổi và danh sách Block; không lưu đường dẫn máy cá nhân.

## DocumentBlock

Block giữ đơn vị có ý nghĩa từ tài liệu: heading, paragraph, list, table, hoặc code. Mỗi Block có ID ổn định trong đúng phiên bản Document, thứ tự, nội dung, đường dẫn heading và vị trí dòng trong nguồn. Bằng chứng đánh giá trỏ đến Document và Block, không trỏ đến Chunk, vì cách chia Chunk sẽ thay đổi trong thí nghiệm.

Giai đoạn đầu chỉ chuyển đổi Markdown và TXT UTF-8. Chưa coi OCR là đã hỗ trợ: PDF scan cần một bộ chuyển đổi OCR riêng cùng phép đo lỗi nhận dạng.

## Chunk

Chunk là đơn vị đầu vào của retriever. Nó giữ nội dung, thứ tự, Block nguồn, đường dẫn heading, offset ký tự [start, end) chính xác trong Block và phạm vi dòng của toàn Block nguồn, chiến lược và tham số chia. Baseline hiện tại dùng cửa sổ đơn vị không cách trắng, ưu tiên kết thúc ở ranh giới Block khi vừa giới hạn.

Đơn vị đếm hiện tại chỉ là đơn vị tách bằng khoảng trắng. Số này không phải số token của BPE hay tokenizer embedding/LLM. Mọi so sánh sau này phải ghi rõ tokenizer, kích thước, overlap, số chunk và các chunk vượt giới hạn.

## Evaluation question

Mỗi dòng JSONL chứa question_id, question, answerable, reference_answer và evidence. Câu trả lời được xác định là có thể trả lời phải có ít nhất một bằng chứng với document_id, block_id, và quote xuất hiện nguyên văn trong Block nguồn. Câu không trả lời được phải có danh sách bằng chứng rỗng và đáp án tham chiếu null.

Nhãn bằng chứng theo tài liệu/Block giúp so sánh các phương pháp chunking khác nhau trên cùng một ground truth.
## Schema v2 — neo nguồn độc lập parser (mốc 03)

Pilot v1 dùng schema_version=2. Giữ schema v1 cho mẫu cũ; không tự coi nhãn v1 có review metadata.

Câu v2 có question_id, question, question_type, group_id, split (dev/test), answerable, reference_answer, evidence_sets và review. Mỗi nhóm evidence_sets là một tập đầy đủ (AND); các nhóm là phương án thay thế (OR).

Mỗi anchor có source_sha256 của byte TXT nguồn và char_start/char_end/quote. Nội dung được decode UTF-8-sig, giữ nguyên newline trước khi tính offset; chỉ số kết thúc exclusive. Validator so quote chính xác với source[start:end]. Chưa có neo trang/bbox PDF.

Review gồm status draft/approved, reviewer và reviewed_at (YYYY-MM-DD). Approved yêu cầu tên/ngày; --require-reviewed từ chối draft và schema cũ không có metadata review. Kiểm tra này không tự xác minh danh tính/nghĩa đúng của nhãn.

Manifest pilot giữ revision nguồn Wikipedia, hash raw snapshot và hash TXT dẫn xuất. Đổi TXT phải đổi phiên bản/nhãn; không xem offset TXT là offset HTML.