# Tìm hiểu RAG: kế hoạch nghiên cứu và thực nghiệm

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans để triển khai từng gói công việc sau khi người dùng duyệt. Steps use checkbox (- [ ]) syntax for tracking.

**Goal:** Giải thích, cài đặt và đánh giá định lượng từng giai đoạn của Retrieval Augmented Generation trên tài liệu tiếng Việt, tạo báo cáo nghiên cứu có bằng chứng và bộ thực nghiệm console tái lập được.

**Architecture:** Python console với các thành phần chuyển đổi tài liệu, chunking, embedding, lưu trữ, retrieval, reranking, context assembly, generation và evaluation có thể thay thế độc lập. Giữ provenance từ câu trả lời về chunk, block, trang/vùng trong bản gốc. Mỗi lần chạy lưu manifest dữ liệu, cấu hình, phiên bản, dự đoán và số đo.

**Tech Stack:** Python >=3.11; thư viện chuẩn cho lõi dữ liệu/CLI; chọn thư viện chuyên dụng theo từng gói nghiên cứu sau khi kiểm tra môi trường. Không khóa toàn bộ công nghệ từ đầu.

**Spec:** Yêu cầu gốc trong mục 1 của kế hoạch này; bối cảnh hiện có: ../../study-method.md và ../../data-contract.md.

## Global Constraints

- Tên đề tài: “Tìm hiểu Retrieval Augmented Generation (RAG)”.
- Sản phẩm nghiên cứu chạy console; UI ứng dụng cũ không thuộc phạm vi thực hiện.
- Nghiên cứu phải có giải thích nguyên lý, ưu nhược điểm, điều kiện sử dụng và thực nghiệm so sánh.
- Không điền kết quả giả hoặc tuyên bố model tốt nhất khi chưa đo.
- Tinh chỉnh trên development; chỉ mở test cuối khi cấu hình và rubric đã khóa.
- Model embedding, LLM và dịch vụ có phí chỉ được chạy với cấu hình/ngân sách đã xác định; cache kết quả có thể tái sử dụng.
- Nêu rõ phần tự cài đặt, phần gọi thư viện, phần gọi pretrained model và giới hạn hiểu biết/cài đặt.
- Đây là master plan nghiên cứu; mỗi gói nhiều thành phần cần thiết kế và kế hoạch triển khai riêng trước khi code.

## Review Focus

1. PDF nhiều cột và scan: phát hiện sai thứ tự đọc, thiếu chữ; không âm thầm chấp nhận đầu ra rỗng.
2. Nhãn bằng chứng: không phụ thuộc chunking hoặc mất liên kết khi đổi parser.
3. Tiếng Việt: dấu, Unicode, từ nhiều âm tiết, tên riêng và câu hỏi không dấu.
4. So sánh lệch điều kiện: tokenizer/truncation, context budget, số candidate và dữ liệu phải được ghi rõ.
5. Thiếu bằng chứng: phân biệt không truy xuất được với không có câu trả lời trong corpus; kiểm tra trích dẫn thực sự hỗ trợ câu trả lời.

---

## 1. Chuyển nhận xét của thầy thành yêu cầu

| Nhận xét | Nội dung bắt buộc | Bằng chứng hoàn thành |
| --- | --- | --- |
| Tìm hiểu RAG, không gắn tên với hệ thống nghiệp vụ | Nguyên lý, kiến trúc, taxonomy, giới hạn | Chương tổng quan và câu hỏi nghiên cứu |
| Document Class/Chunk tổ chức thế nào | Schema, quan hệ, version, provenance | Sơ đồ dữ liệu, JSON mẫu, demo truy ngược |
| Tài liệu chuyển đổi và hình ảnh | Parser, OCR, bố cục, bảng, hình và lỗi | Bộ mẫu có bản chuẩn, kết quả đo chuyển đổi |
| Chunking cần so sánh bằng số | Nhiều phương pháp và tham số | Bảng metric, đồ thị, phân tích trường hợp |
| Embedding nào hợp tiếng Việt | So model đa ngôn ngữ và tiếng Việt | Benchmark trên cùng corpus/câu hỏi |
| Vector store, retrieval, reranker | Tách vai trò từng lớp và đánh giá | Thí nghiệm kiểm soát biến, latency/memory |
| Độ chính xác RAG | Đánh giá từng bước và toàn luồng | Ground truth, rubric, kết quả và phân tích lỗi |
| Console, hiểu từng phần | Thành phần nhỏ, quan sát được | CLI tái lập, giải thích được mỗi đầu ra |

