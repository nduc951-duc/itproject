# Tìm hiểu Retrieval Augmented Generation (RAG) — 12 câu hỏi khi bảo vệ

Xuyên suốt tài liệu là một ví dụ: khách hỏi **“Kho đã đóng kiện, tôi còn đổi mẫu ổ điện được không?”**. Quy định áp dụng nằm trong mục *Đổi mẫu trước khi giao*. Một đoạn trả về chỉ chứa tên mục; một đoạn khác chứa cả điều kiện “Chờ soạn hàng” và quy định sau khi đóng gói. Sự khác biệt giữa hai đoạn này giải thích nhiều quyết định kỹ thuật của RAG.

**Ba loại số liệu trong bài:** *cấu hình* là giá trị chương trình sử dụng; *số đo dự án* là kết quả quan sát trên một bộ dữ liệu xác định; *kết quả công bố* đến từ nghiên cứu bên ngoài. Khi bảo vệ, nên nói cả điều kiện đo và mẫu số cùng với kết quả.

## 1. RAG làm gì từ lúc nhận tài liệu đến khi trả lời?

**Trả lời thầy:** Em tách công việc thành hai lượt. Khi nhận tài liệu, em đọc file, giữ cấu trúc, chia đoạn, mã hóa đoạn và lưu chỉ mục. Khi nhận câu hỏi, em tìm các đoạn liên quan rồi đưa câu hỏi cùng các đoạn đó cho mô hình sinh. Nội dung chính sách có thể thay đổi bằng cách cập nhật tài liệu và chỉ mục, không cần huấn luyện lại mô hình cho từng thay đổi.

| Thời điểm | Đầu vào | Đầu ra kiểm tra được |
|---|---|---|
| Nạp tài liệu | File Markdown chính sách | Document, các Block có thứ tự và vị trí nguồn |
| Lập chỉ mục | Các Block đã chia thành Chunk | 8 chunk trong SQLite, mỗi chunk có văn bản, vector 1.024 chiều và thông tin truy về nguồn |
| Tìm kiếm | Câu hỏi do người dùng nhập | Danh sách tối đa 5 đoạn xếp theo mức liên quan |
| Sinh câu trả lời | Câu hỏi và nội dung các đoạn được chọn | Câu trả lời kèm mã đoạn như [S1], hoặc thông báo thiếu dữ liệu |

Một đầu mối để tìm lỗi: nếu đoạn ghi điều kiện đổi hàng chưa xuất hiện trong ngữ cảnh, hãy kiểm tra khâu tìm kiếm. Nếu đoạn đã xuất hiện mà câu trả lời vẫn bỏ điều kiện, hãy kiểm tra khâu sinh. [Cấu hình lần chạy](../report/store-policy-v2-run.txt)

## 2. Document Class tổ chức ra sao? Tại sao cần thêm Block?

**Trả lời thầy:** Một Document biểu diễn một phiên bản tài liệu đã đọc. Bên trong là danh sách Block theo thứ tự xuất hiện. Block cho biết phần văn bản đó là tiêu đề hay đoạn nội dung và thuộc mục nào. Nếu chỉ giữ một chuỗi chữ dài, khi trả lời đúng một câu em vẫn khó chỉ ra đoạn nào đã cung cấp căn cứ.

| Trường trong mã | Ý nghĩa thực tế |
|---|---|
| `document_id`, `content_sha256` | Định danh tài liệu và dấu vân tay của nội dung file. Hai file cùng tên nhưng khác nội dung có thể phân biệt bằng checksum. |
| `source_name`, `source_format`, `converter` | Cho biết đã đọc file nào, định dạng nào và dùng bộ chuyển đổi nào. |
| `blocks` | Danh sách các Block. Mỗi Block có `block_id`, thứ tự `ordinal`, loại `block_type` và `text`. |
| `heading_path`, `source_line_start/end`, `source_map` | Giữ đường dẫn tiêu đề, dòng nguồn và ánh xạ từ ký tự trong Block về file. |

