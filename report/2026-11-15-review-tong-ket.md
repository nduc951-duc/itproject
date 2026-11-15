# Review tổng kết — 15/11/2026

**Kết luận:** repo đã có nền console và bộ đo retrieval sơ bộ hoạt động. Chưa đủ điều kiện nghiệm thu nghiên cứu theo toàn bộ nhận xét của thầy; chưa phải hệ thống RAG đầy đủ.

Review thực hiện trực tiếp, tuần tự theo yêu cầu của người dùng. Đây không phải đánh giá độc lập bởi một reviewer khác. Không sửa thuật toán hoặc tự duyệt nhãn trong lần review này.

## 1. Bằng chứng đã kiểm tra lại

- Chạy toàn suite: 75 tests, OK.
- 10 TXT và 10 raw snapshot: checksum khớp manifest, 0 lỗi.
- Có 40 câu nháp, 0 câu được người duyệt độc lập; 43 neo bằng chứng.
- Chạy lại cấu hình BM25 dev hiện có: cả 4 metric khớp kết quả đã lưu, sai số dưới 1e-12.
- Lượt replay chỉ có 24 dev; không chấm test hoặc chọn cấu hình theo điểm test.
- Git chưa có commit nào, toàn bộ file dự án vẫn untracked.
- Đã lưu [probe tái hiện](reviews/2026-11-15/reproduce_findings.py) và [kết quả JSON](reviews/2026-11-15/review-evidence.json). Chạy probe bằng Python trong .venv tại root repo.
- Probe chỉ dùng fixture tổng hợp trong thư mục tạm, không chỉnh nhãn pilot.

**Ý nghĩa:** phần mềm chạy đúng những trường hợp đã kiểm tra. Không suy ra corpus đại diện, nhãn đúng nghĩa, model tốt hoặc luận văn đã đạt.

## 2. Kết quả theo yêu cầu thầy

| Yêu cầu | Đánh giá hiện tại | Phần thiếu |
| --- | --- | --- |
| Tên đề tài nghiên cứu RAG, console | Đúng hướng | Chưa có toàn pipeline |
| Hiểu sâu từng giai đoạn | Đã có bài học và schema nền | Lý thuyết còn mỏng; hai bài RAG/DPR mới ghi đọc abstract |
| Document/Chunk tổ chức rõ | Có Document/Block/Chunk, nguồn/hash, offset | Chưa có ánh xạ thống nhất từ normalized Block về artifact gốc |
| Chuyển đổi tài liệu và hình | Có Markdown/TXT và trích HTML đơn giản | Chưa có PDF/DOCX/OCR, bảng/hình thực nghiệm |
| Chunking, thuật toán, ưu nhược điểm, số đo | Có một baseline đơn vị khoảng trắng | Chưa so nhiều chiến lược; BM25 không dùng Chunk này |
| Embedding và tiếng Việt | Mới có danh sách ứng viên | Chưa cài/chạy/so model |
| Vector store và index | Chưa bắt đầu | Chưa có exact/ANN hay store benchmark |
| Retrieval/reranker | Có BM25 và source-aware metrics | Chưa có dense/hybrid/re-ranker |
| Đánh giá RAG | Có dev preview retrieval | Chưa có sinh câu trả lời, citation/faithfulness/refusal |
| Chứng minh hiểu biết | Có ghi chú và ví dụ lỗi | Cần notebook/bài giải thích, bảng thực nghiệm, tự trình bày nguyên lý |

Không chấm một tỷ lệ phần trăm hoàn thành tùy ý: các gói có khối lượng và điều kiện khác nhau.

## 3. Review tính năng hiện có

