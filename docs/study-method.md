# Phương pháp nghiên cứu

## Mục tiêu

Đề tài giữ tên **“Tìm hiểu Retrieval Augmented Generation (RAG)”**. Sản phẩm là công cụ console phục vụ khảo sát kỹ thuật; không lấy một ứng dụng nghiệp vụ hoặc giao diện làm trọng tâm. Mục tiêu là giải thích được từng bước, đo được trade-off và lần ra nguyên nhân lỗi từ tài liệu nguồn đến câu trả lời.

## Nguyên tắc so sánh

- Dùng cùng tài liệu, câu hỏi, nhãn bằng chứng và phiên bản cấu hình khi so hai phương pháp.
- Chọn tham số trên tập phát triển; chỉ báo cáo kết quả cuối trên tập kiểm tra đã khóa.
- Ghi phiên bản thư viện/model, phần cứng, seed nếu có, thời gian lập chỉ mục, độ trễ truy vấn, RAM và chi phí.
- Báo cáo cả số tổng hợp và ví dụ lỗi; không lấy một metric LLM-as-a-judge làm chân lý duy nhất.
- Bắt đầu từ baseline nhỏ, rồi chỉ thay một nhóm biến mỗi thí nghiệm để biết cải thiện đến từ đâu.

## Bộ dữ liệu

Mẫu hiện tại chỉ là dữ liệu hướng dẫn về OCR, không đại diện cho bộ đánh giá luận văn. Bộ chính cần có tài liệu tiếng Việt được phép sử dụng, câu hỏi do người viết kiểm tra, đáp án tham chiếu và trích dẫn nguồn ở cấp Block/trang. Bao gồm câu hỏi tra cứu trực tiếp, diễn đạt khác, tổng hợp nhiều nguồn, bảng/hình/scan và câu không có đáp án.

Tách theo tài liệu khi có thể để tránh các đoạn gần trùng lọt vào cả tập phát triển và tập kiểm tra. Ghi nguồn, quyền sử dụng và phiên bản cho mỗi tài liệu.

## Các giai đoạn và phép đo

1. **Chuyển đổi** — kiểm tra thứ tự đọc, mất nội dung, bảng và vùng ảnh. Với OCR, dùng trang có bản chép chuẩn để đo CER/WER và phân tích riêng lỗi dấu tiếng Việt.
2. **Chunking** — so sánh độ dài cố định, ranh giới đoạn/đệ quy, cấu trúc và semantic. Đo Recall@k, MRR/nDCG@k trên bằng chứng gốc; thống kê số chunk, độ dài, độ trễ và trường hợp bằng chứng bị chia.
3. **Embedding và retrieval** — dùng cùng chunk/corpus; đo Recall@k, MRR/nDCG@k, latency, bộ nhớ chỉ mục. Tách câu hỏi từ khóa khỏi câu hỏi diễn đạt lại.
4. **Vector index** — lấy tìm kiếm chính xác làm tham chiếu; so mức giữ chất lượng khi giảm thời gian/bộ nhớ.
5. **Reranker** — so thứ hạng trước/sau rerank trên cùng candidate pool; báo cải thiện metric cùng độ trễ.
6. **Sinh câu trả lời** — cố định prompt/model trong mỗi phép so sánh; chấm độ đúng, faithfulness, tính đầy đủ, độ đúng trích dẫn và tỷ lệ từ chối đúng.
7. **Phân tích lỗi** — gán lỗi cho chuyển đổi, chunk, truy xuất, xếp hạng, giới hạn ngữ cảnh hoặc sinh câu trả lời.

Metric retrieval tính tự động từ nhãn bằng chứng. Metric sinh có thể kết hợp rubric thủ công và công cụ chấm hỗ trợ; cần lấy mẫu để kiểm tra độ đồng thuận của người chấm. Không tuyên bố con số tổng hợp khi chưa công bố tập câu hỏi, cấu hình và cách chấm.

## Phạm vi phiên bản đầu

Đã chọn: mô hình dữ liệu nguồn có provenance, bộ đọc Markdown/TXT, baseline chunking, và validator nhãn đánh giá. Chưa đưa PDF/OCR, embedding, vector database hay LLM vào để mỗi giai đoạn sau có thể được nghiên cứu và so sánh riêng.