Ví dụ, tiêu đề “Đổi mẫu trước khi giao” và đoạn bắt đầu bằng “Khách có thể yêu cầu đổi mẫu ổ điện…” có hai vai trò khác nhau. Tiêu đề xác định chủ đề; đoạn nội dung mới đủ để quyết định khách có được đổi hay không. [Định nghĩa lớp trong mã](../.worktrees/chunk-strategy-child/rag_study/models.py)

## 3. Document Chunk được tổ chức thế nào? Truy ngược một câu trả lời ra sao?

**Trả lời thầy:** Chunk là đơn vị em đem đi tìm kiếm. Một chunk có thể lấy một phần Block dài hoặc ghép nhiều Block ngắn. Vì vậy, em lưu cả văn bản dùng để tìm lẫn các khoảng nguồn tạo ra văn bản đó.

Một Chunk có `chunk_id`, `document_id`, số thứ tự, văn bản, danh sách `block_ids`, đường dẫn tiêu đề, `source_spans`, tên chiến lược và tham số chia. Khi đưa vào chỉ mục, chương trình chiếu các khoảng trong Block thành `source_ranges` theo tọa độ của tài liệu gốc. Việc lưu nhiều khoảng có ý nghĩa khi một đoạn được ghép từ nhiều phần.

**Ví dụ đã kiểm tra:** trong lần chạy hỏi về màu đèn âm trần sau đóng gói, [S1] trỏ đến khoảng **[150, 345)** của chính sách. Đây là 195 vị trí ký tự trong văn bản đã giải mã, bắt đầu ở 150 và dừng trước 345. Muốn xác minh, trước hết đối chiếu SHA-256 của file, sau đó đọc khoảng này và kiểm tra xem quy định có thực sự hỗ trợ câu trả lời. [Đầu ra có dải nguồn](../report/store-policy-v2-smoke.txt)

## 4. Đưa TXT, Markdown, PDF, ảnh, bảng và hình vào thì xử lý thế nào?

**Trả lời thầy:** Console hiện nhận **TXT và Markdown**. Với Markdown, chương trình giữ tiêu đề và đoạn văn trước khi chia. Đối với PDF và ảnh, cần quyết định theo kiểu nội dung của từng trang hoặc vùng; một PDF có thể vừa có chữ chọn được vừa có vùng scan.

| Đầu vào | Cách xử lý và thông tin cần giữ | Cách biết làm đúng |
|---|---|---|
| TXT/Markdown | Đọc văn bản, tạo Block, giữ thứ tự và ánh xạ nguồn | Chọn một chunk, lần về file và đọc đúng câu gốc |
| PDF có chữ | Trích chữ theo vùng, giữ số trang và tọa độ | Đối chiếu thứ tự đọc trên trang hai cột; kiểm tra tiêu đề có đi cùng nội dung |
| Scan hoặc chữ trong ảnh | OCR từng vùng cần nhận dạng, lưu văn bản cùng ảnh/trang nguồn | So với bản chép tay bằng CER/WER; kiểm tra riêng dấu tiếng Việt, số và đơn vị |
| Bảng | Bảo toàn hàng, cột, tiêu đề, đơn vị và ô gộp | Kiểm tra cặp sản phẩm–giá hoặc số lượng–đơn vị nằm đúng hàng |
| Biểu đồ/hình minh họa | Giữ hình và caption; khi cần, bổ sung mô tả có thể kiểm tra được | Đối chiếu nhãn trục, đối tượng và quan hệ với hình thật |

**Cách đọc CER:** nếu bản chuẩn có 100 ký tự và cần 3 phép sửa tối thiểu để biến kết quả OCR thành bản chuẩn thì CER = 3/100 = 3%. Đây là ví dụ tính tay. Chương trình chưa có điểm CER/WER cho bộ trang tiếng Việt đại diện. Đọc đúng chữ “đồng” và “100.000” cũng chưa bảo đảm gắn đúng giá với đúng sản phẩm. [Thiết kế đánh giá tài liệu đa định dạng](../report/15-pdf-ocr-bang-hinh.md)

## 5. Vì sao phải chunking? Chọn cách chia nào cho loại tài liệu nào?