| Tính năng | Đã chứng minh | Giới hạn / nhận định |
| --- | --- | --- |
| CLI inspect/convert/chunk | Chạy với mẫu, có kiểm tra lỗi cơ bản | Đạt baseline Markdown/TXT, không phải bộ converter đầy đủ |
| Parser Markdown | Giữ heading/C#, code fence và hierarchy trong trường hợp đã test | Tập con Markdown, chưa tương thích đầy đủ CommonMark |
| Document/Block | Hash nguồn, ordinal, heading, dòng nguồn | ID Block không tự bao gồm converter version; cần dùng chung metadata version |
| Chunker | Giới hạn đơn vị, overlap, tiến triển, span trong Block | Đơn vị khoảng trắng; không có tokenizer model/context budget |
| Neo nguồn v2 | SHA-256 và khoảng ký tự chính xác trong TXT; AND/OR | Neo TXT dẫn xuất, không phải tọa độ HTML/PDF |
| Validator | Chặn quote/hash sai, trùng ID, group qua hai split, draft | Chỉ chấm cấu trúc/nguồn; không xác minh ý nghĩa hoặc danh tính người duyệt |
| Corpus builder | 10 revision nguồn, raw snapshot, attribution, offline rebuild | Chỉ phần mở đầu, lọc đoạn <40 ký tự, bỏ bảng/media/list; có thể bỏ thông tin |
| Frozen artifact | Không tự ghi đè nội dung khác | Không thay thế backup/Git; chưa có transaction/recovery toàn bộ build |
| BM25 | Công thức được test tính tay, Unicode normalization, tie-break | Quét toàn bộ paragraph, chưa có inverted index; chỉ phù hợp baseline nhỏ |
| Bộ metric | Không cộng trùng overlap; phân biệt đúng file/đủ neo | Strict character coverage, chưa có relevance qrels passage/nDCG |
| Runner | Dev preview rõ nhãn, chặn test draft, lưu config/hash/prediction | Thiếu fingerprint mã; cờ ready còn yếu; ghi nhiều file chưa có dấu hoàn tất atomic |
| Bài học và progress | Có bài 01–04 và nhật ký liên tục | Chưa thay được chương khảo sát chuyên sâu có nhiều nguồn gốc |
| Kiểm tra phần mềm | 75 tests đạt | Chưa chứng minh chạy clean checkout/Python 3.11; không coi số lượng tests là chất lượng học thuật |

## 4. Findings ưu tiên

P1: chặn nghiệm thu nghiên cứu hoặc chặn kết luận so sánh tiếp theo.
P2: cần xử lý trước chạy/đóng gói benchmark chính thức.
P3: lỗi nhỏ, vẫn cần vào backlog. Đây là ưu tiên công việc, không phải xếp hạng rủi ro bảo mật.

### RV-01 — P1 — Ground truth chưa được duyệt, corpus quá nhỏ để kết luận chung

Bằng chứng: 40/40 draft, 10 bản trích mở đầu, 19.365 byte; report/pilot-v1-data-audit.json và data/manifests/pilot-v1.json.

Ảnh hưởng: số dev hiện chỉ kiểm tra đường đi; không được trình bày là accuracy RAG hoặc chứng minh phương pháp tốt cho tiếng Việt.

Xử lý: duyệt và cải thiện câu hỏi; ghi các bằng chứng thay thế; kiểm tra câu ngoài phạm vi trên toàn corpus; mở rộng tài liệu có cấu trúc/scan/hình trước khi kết luận các nhóm tương ứng. Mục tiêu pilot không cần corpus lớn bằng corpus nghiên cứu chính.

Đóng khi: AC-D01–D06 đạt, các giới hạn đại diện được báo cáo.

### RV-02 — P1 — Chưa có checkpoint Git và nhận diện phiên bản mã của run

Bằng chứng: git rev-parse --verify HEAD thất bại; Git status toàn file untracked. Manifest run ở rag_study/retrieval_experiments.py:108 ghi dữ liệu/Python nhưng thiếu code hash/commit, trạng thái dirty và phiên bản dependency.

Ảnh hưởng: đang replay được bằng working tree hiện tại, nhưng sau khi code đổi khó chứng minh chính xác code nào tạo kết quả cũ. Runs còn bị ignore, bản lưu report mới có manifest/summary.

Xử lý: tạo checkpoint phiên bản có kiểm tra trước commit; fingerprint mã và môi trường; đóng gói predictions/config của các run được chọn cho báo cáo. Không push hoặc publish tự động.

