# Chương 1 — Tổng quan RAG và hướng nghiên cứu

**Trạng thái: bản nháp ban đầu; chưa có kết quả thực nghiệm.**
Cập nhật 15/11/2026.

## Bài toán

Bài RAG của Lewis và cộng sự kết hợp bộ nhớ tham số của mô hình seq2seq với kho passage Wikipedia và neural retriever; khảo sát biến thể truy xuất theo sequence và token. [1] Pipeline console của đề tài là lựa chọn để khảo sát thành phần, không tái hiện toàn bộ quá trình huấn luyện của bài gốc.

## Hai luồng

Chuẩn bị dữ liệu: file → chuyển đổi/OCR → Block → Chunk → embedding/từ khóa → chỉ mục.

Trả lời: câu hỏi → truy xuất candidate → xếp hạng lại → chọn ngữ cảnh → sinh câu trả lời → đối chiếu nguồn.

Document, Block, Chunk và vector có vai trò khác nhau. Vector phải gắn model/phiên bản vì cùng đoạn chữ có thể có biểu diễn khác theo model.

DPR là ví dụ dense retrieval dùng dual encoder cho câu hỏi và passage. [2] Kết quả trên benchmark gốc chưa chứng minh model tốt cho corpus tiếng Việt của đề tài.

## Cách nghiên cứu

Haystack phân biệt đánh giá thành phần và toàn pipeline, thống kê và dùng model. [3] Đề tài vì vậy đo riêng chuyển đổi, retrieval và câu trả lời để phân biệt nơi gây lỗi.

Các câu hỏi nghiên cứu:
1. Chuyển đổi chữ/scan/bảng/hình gây lỗi gì?
2. Chunking nào phù hợp cấu trúc nào?
3. Embedding nào phù hợp từng nhóm câu hỏi tiếng Việt?
4. BM25/dense/hybrid bổ sung nhau ở đâu?
5. Index/store đánh đổi gì về tốc độ, bộ nhớ và chất lượng?
6. Reranker cải thiện bao nhiêu và tốn thêm gì?
7. Câu trả lời đúng, có bằng chứng, trích dẫn đúng và từ chối đúng đến đâu?

## Phải đọc tiếp

- Phần phương pháp và thực nghiệm đầy đủ của bài gốc.
- So RAG, long-context, fine-tuning và tìm kiếm thuần bằng điều kiện áp dụng.
- Nguồn gốc BM25, HNSW, RRF, cross-encoder.
- Hoàn thiện corpus và rubric trước khi báo cáo số.

## Nguồn

[1] Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, NeurIPS 2020. https://arxiv.org/abs/2005.11401 — mới kiểm tra abstract và thông tin v4 ngày 15/11/2026, chưa đánh dấu đọc toàn bài.

[2] Karpukhin et al., Dense Passage Retrieval for Open-Domain Question Answering, EMNLP 2020. https://arxiv.org/abs/2004.04906 — mới kiểm tra abstract và thông tin v3 ngày 15/11/2026, chưa đánh dấu đọc toàn bài.

[3] Haystack Documentation, Evaluation. https://docs.haystack.deepset.ai/docs/evaluation — đọc trang evaluation ngày 15/11/2026; trang hiển thị version 3.5.