Mỗi nội dung viết theo mẫu: **vấn đề → nguyên lý/thuật toán → phương án → giả thuyết → thiết kế thí nghiệm → kết quả → phân tích lỗi → khi nào nên dùng → giới hạn**.

## 2. Câu hỏi nghiên cứu

- RQ1: Sai sót chuyển đổi văn bản, scan, bảng và hình ảnh ảnh hưởng retrieval thế nào?
- RQ2: Kích thước, overlap và ranh giới chunk ảnh hưởng độ phủ bằng chứng và chất lượng retrieval thế nào?
- RQ3: Các embedding khác nhau hoạt động thế nào với diễn đạt tiếng Việt, tên riêng, mã số và không dấu?
- RQ4: BM25, dense và hybrid bổ sung nhau ra sao theo từng loại câu hỏi?
- RQ5: Tìm kiếm gần đúng và vector store đánh đổi chất lượng, độ trễ, bộ nhớ và khả năng cập nhật ra sao?
- RQ6: Reranker cải thiện thứ hạng bao nhiêu và có đáng chi phí tăng thêm không?
- RQ7: RAG giảm lỗi trả lời so với LLM không có tài liệu đến đâu? Khi nào vẫn bịa hoặc dẫn sai nguồn?

Không đặt mục tiêu sáng tạo thuật toán mới. Đóng góp dự kiến là khảo sát có hệ thống, bộ dữ liệu có nhãn, cài đặt minh bạch và bằng chứng thực nghiệm tiếng Việt.

## 3. Phạm vi dữ liệu và tính công bằng

### Corpus đề xuất

Khởi đầu pilot với 10–15 tài liệu và 40 câu hỏi. Sau khi schema ổn, mở rộng khoảng 40–60 tài liệu, 180–240 câu hỏi; đây là quy mô đề xuất, điều chỉnh theo thời hạn và thời gian gán nhãn.

Dùng một miền nhất quán, ví dụ hướng dẫn/quy định công khai tiếng Việt, chỉ làm dữ liệu thử. Gồm PDF có chữ, PDF scan, DOCX và tài liệu có bảng/hình. Lập manifest: ID, URL/nguồn, quyền sử dụng, checksum, phiên bản, loại nội dung và parser.

Nhóm câu hỏi: tra cứu trực tiếp, diễn đạt lại, tên/mã chính xác, tổng hợp nhiều đoạn, đọc bảng, hình/scan, và ngoài phạm vi. Gắn nhãn loại câu hỏi, độ khó, answerability, đáp án và bằng chứng.

### Ground truth và tách tập

- Bằng chứng chính lưu theo phiên bản tài liệu + trang/vùng hoặc text span ổn định trong bản chuẩn được người kiểm tra xác nhận. Block ID là liên kết bổ sung theo phiên bản converter, không phải neo duy nhất khi so parser.
- Gắn nhãn các tập bằng chứng thay thế và câu hỏi cần nhiều bằng chứng; không coi truy xuất một đoạn trong câu hỏi nhiều đoạn là thành công đầy đủ.
- Chia dev/test trước khi tối ưu, gợi ý 60/40 theo nhóm câu hỏi. Đưa câu gần trùng/paraphrase cùng nhóm vào cùng split.
- Nếu nghiên cứu tổng quát sang tài liệu mới, giữ riêng một nhóm tài liệu/câu hỏi chưa dùng để tinh chỉnh. Tài liệu test vẫn phải được index khi hỏi; đáp án và điểm test không dùng chọn cấu hình.
- Lấy ít nhất 20% câu hỏi cho người thứ hai kiểm tra độc lập nếu có thể; ghi bất đồng và cách phân xử. Nếu chỉ một người, ghi rõ hạn chế và kiểm tra lại sau một khoảng thời gian.
- Nhãn từ LLM chỉ là bản nháp, phải được người kiểm tra.

