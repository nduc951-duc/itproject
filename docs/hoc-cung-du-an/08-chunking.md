# Bài 08 — Chunking: chọn ranh giới bằng lý do và số đo

**Cập nhật:** 17/11/2026 — PASS WITH OPEN ITEMS qua 2 vòng Reviewer. Đây là tổng hợp tài liệu và thiết kế phép đo; chưa có benchmark nội bộ.

## Mục tiêu bài

Sau bài này cần giải thích được: chunking giải quyết điều gì; vì sao không có một kích thước tối ưu cho mọi corpus; thuật toán nào phù hợp với văn bản có cấu trúc; overlap giúp gì và tốn gì; một phép so sánh công bằng cần khóa những gì.

## 1. Chunk là đơn vị để tìm, không phải đơn vị tài liệu

Document giữ nguồn và provenance. Block giữ cấu trúc đọc được như heading, paragraph, bảng, list. Chunk là vùng được lập chỉ mục và đưa vào retrieval. Chunk cần mang lại được `document_id`, `block_ids`, source ranges, đường dẫn heading, phiên bản converter/chunker và đơn vị đếm. Đổi chunker không được làm thay đổi bằng chứng gốc.

Một đoạn quá ngắn dễ làm mất chủ thể, điều kiện, phủ định hoặc tham chiếu “điều này”. Một đoạn quá dài trộn nhiều chủ đề, làm embedding kém tập trung và đưa nhiều token không liên quan vào context. Kích thước còn tương tác với embedding model, câu hỏi, cấu trúc tài liệu và ngân sách context.

## 2. Những họ thuật toán chính

| Họ | Cách chia | Điểm mạnh | Rủi ro/chi phí | Nên thử khi |
|---|---|---|---|---|
| Cửa sổ cố định (token/character) | Cắt mỗi L token/ký tự; có thể overlap O | Đơn giản, nhanh, dễ tái lập; baseline cần có | Cắt ngang câu/điều khoản/bảng; chunk lớn dễ nhiễu; overlap làm lặp dữ liệu | Corpus không có parser cấu trúc đáng tin, cần baseline kiểm soát |
| Câu/đoạn đóng gói (sentence/paragraph packing) | Tách theo ranh giới câu/đoạn, cộng tuần tự tới giới hạn L; đoạn dài thì fallback | Giữ câu trọn vẹn, chi phí thấp, ID/range dễ hiểu | Câu/đoạn dài bất thường cần fallback; parser tiếng Việt có thể nhầm dấu chấm viết tắt/số điều | Văn xuôi, hướng dẫn, bài học; khi muốn tự nhiên hơn fixed token |
| Đệ quy theo delimiter | Thử tách theo cấp ưu tiên: section/paragraph → newline → sentence → word/token | Giữ cấu trúc lớn trước, vẫn có giới hạn tối đa; linh hoạt theo định dạng | Kết quả phụ thuộc thứ tự delimiter, đơn vị tokenizer và quy tắc fallback; không tự hiểu ngữ nghĩa | Markdown, tài liệu có heading/đoạn ổn định; khi parser cấu trúc chỉ hỗ trợ một phần |
| Theo cấu trúc / hierarchical | Tách theo heading/điều/khoản/bảng; chunk con giữ metadata/ID của chunk cha | Bảo toàn phân cấp và ngữ cảnh; cho phép lấy đoạn con rồi mở rộng cha | Phức tạp schema/index và khử trùng; parent có thể vượt context; cần đo context budget sau khi mở rộng | Luật, tiêu chuẩn, sách hướng dẫn có quan hệ phần–điều–khoản rõ |
| Semantic breakpoint | Tách câu, embed từng câu; đặt ranh giới khi khoảng cách hai câu kề nhau vượt ngưỡng | Có thể giữ chủ đề cục bộ tốt hơn khi văn bản đổi chủ đề đột ngột | Tốn embedding lúc ingest, ngưỡng nhạy corpus/model; quyết định cục bộ; có thể sinh chunk 1 câu hoặc quá dài | Chỉ thử sau baseline khi topic shift là lỗi thường gặp và có số đo chứng minh |
| Semantic clustering | Embed câu rồi gom cụm theo similarity; có thể ghép câu xa nhau | Bắt quan hệ chủ đề toàn văn | Có thể phá thứ tự lập luận/điều kiện gần nhau; clustering nhạy tham số; chi phí và traceability cao | Khám phá chủ đề không tuần tự, không phải mặc định cho câu trả lời cần trích nguyên văn |
| Proposition / atomic claim | Tạo mệnh đề nhỏ, thường qua mô hình tách fact/claim | Truy hồi chính xác fact nhỏ, dễ gắn fact với bằng chứng | Có thể làm rơi điều kiện/phủ định/quan hệ giữa mệnh đề; chi phí LLM và kiểm chứng cao | Corpus factoid và có bước kiểm tra/ghép lại bằng chứng; cần thí nghiệm riêng |
| Late chunking | Vẫn có ranh giới chunk; embed cả văn bản dài tới encoder trước, sau đó pool token-vector theo từng chunk | Vector đoạn nhỏ vẫn có ngữ cảnh trước/sau | Đòi encoder xuất token vectors/context dài; nhiều bộ embedding API không hỗ trợ; không sửa mất cấu trúc hoặc ranh giới sai | Nghiên cứu riêng embedding khi model hỗ trợ; không coi là một splitter khác |