Đóng khi: AC-R01–R05 đạt. Không được diễn giải “có hash dữ liệu” thành “tái lập toàn bộ nghiên cứu”.

### RV-03 — P1 trước so chunking — Chunker và retriever đang là hai luồng chưa tích hợp

Bằng chứng: chunk_document ở rag_study/chunking.py:20 tạo span trong Block; load_txt_corpus ở rag_study/retrieval_experiments.py:17 gọi paragraph_passages trực tiếp, không dùng đầu ra Chunk.

Ảnh hưởng: đổi max-units/overlap trong lệnh chunk hiện không thay index của evaluate-bm25. Không thể dùng runner hiện tại để kết luận về thuật toán Chunk đó.

Xử lý: thống nhất interface indexable passage + original-source ranges, adapter từ Chunk, version/cache key. Giữ baseline paragraph làm đối chứng riêng.

Đóng khi: AC-C01–C06 đạt, có integration test chứng minh cấu hình chunk đổi thực sự đổi index và số đo vẫn neo cùng ground truth.

### RV-04 — P2 — benchmark_ready không đủ làm cổng nghiệm thu

Bằng chứng tái hiện: fixture có 0 answerable, review metadata hợp lệ; run vẫn trả benchmark_ready=true, evidence_recall=null. Code rag_study/retrieval_experiments.py:99 gán ready từ not allow_draft.

Ảnh hưởng: người đọc có thể coi một run qua metadata gate là benchmark đủ chất lượng. Chưa ảnh hưởng preview đang lưu vì preview có ready=false.

Xử lý: tách review_gate_passed, data_integrity_passed, protocol_passed và acceptance_status; readiness nghiên cứu phải dựa nhiều cổng, không một cờ theo CLI. Giữ formal evaluation với các bài toán đặc biệt nhưng không tự chứng nhận corpus đạt tiêu chí đề tài.

Đóng khi: AC-G01 đạt và gate áp dụng đúng phạm vi retrieval theo AC-D02/AC-M01; fixture 0 answerable không thể tự được đánh dấu đủ benchmark retrieval chính. Không yêu cầu hoàn tất generator chỉ để sửa cờ của runner BM25.

### RV-05 — P2 trước thay chunker — Metric exact range và nhãn có thể đánh giá lệch ý nghĩa

Bằng chứng probe: quote "abc\n\ndef" trong [0,8), lấy đủ "abc" và "def" nhưng không lấy khoảng trắng [3,5) thì evidence_recall=0. Đây đúng theo định nghĩa hiện tại, không phải lỗi tính hợp khoảng.

Ảnh hưởng: nếu một neo vượt nhiều paragraph/chunk và bỏ mất separator, có thể bị chấm thiếu dù đủ chữ mang nghĩa. Ngược lại, lấy nguyên quote chưa chứng minh đáp án đúng nghĩa. Proxy source_document_rr cũng dễ bị gọi nhầm là passage MRR.

Xử lý: quy định neo bằng chứng tối thiểu/atomic; quyết định rõ chính sách separator/whitespace trước thí nghiệm; giữ bản đo strict và bản mới có tên/version riêng nếu thay. Bổ sung qrels nếu muốn passage MRR/nDCG.

Đóng khi: AC-M01–M06 đạt. Không nới metric sau khi xem điểm chỉ để làm đẹp kết quả.

### RV-06 — P3 — Ngày review chấp nhận định dạng ngoài hợp đồng

Bằng chứng probe: reviewed_at="20261115" được chấp nhận do date.fromisoformat tại rag_study/source_evidence.py:33, dù hợp đồng ghi YYYY-MM-DD.

Ảnh hưởng: dữ liệu metadata không đồng nhất khi xuất/đọc chéo. Không làm sai các quote pilot hiện tại.

Xử lý: kiểm tra định dạng chính xác và ngày hợp lệ, có regression tests trước sửa.

Đóng khi: AC-D07 đạt.

### RV-07 — P1 đối với mục tiêu học thuật — Phần tìm hiểu lý thuyết chưa tương xứng phần code