## 4. Phân chia phần mềm và artifact

| Đường dẫn dự kiến | Trách nhiệm |
| --- | --- |
| rag_study/models.py | Document, Block, Chunk và vị trí nguồn |
| rag_study/ingest.py, converters/ | Adapter chuyển đổi từng định dạng |
| rag_study/chunking.py, chunkers/ | Baseline và các chiến lược chia |
| rag_study/embeddings/ | Encode query/document, tokenizer và model manifest |
| rag_study/stores/ | Lưu vector/metadata, truy vấn, cập nhật/xóa |
| rag_study/retrieval/ | BM25, dense, hybrid, fusion |
| rag_study/reranking/ | Cross-encoder và đối chiếu không rerank |
| rag_study/generation/ | Chọn ngữ cảnh, prompt, LLM, citation |
| rag_study/evaluation.py, metrics/ | Kiểm tra nhãn, tính metric và tổng hợp |
| rag_study/experiments/ | Chạy cấu hình, cache, lưu artifact |
| data/manifests/, data/evaluation/ | Nguồn, phiên bản và câu hỏi có nhãn |
| configs/experiments/ | Cấu hình từng phép so sánh |
| runs/<run-id>/ | Manifest, dự đoán, metric, log lỗi |
| report/ | Các chương, hình, bảng và phiên bản báo cáo |
| reference/ | Tài liệu tham khảo và ghi chú đọc |
| tests/ | Kiểm tra dữ liệu, thuật toán và integration |

Các thư mục tương lai chỉ tạo khi cần. Mã hiện tại là scaffold chưa chạy xác nhận; gói 0 phải giải quyết môi trường trước.

## 5. Các gói công việc theo thứ tự

### Gói 0 — Môi trường và baseline hiện có

**Đầu ra:** môi trường chạy được và danh sách giới hạn của scaffold.
- [ ] Xác định Python thật trên máy; phân biệt Windows app alias và interpreter cài đặt.
- [ ] Tạo virtual environment, xác nhận lệnh CLI và cài đặt từ repo.
- [ ] Rà parser Markdown/TXT, cấu trúc heading, bảng, danh sách, Unicode và nội dung rỗng.
- [ ] Kiểm tra chunk không mất nội dung; vị trí nguồn chỉ đúng phần chunk lấy, heading không bị mất khỏi nội dung có thể truy xuất.
- [ ] Kiểm tra overlap có tiến triển và không tạo vòng lặp; ghi khác biệt giữa whitespace unit và model token.
- [ ] Validator từ chối tập câu hỏi rỗng, corpus không tồn tại, ID trùng, quote sai và answerability không nhất quán.
- [ ] Lưu ví dụ chạy inspect/convert/chunk/validate-eval và báo trạng thái thực tế.

**Kiểm tra dự kiến:** tests/test_ingest.py, tests/test_chunking.py, tests/test_evaluation.py; chạy python -m pytest và các lệnh README sau khi hoàn thiện môi trường. Chưa có kết quả pass được xác nhận.

### Gói 1 — Tổng quan và đề cương lý thuyết

**Đầu ra:** report/01-overview.md và reference/reading-matrix.csv.
- [ ] Giải thích mô hình RAG: offline indexing và online query, vai trò retriever/generator.
- [ ] So RAG với tìm kiếm thuần, long-context, fine-tuning; nêu khi nào chọn từng cách.
- [ ] Đọc bài gốc RAG, BM25, dense retrieval, HNSW, reranking, metric và tài liệu model.
- [ ] Lập bảng mỗi nguồn: vấn đề, phương pháp, dữ liệu, kết quả gốc, giới hạn và phần áp dụng.
- [ ] Chốt RQ, phạm vi và giả thuyết có thể kiểm chứng.

