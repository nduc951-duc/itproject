# M13 — Đối chiếu tóm lược với phương pháp và kết quả bài RAG

**Ngày audit:** 17/11/2026  
**Trạng thái:** Dev preview, chờ Reviewer; không phải benchmark.  
**Phạm vi:** đọc các phần phương pháp/kết quả liên quan của bài JORIT 15 trang; đối chiếu với summary trong corpus v2; kiểm tra mức có thể đọc của bài CTU. Không chạy code, tải QA/dataset, tái lập kết quả, hoặc sửa corpus v2.

## 1. Kết luận ngắn

Summary JORIT trong corpus v2 ghi đúng cấu hình chính ở abstract nhưng mới là draft dựa trang đầu/abstract. Audit các phần phương pháp và kết quả bổ sung được bối cảnh cần thiết: tác giả báo cáo 170 tài liệu luật Việt Nam (~1,8 triệu tokens), một pipeline dense cosine top-k trên Chroma, chunk cửa sổ cố định có overlap, và đánh giá trên 150 query–answer pairs. Các con số đều là kết quả tác giả tự báo cáo; audit này không tải corpus, nhãn, mã nguồn hay thực hiện lại thí nghiệm.

Có các giới hạn báo cáo quan trọng để ghi khi trích dẫn: paper không nêu kích thước/overlap chính xác của chunk trong các phần đã đọc; không mô tả BM25 hoặc reranker trong pipeline được báo cáo; human rating chỉ trên 50/150 câu; không thấy thống kê inter-rater, khoảng tin cậy, hay công thức chuyển rubric 1–5 thành citation accuracy 98,2%. Vì vậy các số này hữu ích làm ví dụ một nghiên cứu ứng dụng, chưa đủ để kết luận cấu hình nào tốt cho RAG tiếng Việt nói chung.

Với bài CTU, trang nhà xuất bản và abstract xác nhận mục tiêu SACR, ViCH-QA cùng các headline metrics, nhưng liên kết PDF không trả được nội dung phương pháp có thể đọc trong công cụ nghiên cứu hiện tại. Do đó summary CTU vẫn chỉ được xem là abstract-level; chưa có kiểm tra toàn văn, chưa lấy ViCH-QA và chưa tái lập số.

## 2. JORIT: các chi tiết phương pháp được xác nhận trong bài