**Trả lời thầy:** Đoạn quá ngắn dễ tách một quy tắc khỏi ngoại lệ. Đoạn quá dài có thể đưa nhiều quy tắc khác nhau vào cùng ngữ cảnh. Em so bốn họ thuật toán để nhìn được đánh đổi đó.

| Cách chia | Có ích khi | Lỗi cần tìm |
|---|---|---|
| Cửa sổ cố định | Văn bản dài, ít cấu trúc; cần một baseline dễ tái lập | Ranh giới rơi giữa câu hoặc giữa thời hạn và điều kiện áp dụng |
| Theo đoạn văn | Mỗi đoạn diễn đạt tương đối trọn một ý | Một đoạn rất dài vẫn buộc phải chia; một đoạn rất ngắn có thể thiếu ngữ cảnh |
| Theo cấu trúc | Tài liệu có mục, tiểu mục hoặc ranh giới Block đáng tin | Tiêu đề đơn lẻ có thể được xếp hạng cao dù thiếu câu trả lời |
| Ghép câu theo quy tắc | Cần giữ câu nguyên vẹn và gom câu trong ngân sách | Tách sai ở dấu chấm viết tắt hoặc gặp câu dài hơn ngân sách |

**Số đo tại dự án:** trên một file chính sách, hai cách đầu tạo **1 chunk**, hai cách sau tạo **8 chunk**. Với BM25, cả bốn cách đều bao phủ đủ bằng chứng ở hạng đầu cho 4/4 câu có đáp án. Trường hợp 1 chunk rất dễ đạt kết quả này: lấy được chunk duy nhất là lấy cả tài liệu. Muốn so chất lượng ranh giới, cần thêm tài liệu dài, nhiều điều khoản gần giống nhau và câu hỏi cần nội dung nằm sát chỗ cắt. [Bảng 16 cấu hình và mã chạy lại](../report/experiments/store-policy-dev-v1/README.md)

## 6. Vì sao chọn 256, 512 token hoặc overlap 15%? Tại sao không tăng mãi?

**Trả lời thầy:** Token là đơn vị tokenizer tạo ra; một từ hoặc cụm chữ tiếng Việt có thể thành nhiều token. *Cap* là trần độ dài, còn *overlap* là phần nội dung muốn lặp giữa hai chunk kề nhau. Ví dụ 300/30 trong tài liệu LangChain4j chỉ là một cấu hình minh họa. Console của đề tài dùng ngân sách **256 token E5, overlap 0**. Thí nghiệm so sánh riêng cả **256 và 512**, với overlap **0 hoặc xấp xỉ 15%**: lần lượt 38 và 77 token.

Trong M31, khi giới hạn đầu vào bằng **256 đơn vị phân cách theo khoảng trắng**, overlap 0, em đếm lại chuỗi bằng tokenizer E5, tính cả tiền tố `passage: ` và token đặc biệt, tắt cắt ngắn để thấy độ dài thật:

| Cách chia trên sáu tài liệu | Vượt 512 token E5 | Dài nhất |
|---|---:|---:|
| Theo đoạn | 10/43 chunk = 23,3% | 767 token |
| Cửa sổ cố định | 14/40 chunk = 35,0% | 792 token |

Vì vậy có lý do kỹ thuật để kiểm soát độ dài bằng tokenizer. Còn cấu hình tối ưu cho retrieval là câu hỏi thực nghiệm khác. Overlap lớn giúp giữ một điều khoản bắc qua ranh giới, nhưng làm tăng lượng nội dung lặp; hai chunk gần giống nhau có thể chiếm hai chỗ trong top 5. Khi tài liệu đã vừa một chunk thì thay overlap không tạo ra ranh giới mới. [Phép đo M31](../.worktrees/chunk-strategy-child/report/experiments/e5-token-calibration-v1/README.md)

## 7. Embedding là gì? Model nào tốt cho tiếng Việt?

**Trả lời thầy:** Embedding biến câu hỏi và văn bản thành dãy số để so độ gần về nghĩa. Console dùng **BGE-M3**, mỗi chunk có vector **1.024 chiều**. Tokenizer E5 ở bước chia chỉ đếm kích thước đoạn theo E5. Nó không sinh các vector BGE-M3 đang lưu. Muốn truy xuất đúng, vector câu hỏi phải tương thích với model đã mã hóa kho.