**Cổng hoàn thành:** giải thích được pipeline bằng lời và chỉ ra mỗi thành phần giải quyết lỗi gì.

### Gói 2 — Document/Block/Chunk và corpus chuẩn

**Đầu ra:** schema versioned, manifest, pilot 40 câu hỏi và sơ đồ quan hệ.
- [ ] Document giữ nguồn, checksum/version, định dạng và converter version.
- [ ] Block giữ loại, trang, bbox/text span, thứ tự đọc, heading và liên kết ảnh/bảng.
- [ ] Chunk giữ span nguồn chính xác, parent/child nếu dùng, tham số chia và tokenizer.
- [ ] Vector record gắn chunk ID + model revision + dimension + normalization.
- [ ] Tách bằng chứng gốc khỏi cách chunk; kiểm tra đổi chunking không làm hỏng ground truth.
- [ ] Tạo pilot, kiểm tra quote và khóa split trước khi chạy so sánh.

**Cổng hoàn thành:** từ một câu hỏi lần về được bằng chứng gốc mà không phụ thuộc thuật toán chia chunk.

### Gói 3 — Chuyển đổi tài liệu, bảng và hình

**Đầu ra:** report/02-document-processing.md, bộ mẫu chuẩn và conversion-results.csv.
- [ ] PDF chữ: so parser trích chữ đơn giản với parser giữ bố cục trên cùng trang.
- [ ] Scan: so một cấu hình OCR cơ sở với cấu hình có tiền xử lý hoặc OCR thứ hai.
- [ ] DOCX: giữ heading, paragraph và bảng; ghi rõ nội dung không hỗ trợ.
- [ ] Bảng: so văn bản phẳng với biểu diễn có tên cột và quan hệ hàng.
- [ ] Hình: so text-only, text+OCR, text+OCR+mô tả hình bằng VLM trên tập con phù hợp.
- [ ] Giữ ảnh gốc, caption và provenance; kiểm tra mô tả hình không bịa số liệu/quan hệ.
- [ ] Dùng khoảng 20–30 trang đã chép/kiểm tra chuẩn, bao gồm nhiều cột, dấu tiếng Việt và bảng.
- [ ] Đo CER/WER cho chữ; độ đúng cell cho bảng; chấm các fact/quan hệ hình bằng rubric; đo retrieval theo nhóm tài liệu.

**Cổng hoàn thành:** có ví dụ lỗi trước/sau và chứng minh chuyển đổi ảnh hưởng câu hỏi nào. Nếu chưa có VLM, đánh dấu phần đó chưa hoàn thành thay vì coi OCR là hiểu hình.

### Gói 4 — Chunking chuyên sâu

**Đầu ra:** report/03-chunking.md, bảng/đồ thị dev và phân tích lỗi.
- [ ] Mô tả và cài baseline fixed-token, recursive đoạn/câu, structure-aware; thêm semantic như một đối chứng nâng cao.
- [ ] Thử 256/512 token, overlap 0/15% với một tokenizer đo chung; 1024 chỉ khi model hỗ trợ hoặc có chính sách chia tiếp rõ ràng.
- [ ] Với semantic, ghi model tạo ranh giới, ngưỡng và chi phí tiền xử lý.
- [ ] Cố định embedding/retriever; giữ context budget để tránh ưu ái chunk dài.
- [ ] Đo evidence coverage, Recall@5/10, MRR@10, nDCG@10, số chunk, độ trễ và phần dữ liệu trùng.
- [ ] Đọc trường hợp cắt ngang ý, mất heading, tách bảng, lặp overlap và chunk chứa nhiều chủ đề.
- [ ] Chọn tối đa hai cấu hình tốt trên dev để dùng tiếp.