Nguồn: Hoang & Nguyen (2026), “Development of an Offline RAG Chatbot for Answering Food Hygiene and Safety Questions Based on Vietnamese Legal Frameworks”, DOI 10.56578/jorit050108. Bài ghi license CC BY 4.0. Đã đọc các phần 2.1–2.5, 3.3.1–3.3.5, 4.2, 5.2, 6.3 và 6.5 của PDF 15 trang. [PDF chính thức](https://library.acadlore.com/JORIT/2026/5/1/JORIT_05.01_08.pdf).

### Corpus và tiền xử lý

- Tác giả nói crawl văn bản từ cổng VBPL của Bộ Tư pháp; có luật, nghị định, thông tư và trạng thái pháp lý. Bài nêu 170 tài liệu, khoảng 1,8 triệu tokens.
- Bảng phân bố ghi: 94 thông tư, 36 quyết định, 18 nghị định, 13 thông tư liên tịch, 5 chỉ thị, 3 luật và 1 nghị quyết.
- Tiền xử lý gộp chuỗi whitespace thành một khoảng trắng; chunking dùng sliding window có overlap; chunk ID kết hợp nội dung chuẩn hóa, đường dẫn nguồn và chỉ số chunk.
- Bài không nêu số token/ký tự mỗi chunk hoặc độ overlap trong các phần đã kiểm tra. Vì thế không thể tái tạo chính xác segmentation chỉ từ bài viết.

### Pipeline và cấu hình

- Embedding: BAAI/bge-small-en-v1.5; vector store: Chroma; similarity: cosine; phần phân tích retrieval nói top-k = 5.
- Generation: Qwen2.5:7B-Instruct-Q4_0 qua Ollama; hệ thống có CLI và Flask admin. Các phần này phù hợp với tóm lược v2.
- Bài dùng từ “hybrid” cho kết hợp retrieval với generation / chiến lược trả lời RAG và fallback. Pipeline retrieval được mô tả cụ thể là embedding + cosine top-k; trong các phần đã kiểm tra không thấy BM25/lexical fusion. Không nên trích bài này như một thí nghiệm so sánh hybrid BM25+dense.
- Bài nói chọn embedding sau một benchmark nhưng phần đọc được không nêu benchmark hoặc bảng so sánh embedding. Embedding có hậu tố “en” là một lựa chọn được báo cáo bởi tác giả; tên model tự nó không chứng minh kết quả tiếng Việt kém hay tốt.
- Không có bước reranking trong retrieval chính; phần thảo luận xác nhận fixed top-k và không có neural/LLM reranker. Không có query rewrite mạnh.

### Thiết kế đánh giá và con số bài báo báo cáo

- Chọn Qwen trong một pilot 10 câu từ bộ câu hỏi an toàn thực phẩm năm 2014; paper báo điểm correctness/context và thời gian, nhưng mẫu nhỏ và rubric/độ biến động của pilot không được báo chi tiết.
- Đánh giá hệ thống chính chia 3 kịch bản, mỗi kịch bản 50 truy vấn: tuân thủ đơn lượt, nghiên cứu quy định nhiều lượt, và câu hỏi công chúng mở; tổng 150 query–answer pairs.
- Với Recall@5, tác giả mô tả gán thủ công các điều khoản/đoạn liên quan cho truy vấn rồi map sang chunk ID. Hai người chấm độc lập faithfulness/citation trên 50 cặp Q-A; bất đồng được thảo luận đến đồng thuận.
- Bảng kết quả do bài báo báo cáo: Recall@5 = 0,88; human faithfulness = 4,3/5; citation accuracy = 98,2%; đồng bộ 10 file = 18,2 giây; response latency trung bình = 3,8 giây.

## 3. Đánh giá khả năng kiểm tra và giới hạn suy luận

1. **Đơn vị, công thức metric và nguy cơ phụ thuộc retriever:** Table 4 định nghĩa retrieval recall là tỷ lệ ground-truth chunks xuất hiện trong top-5, còn §3.3.5 mô tả Recall@5 là số relevant chunks trong top-5 rồi lấy trung bình theo query. Chưa rõ hai cách diễn đạt này được hiện thực hóa thành cùng một công thức như thế nào. §3.3.5 nói annotator đọc toàn văn tài liệu pháp luật đã được truy xuất để tìm clause liên quan rồi map sang chunk; không nói rõ họ rà toàn bộ corpus độc lập với kết quả retriever hay chỉ các tài liệu đã truy xuất. Vì vậy có nguy cơ gold bị giới hạn/điều kiện theo kết quả retriever, nhưng chưa đủ căn cứ kết luận chắc chắn có leakage hoặc số 0,88 sai. Không có tệp qrels/câu hỏi/điều khoản để kiểm tra độc lập. Citation accuracy được báo dạng phần trăm trong khi rubric mô tả thang 1–5; công thức quy đổi citation score sang 98,2% không được nêu trong phần đã đọc.
2. **Độ bất định và độ nhất trí:** bài nêu hai annotator và adjudication, nhưng không thấy Cohen’s kappa/weighted kappa, khoảng tin cậy, bootstrap hoặc độ phân tán điểm. Không thể đánh giá mức ổn định của 4,3/5 hay 98,2% từ bảng tổng hợp.
3. **Phạm vi mẫu:** retrieval đánh giá trên 150 truy vấn của một miền luật; đánh giá người chỉ 50 câu. Không nên khái quát sang hỏi đáp RAG đa miền hoặc tiếng Việt tổng quát.
4. **Chunking và embedding:** thiếu thông số chunk/overlap khiến phép so sánh chunking không tái lập; không có so sánh embedding hoặc reranker để rút khuyến nghị cho các thành phần đó.
5. **So sánh hệ thống:** kết quả chính là một pipeline được dựng với các target định trước. Không thấy ablation công bằng cùng qrels cho BM25, dense, hybrid lexical+dense, chunker khác nhau, embedding khác nhau và reranker.
6. **Dữ liệu pháp luật theo thời gian:** dữ liệu luật có hiệu lực/hết hiệu lực thay đổi. Bài mô tả lọc trạng thái khi crawl nhưng audit này không có snapshot nguồn/manifest để tái lập corpus đúng thời điểm.
7. **Lỗi được chính bài nêu:** truy xuất có thể thiếu điều khoản phân tán/cross-reference; một ví dụ trả lời trách nhiệm cơ quan quá thận trọng và thiếu bản đồ phân cấp. Tác giả nêu query expansion, liên kết cross-document và hierarchical retrieval là hướng cải thiện.

### Kết luận về summary v2

Summary v2 đúng ở mức abstract về domain, Chroma, Qwen và BAAI/bge-small-en-v1.5. Audit này mở rộng hiểu biết trong report, nhưng **không sửa snapshot hoặc summary trong rag-vietnamese-v2** để giữ nguyên hash/review M12. Nếu cần thay nội dung summary sau người duyệt, phải tạo corpus version kế tiếp và manifest mới.

## 4. CTU/SACR: phạm vi xác minh được

Trang bài CTU ghi bài được xuất bản ngày 09/11/2026, DOI 10.22144/ctujoisd.2026.056, CC BY-NC 4.0. Abstract nêu SACR (một summary/document được thêm vào các chunk), ViCH-QA 4.719 QA/159 tài liệu/18 chủ đề, các cấu hình lexical/dense/hybrid, và headline metrics như NDCG@10 0,8840, token-F1 0,5560 cùng trade-off Hit@10. [Trang nhà xuất bản và abstract](https://ctujs.ctu.edu.vn/index.php/ctujs/article/view/3152).

Trong audit này, endpoint PDF của nhà xuất bản chỉ trả một trang không có nội dung trích xuất được. Vì vậy chưa xác nhận được chi tiết split, qrels, các tham số SACR, độ bất định, hoặc phương pháp đo trade-off. Số liệu vẫn là claim từ abstract; ViCH-QA tiếp tục link-only vì chưa xác minh quyền/license riêng của dataset.

## 5. Trạng thái, rủi ro và bước tiếp

- AC-L01: giảm một phần cho JORIT vì đã đọc các phần phương pháp/kết quả chính; chưa hoàn tất cho CTU và các thành phần RAG còn lại.
- AC-D10/AC-D11 không đổi, chưa tick. Summary trong v2 vẫn là AI-assisted draft; report audit không thay thế người duyệt.
- RV-07 giảm một phần: có phân tích sâu thêm một nghiên cứu ứng dụng, nhưng vẫn thiếu phương pháp độc lập/tái lập và độ sâu chunking/embedding/vector store/reranking/evaluation. Reviewer M13 round 1 còn chỉ ra nguy cơ gold Recall@5 bị giới hạn theo tài liệu đã truy xuất và cách định nghĩa Recall@5 chưa nhất quán; report đã bổ sung giới hạn này, không kết luận metric sai.
- RV-09/RV-10 còn mở; RV-08 không đổi.
- Bước tiếp theo: tìm đường truy cập text đầy đủ CTU (hoặc người dùng cung cấp PDF); người thật rà thuật ngữ/bản dịch và summary; nếu muốn dùng ViCH-QA thì kiểm tra điều kiện truy cập/license riêng trước. Chưa mở benchmark.

## 6. Nguồn chính

- [JORIT full article, DOI 10.56578/jorit050108, CC BY 4.0](https://library.acadlore.com/JORIT/2026/5/1/JORIT_05.01_08.pdf)
- [CTU article and abstract, DOI 10.22144/ctujoisd.2026.056, CC BY-NC 4.0](https://ctujs.ctu.edu.vn/index.php/ctujs/article/view/3152)
- [ViHERMES dataset card and access terms](https://huggingface.co/datasets/ura-hcmut/ViHERMES)