Độ phức tạp khái quát: cửa sổ/đệ quy/câu thường tuyến tính theo độ dài input nếu tokenizer/parser chạy tuyến tính; semantic cần thêm encode các câu; clustering có thể cần so cặp câu (bậc hai theo số câu với cách làm đầy đủ). Đây là mô tả mức thuật toán, không thay số thời gian đo trên model/hardware thực.

## 3. Overlap: trade-off có thể tính trước

Với cửa sổ dài L và overlap O, stride là `L − O`. Với tài liệu dài, số chunk xấp xỉ `N_tokens / (L − O)`, so với không overlap tăng gần `1 / (1 − O/L)`. Ví dụ overlap 20% làm tổng số chunk/payload xấp xỉ tăng 25%, trước khi tính chunk rìa. Điều này không đảm bảo Recall tốt hơn: lợi ích chỉ có khi bằng chứng hay bị cắt đúng ở ranh giới; còn không thì chi phí index, duplicate candidate và context lặp tăng.

Overlap chỉ là cơ chế giữ liên tục qua biên. Nó không thay thế source range, không tạo thêm bằng chứng độc lập, và metric phải gộp các range trùng trước khi chấm.

## 4. Bằng chứng định lượng từ nghiên cứu đã công bố

| Nghiên cứu / phép đo | Kết quả được báo cáo | Cách đọc đúng |
|---|---|---|
| Qu et al., NAACL Findings 2025 — evidence retrieval F1@5 | Fixed-size thắng 3/5 bộ trong bảng chính: ExpertQA 47.11% vs breakpoint 47.08% / clustering 46.87%; TechQA 28.98% vs 28.49% / 27.96%; Qasper 8.66% vs 8.16% / 8.50%. Breakpoint thắng ConditionalQA 19.83% vs fixed 18.23% (+1.60 điểm phần trăm); clustering thắng DelucionQA 43.36% vs 43.05% (+0.31 điểm). | Khác biệt nhỏ và phụ thuộc task. Bài ghi semantic không cải thiện nhất quán để bù chi phí; một số dữ liệu ghép tổng hợp có thể phóng đại topic shift. Đây là benchmark tiếng Anh với sentence segmentation; không suy thành kết quả tiếng Việt. |
| Bhat et al., 2025 preprint — fixed-size, Recall@1 theo kích thước, không overlap | Trên SQuAD*, Stella giảm từ 64-token R@1 0.6419 xuống 1024-token 0.3855. Trên TechQA*, Stella tăng từ 128-token 0.1650 lên 1024-token 0.6192. Họ dùng 2 embedding models và 5 kích thước (64/128/256/512/1024). | Cùng thay chunk size có thể đảo chiều tùy answer locality/task. Tài liệu ngắn được ghép thành tập dài có dấu `*`; số liệu chỉ cho thấy phụ thuộc dataset/model, không chỉ ra kích thước tốt cho corpus này. |
| Stabler et al., 2025 — 90 chunker–embedder configs, 7 miền arXiv, 2,520 retrieval runs; token-level IoU | Các điểm tốt nhất là ba tổ hợp chunker–embedding: text-embedding-3-small + SentenceSplitter 512/200 đạt IoU 0.099; mxbai-embed-large + TokenTextSplitter 1024/0 đạt 0.093; all-minilm + SentenceSplitter 512/200 đạt 0.092. Chênh lệch top hai là 0.006 IoU tuyệt đối (~6.5% tương đối so với 0.093); không thể quy phần chênh này riêng cho splitter vì embedding cũng đổi. | Đánh giá trên bài khoa học, QA tạo tự động và retrieval fidelity, không phải answer faithfulness. Không đại diện tiếng Việt hoặc luật; kết quả là do tác giả báo cáo. |
| Günther et al., Late Chunking 2024 — ví dụ độ tương tự trong bài | Với câu “Its more than 3.85 million inhabitants…”, cosine với query “Berlin” tăng 0.7084 → 0.8249 khi late chunking; một câu khác tăng 0.7535 → 0.8498. | Ví dụ minh họa giữ ngữ cảnh khi embed, không phải mức tăng tổng quát trên corpus RAG. Ranh giới chunk vẫn cần được xác định trước khi pooling. |