Bằng chứng: reference/reading-matrix.csv chỉ có ba dòng; RAG/DPR mới ghi kiểm tra abstract. report/01-overview.md còn là bản nháp ngắn.

Ảnh hưởng: có nguy cơ lặp lại nhận xét của thầy: app chạy nhưng chưa giải thích sâu các lựa chọn.

Xử lý: đọc nguồn gốc theo từng RQ, viết nguyên lý/điều kiện/ưu nhược điểm trước thí nghiệm; kết hợp cài đặt với bài giải thích và ví dụ tính tay. Wikipedia là corpus dữ liệu, không phải nguồn chính để bảo vệ thuật toán.

Đóng khi: AC-L01–L04 đạt cho từng giai đoạn được đưa vào báo cáo.

## 5. Sổ rủi ro

Khả năng dưới đây là nhận định định tính, không phải xác suất đo được.

| Rủi ro | Khả năng / tác động | Dấu hiệu cần theo dõi | Cách giảm |
| --- | --- | --- | --- |
| Dùng draft score làm kết luận | Cao / cao | Báo cáo gọi 0.8864 là accuracy RAG | Tách preview/reviewed/accepted, cổng nhãn |
| Tiếp tục code mà phần lý thuyết mỏng | Cao / cao | Thêm model nhưng không trả lời được “vì sao” | Mỗi gói có reading note và bảng ưu nhược điểm |
| So sánh không công bằng | Cao khi mở rộng / cao | Khác tokenizer/truncation/context budget hoặc candidate pool | Khóa protocol, lưu config và ablation |
| Corpus dễ và quá hẹp | Cao / cao | Chỉ định nghĩa ngắn, ít truy vấn khó | Corpus nghiên cứu chính, nhóm scan/bảng/hình, báo điểm theo nhóm |
| Nhãn bỏ sót bằng chứng thay thế | Vừa–cao / cao | Trả lời có nguồn khác vẫn bị chấm sai | Duyệt độc lập, AND/OR, phân xử bất đồng |
| Rò rỉ test khi tuning | Vừa / cao | Mở test nhiều lần để chọn tham số | Quy trình khóa test, ghi run/split, không tự động chọn từ test |
| Mất truy nguồn khi đổi converter | Vừa / cao | Block offset bị dùng như offset file/PDF | Source ranges có version và mapping rõ |
| Không tái lập được sau thay mã | Hiện hữu / cao | Không commit/fingerprint/dependency snapshot | Checkpoint, code hash, đóng gói run được báo cáo |
| Ảnh/bảng/OCR làm mất ý | Chưa đo / cao | Có chữ nhưng sai cột/đơn vị/quan hệ | Bản chuẩn trang/cell/fact, CER/WER và câu hỏi downstream |
| Chi phí/thời gian model tăng | Chưa đo / vừa–cao | Quét mọi tổ hợp hoặc gọi LLM lặp | Pilot đo thời gian/token, cache, ngân sách trước lượt lớn |
| Lệ thuộc môi trường cá nhân | Vừa / vừa | Chỉ chạy trong .venv có sẵn | Clean setup trên version Python đã công bố |
| Build/run dở dang | Vừa / vừa | Có manifest nhưng thiếu predictions/summary | Dấu completed, ghi tạm/đổi tên, recovery và test interruption |

## 6. Việc nên làm tiếp theo

1. Chốt tiêu chí nghiệm thu trong docs/TIEU_CHI_NGHIEM_THU.md làm hợp đồng theo dõi.
2. Khắc phục traceability/checkpoint và cổng readiness trước benchmark chính thức.
3. Duyệt pilot và viết sâu lý thuyết đồng thời; không tăng quy mô model để thay việc này.
4. Nối Chunk → passage có original-source spans; kiểm tra bằng một thí nghiệm nhỏ.
5. Chỉ sau đó so chunking/embedding với protocol cố định; giữ test cho đánh giá cuối.
6. Phát triển converter/OCR/bảng/hình như gói nghiên cứu riêng có bản chuẩn.

Review này ghi nhận phát hiện và bổ sung tiêu chí. Các RV còn mở chưa được coi là đã sửa.