| Model | Số chiều | Điểm retrieval trung bình công bố trên VN-MTEB (%) |
|---|---:|---:|
| gte-Qwen2-7B-instruct | 3.584 | 46,05 |
| multilingual-e5-large-instruct | 1.024 | 40,88 |
| BGE-M3 | 1.024 | 39,84 |

Đây là số ở cột retrieval, Bảng 3 của VN-MTEB, tổng hợp chỉ số chính trên **15 bộ retrieval**. Dữ liệu được dịch và lọc từ tiếng Anh. Trong ba model trên, gte-Qwen2 có điểm cao nhất ở cột này. **Chưa đủ bằng chứng chọn model tốt nhất cho câu hỏi chính sách do người Việt viết.** Muốn chọn, giữ cùng đoạn nguồn và nhãn, dùng đúng prefix/chuẩn hóa cho từng model, tránh model này được thấy văn bản dài hơn model kia, rồi so khả năng tìm bằng chứng, độ trễ và bộ nhớ. [Bài công bố VN-MTEB, Bảng 3](https://aclanthology.org/2026.findings-eacl.86.pdf)

## 8. Vector store tổ chức ra sao? SQLite, exact, HNSW và IVF khác nhau ở đâu?

**Trả lời thầy:** Store quản lý dữ liệu. Chỉ mục và thuật toán tìm kiếm quyết định cách chọn láng giềng. Bản chạy lưu văn bản, vector và thông tin nguồn trong **SQLite**; tìm kiếm dense dùng **cosine chính xác**. Cosine là tích vô hướng chia cho tích độ dài hai vector. Điểm lớn hơn nghĩa là hai vector gần nhau hơn về hướng theo model đang dùng.

| Phương pháp | Cái giá để tìm nhanh | Tham số cần hiểu |
|---|---|---|
| Exact/Flat | So với mọi vector; làm mốc kiểm tra đáng tin nhưng tăng công việc khi kho lớn | Số vector N, số chiều d. Với 8 vector × 1.024 chiều, một lượt quét xét 8.192 cặp thành phần. |
| HNSW | Đi qua đồ thị láng giềng; cần thêm bộ nhớ và công xây đồ thị | M điều khiển mức liên kết; efSearch điều khiển độ rộng tìm. Tăng efSearch thường tăng độ phủ và thời gian. |
| IVF | Chia vector thành cụm rồi chỉ tìm ở một số cụm | nlist là số cụm, nprobe là số cụm được dò. Dò ít cụm có thể bỏ qua láng giềng thật. |

Để so chỉ mục, giữ nguyên vector rồi đo tỷ lệ tìm lại láng giềng của exact, độ trễ p50/p95, dung lượng và thời gian dựng. **Ví dụ tính tay:** nếu exact trả 5 hàng xóm và HNSW lấy trùng 4 thì ANN Recall@5 là 4/5. Nó đo mức khớp với exact; cả hai vẫn có thể xếp sai đoạn bằng chứng theo người đọc. Dự án mới chạy exact; chưa có số đo HNSW/IVF trên kho này. [Khảo sát vector index và thiết kế đối chứng](../report/12-vector-index-store.md)

## 9. BM25, dense và hybrid tìm đoạn theo tiêu chí nào? Các số 1,2; 0,75; 60 và 5 nghĩa là gì?

**Trả lời thầy:** BM25 ưu tiên đoạn có từ trong truy vấn, xét độ hiếm của từ và độ dài đoạn. Dense ưu tiên độ gần vector. Hybrid của đề tài gộp hai danh sách theo thứ hạng bằng RRF.

| Cấu hình | Cách đọc |
|---|---|
| BM25 k1 = 1,2 | Điều khiển tốc độ bão hòa của tần suất từ. Lặp “ổ điện” nhiều lần không làm điểm tăng tuyến tính mãi. |
| BM25 b = 0,75 | Điều chỉnh độ dài đoạn tương đối với độ dài trung bình. b = 0 bỏ hiệu chỉnh độ dài; b = 1 áp dụng đầy đủ thành phần chuẩn hóa này. |
| RRF K = 60 | Mỗi danh sách đóng góp 1/(60 + hạng). Ví dụ một đoạn đứng hạng 1 ở cả hai danh sách có điểm 2/61 ≈ 0,03279. Đây là điểm gộp, không phải xác suất trả lời đúng. |
| top k = 5 | Giữ tối đa 5 kết quả. Trong chế độ hybrid hiện tại, lấy tối đa 5 ứng viên từ mỗi nhánh rồi gộp và giữ tối đa 5 đoạn cuối. |

**Kết quả thực tế trên cùng tám chunk.** Mẫu số là bốn câu dev có đáp án. “Đủ” nghĩa là các dải ký tự từ kết quả đã bao phủ toàn bộ tập bằng chứng nháp cần thiết cho câu đó.

| Phương pháp | Đủ ở top 1 | Đủ ở top 2 | Đủ ở top 5 |
|---|---:|---:|---:|
| BM25 | 4/4 | 4/4 | 4/4 |
| Dense BGE-M3 | 2/4 | 4/4 | 4/4 |
| Hybrid RRF | 3/4 | 4/4 | 4/4 |

Với câu hỏi ổ điện ở đầu bài, dense lấy đúng **tiêu đề** ở hạng 1 và đúng **điều kiện** ở hạng 2. BM25 và hybrid đưa điều kiện lên hạng 1. Phép đo top 5 đơn lẻ sẽ che mất khác biệt có thật này. Tuy vậy, chỉ một câu thay đổi đã làm tỷ lệ trên bốn câu đổi 25 điểm phần trăm. [Kết quả từng câu và thứ hạng](../report/experiments/store-retrieval-dev-v1/results.json)

## 10. Re-ranker giải quyết được lỗi nào? Làm sao chứng minh có ích?

**Trả lời thầy:** Retrieval ban đầu tạo danh sách ứng viên. Re-ranker xét lại từng cặp *câu hỏi–đoạn* để sắp xếp chúng trước khi dựng context. Một cross-encoder đọc hai văn bản cùng nhau, có cơ hội phân biệt tiêu đề “Đổi mẫu trước khi giao” với câu thực sự quy định phải đổi trước thời điểm nào. Việc tính lại theo từng cặp làm chi phí tăng theo số ứng viên.

**Thiết kế đối chứng:** lưu đúng một danh sách ứng viên cho từng câu. Nhánh A giữ thứ hạng cũ; nhánh B bật re-ranker. Hai nhánh cung cấp cùng số đoạn cuối cho generator. So hạng đầu tiên có bằng chứng, nDCG@k và độ trễ. Nếu có đoạn đúng ở hạng 2 mà được đẩy lên hạng 1, re-ranker đã cải thiện vị trí. Nếu đoạn đúng vắng khỏi toàn bộ danh sách, phải sửa bước tạo ứng viên.

**Giới hạn:** ba hàng ở mục 9 đều là kết quả retrieval. Hybrid RRF là gộp thứ hạng, không phải lần chạy cross-encoder. Dự án chưa có đối chứng bật/tắt re-ranker; do đó chưa có con số tăng chất lượng hoặc tăng độ trễ để báo với thầy. [Thiết kế đánh giá reranker](../report/13-bm25-hybrid-reranker.md)

## 11. Mô hình sinh dùng đoạn tìm được thế nào? Trích dẫn có bảo đảm đúng không?

**Trả lời thầy:** Console gắn mã [S1], [S2]… vào đoạn đã lấy, rồi gửi các đoạn cùng câu hỏi cho **Qwen3 4B** qua Ollama. Prompt yêu cầu bám đúng đối tượng được hỏi, trả lời theo nguồn và báo thiếu dữ liệu khi cần. **Temperature = 0,0** giảm tính ngẫu nhiên khi chọn token. Nó không kiểm tra tính đúng của chính sách hoặc bảo đảm mọi mệnh đề đều có bằng chứng.

Trong phiên console đã lưu, hỏi hạn đổi keo silicone thì app trả lời **7 ngày kể từ khi nhận hàng** và dẫn mục đổi hàng. Khi hỏi **giá ổ điện**, tài liệu chỉ có danh mục sản phẩm cùng điều kiện mua bán; app báo thiếu thông tin giá. Đây là hai quan sát vận hành. Muốn kiểm tra trích dẫn câu đầu, phải đọc đoạn được dẫn và đối chiếu đủ cả con số lẫn mốc bắt đầu tính.

Nếu model nói “7 ngày làm việc” trong khi nguồn chỉ ghi “7 ngày”, mã [S1] vẫn có thể hợp lệ về mặt kỹ thuật nhưng câu trả lời đã thêm một điều kiện. Vì vậy app có thể tự kiểm tra mã trích dẫn có trong context; người chấm hoặc quy trình đánh giá riêng phải kiểm tra nguồn có thực sự hỗ trợ phát biểu. [Bản ghi hỏi đáp thực tế](../report/console-interactive-final.txt)

## 12. Cuối cùng, đánh giá độ chính xác của một hệ RAG ra sao?

**Trả lời thầy:** Em đo riêng ba việc: tìm đủ bằng chứng, xếp bằng chứng lên cao, rồi dùng đúng bằng chứng để trả lời. Mỗi câu đánh giá cần câu hỏi, đáp án hoặc lý do thiếu thông tin, ý bắt buộc, vị trí bằng chứng, phiên bản tài liệu và trạng thái duyệt. Nếu có hai đoạn thay thế đều đủ ý, cần ghi nhận cả hai để không chấm sai một lần truy xuất đúng.

| Câu hỏi đánh giá | Chỉ số và ví dụ tính tay |
|---|---|
| Tìm đủ ý ở top k chưa? | Nếu câu cần hai neo và top 5 bao phủ trọn một neo, evidence recall = 1/2; tiêu chí “đủ toàn bộ” của câu = 0. Báo riêng số câu đủ toàn bộ và mẫu số. |
| Đoạn đúng có lên sớm không? | Reciprocal rank của câu có kết quả liên quan đầu tiên ở hạng 2 là 1/2. Lấy trung bình qua các câu thành MRR. nDCG@k còn dùng mức liên quan và giảm trọng số của các hạng thấp. Bảng ở mục 9 chỉ báo độ bao phủ, chưa đo nDCG. |
| Câu trả lời đúng, đủ, bám nguồn không? | Đối chiếu từng ý với đáp án và context. Ví dụ trả đúng “7 ngày” nhưng thiếu “kể từ khi nhận hàng” thì đúng con số nhưng thiếu điều kiện thời gian. |
| Trích dẫn có hỗ trợ và phủ đủ phát biểu không? | Tách câu trả lời thành các mệnh đề cần nguồn. Kiểm tra từng cặp mệnh đề–trích dẫn và đếm số mệnh đề được dẫn đủ bằng chứng. |
| App từ chối đúng lúc không? | Tách câu có đáp án và câu ngoài phạm vi. Báo hai lỗi riêng: từ chối dù có đủ nguồn và tự trả lời dù thiếu nguồn. Truy xuất không trúng chưa chứng minh đáp án vắng khỏi cả kho. |

**Kết luận có thể bảo vệ ở hiện tại:** phần mềm console chạy được; trên một tài liệu chính sách, với bốn câu có đáp án và neo nháp, ba phương pháp đều tìm đủ bằng chứng trong hai vị trí đầu. Bộ dev còn một câu ngoài phạm vi nên mẫu số của bảng retrieval là **4, không phải 5**. Con số **232/232** là số kiểm thử phần mềm đã đạt trong phiên ghi nhận. Muốn công bố độ chính xác nghiên cứu cần corpus đại diện hơn, nhãn duyệt độc lập, tách dev/test theo nhóm câu, khóa cấu hình trước khi mở test và báo kết quả trên tập chưa dùng để chọn phương pháp. [Tiêu chí nghiệm thu](../docs/TIEU_CHI_NGHIEM_THU.md) · [Giao thức chấm câu trả lời](../report/14-danh-gia-generation-faithfulness.md)