Các số trên không thể xếp thành một bảng “ai thắng chung” vì dataset, embedding, câu hỏi, metric và unit khác nhau. NAACL đo cả evidence F1; Bhat chủ yếu đo Recall@k; DLR dùng token IoU. Chúng cùng ủng hộ một kết luận hẹp: chunk size/strategy là biến phụ thuộc dữ liệu; cần có baseline và phép đo cùng nguồn/câu hỏi.

## 5. Gợi ý lựa chọn theo loại tài liệu

- Văn xuôi/FAQ ngắn: bắt đầu bằng sentence/paragraph packing có giới hạn token; giữ một fixed-token baseline để biết parser có thực sự tạo khác biệt.
- Markdown/tài liệu kỹ thuật: tách heading/section rồi recursive fallback; không cho chunk vượt qua heading cha nếu điều đó trộn chủ đề.
- Luật/quy định: giữ metadata hierarchy (văn bản → chương → điều → khoản → điểm); child chunk nhỏ để tìm, parent/ancestors để mở ngữ cảnh. Không nối hai điều chỉ để đạt độ dài mục tiêu.
- Bảng: chunk theo bảng/cụm hàng có header cột lặp lại, giữ đơn vị/caption; không coi cắt văn bản giữa các cell là cấu trúc có nghĩa.
- Dữ liệu topic-shift: chỉ đưa semantic breakpoint vào ablation nếu segmentation/nhãn cho thấy query misses do trộn chủ đề, không vì phương pháp có tên “semantic”.
- Factoid exact-match: thử chunk nhỏ; câu hỏi giải thích/tổng hợp: thử chunk lớn hơn hoặc parent context, nhưng so cùng ngân sách token context.

## 6. Vì sao so chunking dễ sai?

1. **Gold phụ thuộc retriever:** nếu người gán nhãn chỉ tìm bằng chứng trong tài liệu retriever đã lấy ra, chunker có thể được chấm trên gold đã bị chính retriever giới hạn. Anchor/evidence cần neo trên source text độc lập chunker và retriever, bao phủ toàn corpus theo protocol.
2. **Top-k chunk không cùng lượng context:** 5 chunk dài 512 token đưa gấp 4 lần text so với 5 chunk dài 128. Ngoài top-k, cần thêm so sánh cùng context-token budget.
3. **Nhãn khác đơn vị:** answer span, sentence, paragraph, chunk, source document không thể đổi qua lại mà không nêu quy tắc.
4. **Overlap gây đếm trùng:** hai chunk cùng chứa một anchor không phải hai bằng chứng; gộp source ranges trước metric.
5. **Retriever/embedding cùng lúc đổi:** không thể quy gain cho chunking. Giữ retriever, query, corpus, tokenizer và model cố định trong một lượt.
6. **Bản thân converter:** thứ tự đọc, bảng bị flatten, OCR sai dấu có thể tạo “chunking error” giả. Giữ AC-P02/P03/P06/P07 riêng.
7. **Chunk size:** phải nói tokenizer nào đếm token, không gọi whitespace-unit hoặc ký tự là model token. Cắt truncation phải được báo.

## 7. Phép đo cho dự án — chưa chạy

### Câu hỏi nghiên cứu

**RQ-C1:** Trên cùng snapshot tài liệu tiếng Việt và cùng retriever, các cách chia đoạn nào tăng khả năng tìm đủ source evidence mà không làm tăng context nhiễu/chi phí quá mức?

### Các cấu hình dự kiến