**Cổng hoàn thành:** trả lời “khi nào dùng cách nào” bằng số đo và ví dụ, không chỉ mô tả thuật toán.

### Gói 5 — Embedding tiếng Việt

**Đầu ra:** report/04-embedding.md và benchmark theo nhóm câu hỏi.
- [ ] So ba ứng viên ban đầu: multilingual-e5-base, BGE-M3, một model chuyên tiếng Việt có model card rõ ràng.
- [ ] Kiểm tra revision, giấy phép, phần cứng, tokenizer, query/document prefix, normalization và truncation trước khi chọn.
- [ ] Dùng cùng nội dung chunk trong giới hạn chung khi so model; thử giới hạn riêng của model ở thí nghiệm khác có nhãn rõ.
- [ ] Index riêng theo model; không so khoảng cách thô giữa hai model khác nhau.
- [ ] Đo Recall@k/MRR/nDCG, tốc độ encode, RAM/VRAM, kích thước vector/index.
- [ ] Tách kết quả câu tiếng Việt có dấu, không dấu, tên/mã, diễn đạt lại và tổng hợp.
- [ ] Phân tích model nhỏ có thể đủ khi nào; không lấy benchmark STS thay cho benchmark retrieval.

**Cổng hoàn thành:** kết luận chỉ trong phạm vi dữ liệu/phần cứng đã thử.

### Gói 6 — Vector store và thuật toán chỉ mục

**Đầu ra:** report/05-vector-store.md.
- [ ] Phân biệt storage engine, index, distance metric và metadata filter.
- [ ] Dùng exact search làm mốc; so Flat với HNSW trên cùng vector/metric.
- [ ] So FAISS kèm metadata lưu riêng với một vector database có lọc/cập nhật, chẳng hạn Qdrant; khóa lựa chọn trong kế hoạch con.
- [ ] Đo ANN recall so với top-k exact, tách khỏi relevance recall trên câu hỏi.
- [ ] Đo index time, truy vấn p50/p95, RAM, dung lượng, cập nhật/xóa và filter selectivity.
- [ ] Nếu corpus nhỏ không cho thấy lợi ích ANN, báo đúng kết quả; có thể tạo benchmark quy mô riêng bằng vector từ tài liệu thật bổ sung, không trộn với benchmark QA.

**Cổng hoàn thành:** giải thích được vì sao index nhanh hơn có thể giảm recall và khi nào không cần ANN.

### Gói 7 — Retrieval và re-ranking

**Đầu ra:** report/06-retrieval-reranking.md.
- [ ] Hiểu và cài phần tính điểm BM25, cosine similarity, RRF ở mức giáo dục; đối chiếu thư viện trên tập ví dụ nhỏ.
- [ ] So BM25, dense, hybrid RRF trên cùng corpus và query.
- [ ] Giữ candidate pool cố định khi so không rerank với cross-encoder đa ngôn ngữ.
- [ ] Thử candidate pool 20/50 trên dev; đo Recall@20/50 trước rerank và nDCG/MRR@10 sau rerank.
- [ ] Báo latency bổ sung và nhóm câu hỏi được/mất lợi.
- [ ] Với câu cần nhiều nguồn, đo tỷ lệ đủ toàn bộ bằng chứng và tránh các chunk lặp lấn hết context.

**Cổng hoàn thành:** tách lỗi không lấy được candidate đúng khỏi lỗi xếp sai candidate đúng.

### Gói 8 — Generation và đánh giá toàn hệ thống

**Đầu ra:** report/07-end-to-end-evaluation.md, rubric và demo console.
- [ ] Lắp pipeline cuối: retrieve → rerank → deduplicate/chọn context → prompt → answer/citations.
- [ ] Cố định một LLM, prompt, decoding và context budget.
- [ ] So LLM không RAG, baseline RAG, cấu hình RAG chọn trên dev và oracle context từ bằng chứng chuẩn.
- [ ] Dùng oracle để phân biệt giới hạn retrieval với giới hạn generation.
- [ ] Chấm correctness/completeness theo rubric 0/1/2, faithfulness theo mệnh đề có hỗ trợ, citation precision và evidence coverage.
- [ ] Chấm riêng từ chối đúng trên câu không trả lời được và từ chối sai trên câu trả lời được; không dùng độ chính xác tổng che mất hai nhóm.
- [ ] Có thể dùng Ragas/LLM judge hỗ trợ; ghi model/prompt và kiểm tra độ đồng thuận trên mẫu thủ công.
- [ ] Chạy test cuối sau khi khóa cấu hình; lưu dự đoán và lỗi theo từng câu.