1. Baseline hiện có `paragraph_aware_window_v2`.
2. Sentence-packed window; câu nguyên vẹn, fallback cho câu quá dài.
3. Structure-first recursive (heading/paragraph/list → sentence → tokenizer), giữ heading path.
4. Semantic breakpoint chỉ là nhánh exploratory, sau khi ba baseline trên chạy được và phát hiện lỗi đổi chủ đề.

Dev design: thử ít nhất hai kích thước (ví dụ 256/512 token theo tokenizer được pin) và hai overlap phù hợp (0 và 10%; 20% chỉ nếu cần kiểm tra biên). Không quét full factorial khi chưa biết chi phí; trước tiên đánh giá 3 baseline x 2 kích thước, sau đó overlap trên 1–2 cấu hình nổi bật. Semantic riêng vì có chi phí encode và siêu tham số. Giá trị cuối phải nằm trong model limit và được chốt bằng dev, không nhìn test.

### Metric và công bằng

- **Evidence span token precision/recall/IoU:** hợp source ranges trước khi tính; IoU = |retrieved ∩ gold| / |retrieved ∪ gold|, phạt context thừa và thiếu.
- **Evidence-set success@k:** 1 nếu top-k evidence phủ đủ một alternative evidence set đã duyệt; không cộng trùng overlap.
- **Breakage:** tỷ lệ gold anchors bị cắt qua nhiều chunks và số chunks cần ghép để phủ anchor; báo riêng theo câu dài/multi-evidence.
- **Index footprint:** số chunk, tổng indexed tokens, duplicate-token ratio, p50/p95 chunk length và số chunk vượt limit.
- **Chi phí:** thời gian chunking/indexing và query latency p50/p95 sau warmup; semantic bao gồm thời gian embedding sentence lúc ingest.
- So sánh hai chế độ: top-k cố định để hiểu hành vi retriever và context-token budget cố định để so chất lượng/ngữ cảnh công bằng hơn.

### Gates trước số liệu nội bộ có ý nghĩa

Chưa chạy benchmark ở mốc này vì: RV-03 chunker chưa nối runner; AC-C02 tokenizer/unit chưa được pin; nhãn pilot vẫn draft và có nguy cơ chưa bao phủ độc lập mọi gold evidence; AC-M01/M03 cần thống nhất metric/range; corpus còn nhỏ, thiếu đại diện. Sau khi đạt các điều kiện, mở dev trước; khóa lựa chọn trên dev; chỉ mở test theo protocol đã duyệt. Nếu chưa có nhãn đủ, chỉ có thể báo kiểm tra cấu trúc/chi phí kỹ thuật, không tuyên bố retrieval quality.

## 8. Tự kiểm tra

1. Nếu bằng chứng dài 30 token, vì sao chunk 64 có thể tốt hơn 512 cho câu hỏi factual? Khi nào chiều ngược lại có thể xảy ra?
2. Với L=500 và overlap=100, stride là bao nhiêu và số chunk tăng gần bao nhiêu so với không overlap?
3. Vì sao semantic chunker cần được so với fixed/sentence cùng token budget?
4. Vì sao late chunking không phải thuật toán xác định ranh giới chunk?
5. Nếu luật có điểm (a) phụ thuộc điều kiện ở khoản phía trên, metadata nào giúp lấy lại điều kiện đó?
6. Vì sao Recall@k theo chunk ID có thể không công bằng khi mỗi phương pháp tạo ranh giới khác nhau?

## Nguồn đã đọc

- Qu, Tu & Bao (2025), *Is Semantic Chunking Worth the Computational Cost?*, Findings of NAACL 2025, pp. 2155–2177. https://aclanthology.org/2025.naacl-findings.114.pdf
- Bhat et al. (2025), *Rethinking Chunk Size for Long-Document Retrieval: A Multi-Dataset Analysis*, arXiv:2505.21700. https://arxiv.org/abs/2505.21700
- Stabler et al. (2025), *The Impact of Chunking Strategies on Domain-Specific Information Retrieval in RAG Systems*, COINS 2025. https://elib.dlr.de/221921/1/COINS_CAMERA_READY_IEEE_APPROVED.pdf
- Günther et al. (2024/2025), *Late Chunking: Contextual Chunk Embeddings Using Long-Context Embedding Models*, arXiv:2409.04701. https://arxiv.org/abs/2409.04701
- Tiêu chí dự án: AC-C01..C06, AC-L01..L03; chưa có AC nào được đánh dấu đạt bởi bài học này.