**Cổng hoàn thành:** console trình diễn cả câu đúng, câu sai, câu thiếu bằng chứng và khả năng truy ngược nguồn.

### Gói 9 — Tổng hợp nghiên cứu và bảo vệ

**Đầu ra:** báo cáo hoàn chỉnh, bảng kết quả thật, hướng dẫn tái lập.
- [ ] Mỗi RQ có kết luận gắn với một bảng/đồ thị và ví dụ.
- [ ] Báo macro trung bình trên câu hỏi, số mẫu mỗi nhóm và khoảng tin cậy bootstrap theo câu hỏi; so cặp cấu hình trên cùng câu hỏi.
- [ ] Đo latency sau warm-up với lặp lại; ghi phần cứng, cache hit/miss và phân biệt local/API.
- [ ] Ablation cuối: bỏ reranker, bỏ hybrid, đổi chunking; không quét toàn bộ tích Descartes.
- [ ] Nêu tương tác giữa chunking/embedding/retrieval; kết quả tối ưu theo từng bước không đảm bảo tối ưu toàn cục.
- [ ] Nêu giới hạn corpus, nhãn, số lần chạy, judge và khả năng khái quát.
- [ ] Đóng gói config, manifest và lệnh để chạy lại bảng kết quả.
- [ ] Chuẩn bị giải thích một query từ file gốc tới câu trả lời và chỉ ra nguyên nhân thất bại.

## 6. Định nghĩa metric để tránh chấm sai

- Evidence Recall@k: tỷ lệ đơn vị bằng chứng chuẩn được phủ bởi top-k; neo bằng span/region, không đếm mọi chunk chạm cùng block là bằng chứng đầy đủ.
- All-evidence success@k: tỷ lệ câu hỏi đủ một tập bằng chứng hợp lệ hoàn chỉnh; cần cho multi-hop/multi-source.
- MRR@k: nghịch đảo thứ hạng kết quả liên quan đầu tiên; không phản ánh đủ nhiều bằng chứng.
- nDCG@k: dùng nhãn relevance theo mức 0/1/2 nếu có; khai báo rõ cách gán. Khử lặp/chấm theo đơn vị nguồn để nhiều chunk overlap không được thưởng nhiều lần.
- ANN recall@k: độ giao giữa top-k approximate và exact, không phải độ đúng câu trả lời.
- CER/WER: số phép sửa ký tự/từ trên độ dài bản chuẩn; khóa cách normalize Unicode và tokenize trước khi đo.
- Latency: tách encode query, search, rerank, generation; ghi cả tổng và p50/p95.
- Không có một con số duy nhất đại diện toàn bộ “độ chính xác RAG”.

## 7. Dự toán tiến độ và chi phí

Lịch tham khảo 8 tuần, cần điều chỉnh khi biết hạn nộp và thiết bị:
| Tuần | Nội dung chính | Artifact phải có |
| --- | --- | --- |
| 1 | Gói 0–2, tổng quan và pilot | CLI baseline, schema, pilot có nhãn |
| 2 | Chuyển đổi/OCR/bảng/hình | Corpus chuẩn và bảng lỗi |
| 3 | Chunking | Bảng so sánh và chương chunking |
| 4 | Embedding | Benchmark tiếng Việt |
| 5 | Vector store và retrieval | Exact/ANN, BM25/dense/hybrid |
| 6 | Reranker và ghép RAG | Kết quả trước/sau rerank |
| 7 | End-to-end, khóa test | Kết quả test và phân tích lỗi |
| 8 | Tổng hợp, ablation và bảo vệ | Báo cáo, config, demo tái lập |

Viết báo cáo ngay sau mỗi gói, không dồn cuối kỳ. Nếu thời hạn ngắn, giảm số tài liệu/cấu hình hoặc độ sâu VLM, ghi giới hạn; vẫn giữ đo chuyển đổi, chunking, embedding, retrieval và câu trả lời.

Ưu tiên embedding/retrieval chạy local, cache conversion/vector theo checksum và revision. Chỉ sinh/chấm câu trả lời cho vài cấu hình đã chọn. Trước khi gọi API, ước tính số lượt = số câu × số cấu hình × số lần lặp; tính token từ mẫu pilot rồi mới duyệt ngân sách. Không ước chi phí bằng tiền khi chưa biết provider/model.

## 8. Hình thức báo cáo

1. Mở đầu: mục tiêu, phạm vi, RQ.
2. Cơ sở RAG và thiết kế phương pháp đánh giá.
3. Document model, chuyển đổi/OCR/bảng/hình.
4. Chunking và embedding.
5. Vector store, retrieval, reranking.
6. Sinh câu trả lời và thực nghiệm toàn pipeline.
7. Kết luận theo RQ, giới hạn và hướng tiếp theo.
8. Phụ lục: schema, cấu hình, nhãn, lệnh tái lập.

Mỗi phần kỹ thuật có cả lý thuyết lẫn thí nghiệm. Phần cài đặt dùng thư viện phải giải thích input/output và thuật toán bên trong ở mức phù hợp; không cần tự huấn luyện embedding/LLM hay viết lại OCR engine.

## 9. Nguồn khởi đầu

Chỉ dùng bài gốc, model card và tài liệu chính thức khi khẳng định kỹ thuật; ghi phiên bản/ngày truy cập khi đọc chi tiết.
- RAG: https://arxiv.org/abs/2005.11401
- BGE-M3: https://huggingface.co/BAAI/bge-m3
- Multilingual E5: https://huggingface.co/intfloat/multilingual-e5-base
- Vietnamese embedding: https://huggingface.co/dangvantuan/vietnamese-embedding
- Docling: https://arxiv.org/abs/2408.09869
- FAISS indexes: https://github.com/facebookresearch/faiss/wiki/Faiss-indexes
- Haystack evaluation: https://docs.haystack.deepset.ai/docs/evaluation
- Ragas metrics: https://docs.ragas.io/en/latest/concepts/metrics/available_metrics/

## 10. Tự rà soát kế hoạch

- Đã có gói cho mọi nhận xét của thầy: Document/Chunk, chuyển đổi/hình, chunking, embedding tiếng Việt, vector store, retrieval, reranker và evaluation.
- Tách ground truth gốc khỏi parser/chunker; phân biệt ANN recall, retrieval relevance và chất lượng generation.
- Lịch và quy mô đều là đề xuất, không phải kết quả hay cam kết thời hạn.
- Gói 0 là bước triển khai tiếp theo; các gói sau cần kế hoạch con và lựa chọn thư viện phù hợp máy thực tế.
- Chưa thực hiện benchmark, chưa kết luận model tối ưu.
## Bổ sung sau review 15/11/2026

Áp dụng [tiêu chí nghiệm thu version 1](../../TIEU_CHI_NGHIEM_THU.md) cho các gói tiếp theo. Master plan là thứ tự nghiên cứu; AC là điều kiện chứng minh hoàn thành.

Trước benchmark chính thức: xử lý code/version traceability, readiness gate và nhãn đã duyệt; trước so chunking: nối Chunk vào runner và thống nhất source ranges/metric separator. Lý thuyết và bảng đọc nguồn phải tiến triển cùng code.

Xem [review tổng kết](../../../report/2026-11-15-review-tong-ket.md). Không đánh dấu các finding đã đóng khi mới ghi kế hoạch.