# Kế hoạch hoàn thiện báo cáo “Tìm hiểu RAG” trên chính sách mua hàng giả định

Sửa trực tiếp BaoCao/Bao_cao_Tim_hieu_RAG_v2.docx theo mẫu ITProject_Report.docx. Bản đối chiếu bốn chương có SHA-256 e443f8bc0c18f4a7f31223ec703bf9cb446cd1df309fc6f823a4005d866c76e9. Dùng số liệu dev đã lưu ở report/06 và report/14. Các ô dưới đây là việc cần thực hiện ở lượt sửa Word.

**Thứ tự khi gấp hạn:** mô tả xử lý tiếng Việt → hạn chế → phân loại lỗi → tóm tắt và đóng góp → phép thử diễn đạt lại. Các đoạn và bảng dưới đây là bản thảo để biên tập vào Word. Giữ sơ đồ toàn hệ thống ở đầu chương 2, giải thích lựa chọn công nghệ tại từng khối.

### Phiên 1 — Khóa câu chuyện và căn cứ (ưu tiên cao nhất)

- [ ] Giữ bốn chương và bốn mục 1.1–1.4. Cuối chương 1, xác định câu hỏi xuyên suốt là store-dev-09 về khoảng phí giao đơn khoảng một triệu đồng và thời điểm biết phí chính xác. Dùng chính câu hỏi, nguyên văn điều khoản, mã đoạn, thứ hạng, ngữ cảnh và đầu ra từ report/06-so-sanh-chunking-va-thiet-ke-danh-gia.md, đối chiếu với chính sách và nhãn JSONL. Câu băng keo đã bóc bao chỉ dùng làm trường hợp sai đối chứng.
- [ ] Lập bảng ánh xạ trong bản làm việc: mỗi hình cần nguồn nào, ID nào, số nào là số đo, phần nào chỉ là minh họa. Q09 có hai điểm dense xấp xỉ 0,596 và 0,557. Cặp 0,602 và 0,566 thuộc Q10 về đơn băng keo 200.000 đồng. Mỗi mã [S1] chỉ có nghĩa trong lượt và chế độ đã cấp đoạn đó.
- [ ] Đặt cạnh nhau hai cấu hình đã xác minh: phép so sinh dùng BM25 lấy hai đoạn; chương trình dòng lệnh dùng hybrid theo mặc định trong rag_study/rag_answer.py và scripts/hoi_dap.py. E5 đếm token để chia đoạn; BGE-M3 tạo vector cho nhánh dense. Ghi đúng phiên bản nguồn cho hình phụ lục.
- **Điều kiện qua mốc:** truy lại được từng điểm số và trích dẫn trong ví dụ. Đối chiếu cấu hình với mã và hiện vật, không cần chạy lại mô hình. AC-R02/R05, RV-02.

### Phiên 2 — Giải thích RAG từ sơ đồ toàn hệ thống đến từng thành phần

**Mạch chương 2 đã chốt với người dùng.** Ngay sau tiêu đề chương, dùng hai câu giới thiệu bài toán và đặt Hình 2.1. Hình có hai hàng với mũi tên ghi rõ dữ liệu truyền đi. Hàng chuẩn bị: chính sách Markdown → khối văn bản có vị trí nguồn → đoạn trong giới hạn token → dữ liệu phục vụ tìm kiếm. Hàng trả lời: câu hỏi → tìm và xếp hạng đoạn → ghép câu hỏi với các đoạn nguồn → mô hình sinh → câu trả lời và trích dẫn để kiểm tra. Nối dữ liệu đã chuẩn bị ở hàng trên với bước tìm kiếm ở hàng dưới. Dùng cùng số bước trên hình và các mục giải thích. Bước chấm điểm dev nằm ngoài đường xử lý câu hỏi của khách.

Mỗi mục bắt đầu từ đầu ra của bước trước, trình bày thao tác và lý do chọn công nghệ ngay nơi sử dụng, kết thúc bằng dữ liệu bàn giao cho bước sau. Dùng một câu hỏi xuyên suốt: “Đơn vật liệu khoảng một triệu đồng thì phí giao dự kiến là bao nhiêu, và lúc nào tôi biết số tiền cụ thể?” Chỉ so sánh phương án khác khi giúp hiểu quyết định đang xét. Phân biệt lựa chọn triển khai, kết quả đo và giả thuyết chưa đo.

| Mục dự kiến | Nội dung và quyết định cần giải thích | Dữ liệu hoặc bằng chứng người đọc nhìn thấy |
|---|---|---|
| 2.1 Tổng quan hệ thống | Đọc Hình 2.1 từ trái sang phải. Nêu lý do chọn RAG cho chính sách có thể thay đổi và cần chỉ ra nguồn. Sau hình mới so ngắn với FAQ, đưa toàn văn và fine-tuning theo khả năng cập nhật và kiểm chứng. | Câu hỏi Q09 và hai ý câu trả lời phải có: khoảng phí dự kiến và thời điểm chốt phí. |
| 2.2 Tiếp nhận và chuẩn hóa nguồn | Giải thích cách đọc Markdown thành các khối, giữ tiêu đề, mã băm và vị trí ký tự. Markdown phù hợp vì nguồn giả định do dự án tự soạn có cấu trúc rõ. Gắn Bảng đơn vị dữ liệu vào đây. | Q09 có ba neo. Neo [1209,1327) xác định đơn lớn và việc liên hệ lập hóa đơn. Hai neo [1469,1529) và [1530,1584) lần lượt xác định khoảng phí và thời điểm chốt phí. Lượt console ở report/14 hiển thị cả đoạn [1469,1657) qua /nguon S1; đoạn này chứa hai neo sau cùng câu hướng dẫn cho đơn nhỏ. Đầu ra là các khối truy ngược được về cùng phiên bản chính sách. |
| 2.3 Chia đoạn và kiểm soát độ dài | Từ các khối tạo đoạn tìm kiếm. Giới thiệu token và bộ tách E5 tại bước đếm. Minh họa bốn cách chia và chồng lấn trên ranh giới có thật. Dẫn sang bảng đo ở chương 3 khi giải thích lựa chọn cửa sổ cố định 512/0. | Cả 256/0 và 512/0 đạt 19/19 ở hạng đầu với BM25; 512/0 được chọn theo tiêu chí tổng token đã định trước (936 so với 944). Đầu ra là hai đoạn cùng mã và vị trí nguồn. |
| 2.4 Biểu diễn và lập chỉ mục | Tách hai nhánh trên hình: từ trong đoạn phục vụ BM25; BGE-M3 tạo vector cho tìm theo nghĩa. Giới thiệu SQLite ở bước lưu vector, văn bản và thông tin nguồn. Kho nhỏ cho phép so chính xác với mọi vector. E5 chỉ dùng để đếm độ dài trong nghiên cứu này. | Theo một mã đoạn từ văn bản sang bản ghi chỉ mục. Ghi rõ vai trò và lý do thực dụng của BGE-M3/SQLite; bảng VN-MTEB là tham khảo ngoài dự án. |
| 2.5 Truy xuất khi khách đặt câu hỏi | Chạy Q09 qua BM25, dense và hybrid. Giải thích từ trùng, cosine và phép cộng hạng RRF ngay khi từng nhánh trả kết quả. Hình có đường đi riêng cho thí nghiệm sinh dùng BM25 và console mặc định dùng hybrid. | Với Q09, hai nhánh cùng xếp đoạn phí thứ nhất: BM25 10,144; cosine 0,596; RRF = 1/61 + 1/61 ≈ 0,03279. Ba điểm thuộc ba thang khác nhau. Ở cấu hình 512/0, top 2 lấy toàn bộ kho. |
| 2.6 Ghép ngữ cảnh và sinh câu trả lời | Từ danh sách đã xếp hạng, minh họa đúng lời nhắc, đoạn nguồn và mã [S1], [S2] của lượt đang xét. Ollama là dịch vụ chạy mô hình trên máy; Qwen2.5 3B là mô hình được giữ cố định trong phép so sánh ba kiểu ngữ cảnh. Nêu điều kiện phần cứng và mục đích so sánh công bằng. | Đặt cạnh nhau đầu ra thật của Q09: không có tài liệu thì mô hình báo thiếu thông tin; với hai đoạn BM25 thì trả đúng khoảng phí và thời điểm nhưng bỏ mã nguồn; với ngữ cảnh oracle trong report/06 thì ba câu theo thứ tự là [S1] điều kiện đơn lớn, [S2] khoảng phí, [S3] thời điểm chốt. Phản hồi dẫn [S2] và [S3]. Giải thích mã chỉ có nghĩa trong từng lượt. |
| 2.7 Kiểm tra căn cứ và đánh giá | Quay lại hai ý cần trả lời tại 2.1. Đối chiếu nội dung với chính sách, sau đó kiểm tra trích dẫn có trỏ đúng ý. Tách kiểm tra nguồn khi dùng console khỏi phép đánh giá bằng nhãn nháp trong chương 3. | Q09 cho thấy đúng nội dung vẫn có thể thiếu trích dẫn. Q15 về băng keo minh họa lỗi áp dụng điều kiện dù bằng chứng đã được tìm thấy. |


**Nội dung kỹ thuật cho mục 2.5 và 2.6.** Trước khi lập chỉ mục và xử lý câu hỏi, chương trình chuẩn hóa Unicode về NFC, chuyển chữ hoa/thường bằng casefold và lấy từng chuỗi ký tự khớp với biểu thức `\w+`. Ví dụ, “BẢO HÀNH” cho hai đơn vị “bảo”, “hành”. Dấu thanh được giữ lại; dấu câu và khoảng trắng tạo ranh giới. Chương trình không ghép từ đa âm tiết và không lọc từ dừng. Khi chấm điểm, mỗi đơn vị khác nhau trong câu hỏi được xét một lần; số lần xuất hiện của nó trong đoạn chính sách vẫn ảnh hưởng điểm. Căn cứ: tokenize và BM25Index.search trong rag_study/retrieval.py. Tại bước sinh, nêu rõ Ollama cho phép xử lý câu hỏi trên máy và tránh phí theo lượt của API bên ngoài; sau khi có mô hình, việc suy luận có thể chạy ngoại tuyến. Đánh đổi là tài nguyên máy và phạm vi mô hình đã thử. Chi phí phần cứng, điện và tốc độ vẫn cần được tính đến.

- [ ] Bổ sung nghiên cứu đã đối chiếu nguồn gốc: [DPR, EMNLP 2020](https://aclanthology.org/2020.emnlp-main.550/) cho cơ sở truy xuất dense; [Gao và cộng sự, bản khảo sát arXiv 2023](https://arxiv.org/abs/2312.10997) cho kiến trúc và biến thể; [RAGAs, EACL 2024](https://aclanthology.org/2024.eacl-demo.16/) cho khái niệm đánh giá; [Lost in the Middle, TACL 2024](https://aclanthology.org/2024.tacl-1.9/) cho giả thuyết về vị trí thông tin. Nêu rõ phạm vi của bài gốc. Tách tài liệu học thuật, tài liệu công cụ và bằng chứng nội bộ [3]–[6], [10], [13]; rà mọi số dẫn sau khi sắp xếp.

**Tiêu chí hoàn thành phiên.** Một người mới có thể lần theo Q09 trên sơ đồ, chỉ ra bước chạy trước khi khách hỏi, bước chạy cho mỗi câu hỏi, đầu vào/đầu ra của từng khối và lý do dùng công nghệ ở đó. Mỗi số liệu phải truy về hiện vật report/06 hoặc report/14. Dùng năm hình đã liệt kê trong prompt giao phiên bên dưới. Các kỹ thuật mở rộng như reranker có nhãn ngoài phạm vi thực nghiệm. Giữ văn phong của mẫu, chú thích hình Heading 6, cập nhật số bảng và dẫn chiếu khi triển khai. AC-L02/L03/L04, RV-07.

**Prompt giao phiên 2** (dùng trực tiếp khi bắt đầu sửa Word)

> Viết lại chương 2 trên file Word hiện có theo các mục 2.1–2.7 ở trên. Mở bằng sơ đồ hệ thống rồi đi theo Q09 qua từng khối. Ở mỗi khối, trình bày đầu vào, quyết định kỹ thuật, lý do lựa chọn và đầu ra chuyển sang khối sau. Dùng đúng năm hình: (1) sơ đồ hai giai đoạn; (2) ranh giới chia đoạn và phần chồng lấn; (3) vector và góc cosine, ghi rõ minh họa; (4) xếp hạng BM25/dense và tính RRF trên Q09; (5) từ đoạn nguồn qua prompt đến câu trả lời, trích dẫn và hai tầng kiểm tra. Tích hợp ví dụ số vào các hình này. Dưới hình cuối, ghi riêng ngữ cảnh BM25, oracle và lượt console. Đối chiếu ba neo Q09 với JSONL, thứ tự nguồn oracle với report/06 và đoạn /nguon S1 với report/14. Dùng Q11 oracle làm ví dụ lỗi sinh dù đủ nguồn. Ghi rõ đơn vị của mọi phân số; dùng các giới hạn đã rà ở phiên 3 cho lời dẫn sang kết quả. Giữ caption Heading 6, đánh số và cập nhật mục lục. Trước khi đưa bốn bài mới vào danh mục, mở từng trang xuất bản, đối chiếu tên và thứ tự tác giả, năm, tên hội nghị/tạp chí hoặc phiên bản arXiv. Kết thúc bằng rà bản render và xác nhận người đọc có thể tự truy ngược hai ý của đáp án Q09 về đúng câu nguồn.

### Phiên 3 — Biên tập kết quả và kết luận

- [ ] Mở mục 3.1 bằng sơ đồ 40 câu → 24 dev (19 có đáp án, 5 ngoài phạm vi) / 16 test chờ duyệt → 6 câu dev thử sinh × 3 chế độ. Nêu ngay cấu hình 512/0 chỉ có hai đoạn; lấy top 2 đã trả cả kho. Giữ nguyên số liệu và nội dung các bảng 3.1–3.4, 4.1.
- [ ] Dùng một hình đối chiếu nếu giúp thấy sự khác nhau ở hạng đầu hoặc ảnh hưởng trái chiều của overlap. Tránh sao chép mọi bảng thành biểu đồ. Bổ sung Q10 bên cạnh Q09 khi giải thích giới hạn của cosine. Đặt lỗi đổi băng keo cạnh các điều khoản đúng và câu trả lời thật. Với phụ lục MC1–MC6, thêm lời dẫn về phiên bản cũ và mục đích truy vết lịch sử.

- [ ] Mục 3.5 dùng ảnh chụp console thật ở lượt hỏi phí giao và /nguon S1. Chỉ chú thích thông tin nhìn thấy trong ảnh và ghi cấu hình thật.

**Bảng phân loại lỗi.** Hàng Q10 xét kết quả xếp hạng. Các hàng còn lại trích từ 18 phản hồi sinh; một phản hồi có thể mắc nhiều lỗi.

| Bước | Chế độ | Ca | Quan sát và tác động |
|---|---|---|---|
| Xếp hạng | Dense, trước bước sinh | Q10 | Đoạn chứa quy định phí đứng hạng hai (0,566), sau đoạn thiếu căn cứ (0,602). Lấy một đoạn thì thiếu nguồn. |
| Áp dụng điều kiện | Hai đoạn BM25 | Q15 | Cho đổi cuộn băng keo đã bóc bao dù đoạn nguồn yêu cầu còn nguyên bao. |
| Phân biệt tình huống | Hai đoạn BM25 | Q11 | Áp hạn báo 24 giờ của giao thiếu/nhầm sang hàng bị vỡ. |
| **Giải thích căn cứ** | **Oracle** | **Q11** | Nêu đúng thủ tục và bên chịu phí, nhưng câu cuối gán lý do miễn phí cho việc mua bốn bóng, vỡ một. Chính sách căn cứ vào số lượng vỡ đã được cửa hàng xác nhận. Đây là trường hợp duy nhất trong bốn câu oracle có đáp án bị chấm thiếu chính xác. Lỗi vẫn xuất hiện khi mô hình đã nhận đúng điều khoản. |
| Sinh khi thiếu nguồn | Trống (đối chứng) | Q08 | Tự yêu cầu giấy tờ tùy thân để lập hóa đơn. Dùng hàng này để đánh giá phản hồi khi thiếu tài liệu. |
| Trích dẫn | Hai đoạn BM25 | Q09 | Nêu đúng khoảng phí và thời điểm xác nhận nhưng bỏ mã trích dẫn. |

**Bản thảo “Hạn chế và mối đe dọa đến độ tin cậy”.**

1. Chính sách và câu hỏi phát triển được xây dựng trong cùng dự án. Cách diễn đạt của câu hỏi có thể trùng với từ dùng trong điều khoản, tạo điều kiện thuận lợi cho BM25. Ở đoạn đứng đầu, BM25 tìm đủ bằng chứng cho 19/19 câu, dense và hybrid đạt 18/19. Chênh lệch chỉ xuất hiện ở một câu. Mẫu nhỏ, có các câu cùng chủ đề và đã được dùng để chọn cấu hình; bằng chứng hiện tại chưa đủ để khẳng định ưu thế có ý nghĩa thống kê hoặc suy rộng sang cách hỏi tự nhiên của khách hàng.
2. Cấu hình được chọn chia một chính sách giả định thành hai đoạn. Lấy hai đoạn đưa toàn bộ kho vào ngữ cảnh. Kết quả ở top 2 vì thế ít phân biệt khả năng xếp hạng và chưa đại diện cho một kho gồm nhiều chính sách.
3. Phép thử sinh gồm sáu câu với Qwen2.5 3B. Khi cùng một câu trả lời sai với hai đoạn dài nhưng đúng với các câu bằng chứng chuẩn, có thể xác định đầu vào đã chứa điều khoản và quan sát tác động của cách cung cấp ngữ cảnh. Phép thử chưa tách riêng ảnh hưởng của dung lượng mô hình, độ dài ngữ cảnh hay vị trí bằng chứng. Cần tránh quy nguyên nhân của lỗi cho riêng mô hình nhỏ hoặc riêng bước truy xuất.
4. Đáp án tham chiếu còn ở trạng thái nháp; phần chấm 18 phản hồi chưa được người thứ hai đối chiếu. Điều này ảnh hưởng cả tiêu chí “đủ bằng chứng” và tiêu chí “trả lời đúng, đủ”. Các số liệu hiện mô tả tập phát triển; 16 câu dành cho kiểm tra vẫn chờ duyệt.

5. BM25 giữ dấu và tách “bảo hành” thành hai đơn vị. “bao hanh” mất các kết quả khớp chính xác với “bảo hành”, dù từ khác trong câu vẫn có thể khớp. Một đoạn chứa “bảo quản” cũng có thể được cộng điểm từ “bảo”. Tác động thực tế trên câu khẩu ngữ hoặc không dấu còn chờ đo.
6. Phân tích lại điểm dense ở năm ngưỡng từ 0,40 đến 0,80 trên cùng 19 câu có đáp án và chỉ 5 câu ngoài phạm vi. Báo cáo trình bày hai mức 0,50 và 0,60 để minh họa đánh đổi. Mỗi câu ngoài phạm vi chiếm 1/5 mẫu nên chưa thể chọn ngưỡng tổng quát.
7. Toàn bộ độ trễ được ghi trên một máy. Mỗi phương pháp truy xuất có 72 mẫu sau khởi động nóng (24 câu × 3 lượt), console có 18 lượt, còn thời gian lập chỉ mục trong bảng là một lần đo. Nêu phạm vi từng thống kê khi so tốc độ; phần cứng, độ dài câu trả lời và trạng thái nạp mô hình ảnh hưởng khả năng tái lập.

- [ ] Đồng bộ RQ với mục 1.2 và dùng bảng sau ở chương 4.

| RQ | Phép đo | **Đơn vị và mẫu số** | Kết quả | Mục |
|---|---|---|---|---|
| RQ1 | Cách chia đoạn, BM25 | Số câu có đủ mọi neo ngay hạng đầu / 19 câu dev có đáp án | 256/0 và 512/0 cùng 19/19 | 3.2 |
| RQ2 | Xếp hạng trên 512/0 | Số câu có đủ mọi neo ngay hạng đầu / 19 câu dev có đáp án | BM25 19/19; dense và hybrid mỗi phương pháp 18/19 | 3.3 |
| RQ3 | Sinh với cùng mô hình | Số câu trả lời đúng và đủ / 4 câu dev có đáp án được chọn | Trống 0/4, hai đoạn BM25 2/4, oracle 3/4. Báo riêng 2 câu ngoài phạm vi | 3.4 |

- [ ] Chương 4 xếp hướng tiếp theo theo vấn đề: người thứ hai duyệt nhãn, mở rộng chính sách và cách hỏi, thử reranker khi bằng chứng lọt khỏi hạng đầu, kiểm tra tự động từng mệnh đề so với đoạn dẫn.

**Hai phép thử bổ sung có điều kiện.** (1) Chọn trước 5–8 câu dev, viết mỗi câu một biến thể khẩu ngữ giữ nguyên ý, điều kiện và neo; ưu tiên người chưa đọc chính sách diễn đạt. Ghi ai viết, tránh gọi câu do dự án soạn là dữ liệu khách thực. Khóa danh sách trước khi xem thứ hạng. Giữ nguyên nguồn, đoạn, tham số và k; đối chiếu theo từng cặp gốc/biến thể ở ba retriever, báo số câu từ đúng sang sai và ngược lại. (2) Nếu đủ tài nguyên, chạy cùng sáu câu, ba loại ngữ cảnh, thứ tự đoạn, lời nhắc và tiêu chí với mô hình cục bộ lớn hơn; ghi phiên bản, cách lượng tử hóa và chấm ẩn tên mô hình khi có thể. Hai mô hình khác họ còn khác dữ liệu huấn luyện và kiến trúc, nên kết quả chỉ cho thấy độ nhạy theo mô hình. Không dùng API trả phí nếu chưa có phép. Ưu tiên phép thử khẩu ngữ nếu chỉ đủ thời gian cho một phép. Các câu gốc thuộc tập dev đã dùng để chọn cấu hình, vì vậy đây là phân tích thăm dò. Hai phép thử là phần mở rộng sau khi hoàn tất bản thảo; chỉ đưa số liệu vào Word khi có bản ghi thực và rà điều kiện nghiên cứu.

- **Điều kiện qua mốc:** người đọc phân biệt được BM25 trong phép đo sinh với hybrid của console, top 1 với top 2 và kết quả kỹ thuật với đánh giá của con người. AC-G02/L04/R05, RV-01/RV-07/RV-09.

### Phiên 4 — Kiểm tra bản nộp

- [ ] Soạn tóm tắt 150–200 từ gồm bài toán, dữ liệu, phương pháp, một kết quả và giới hạn; thêm từ khóa, 3–4 đóng góp có bằng chứng (nguồn/nhãn nháp, truy vết, so sánh, phân tích lỗi), danh mục hình/bảng tự cập nhật và bảng thuật ngữ ngắn. Đối chiếu yêu cầu ngôn ngữ bìa với mẫu của khoa trước khi đổi tên trường/khoa; ưu tiên tiếng Việt nhất quán cho nội dung sinh viên tự viết.

- [ ] Trong phụ lục chép nguyên văn trường instruction và mẫu thông điệp người dùng của runner thực nghiệm, quy tắc [S1]… và một đầu vào tái dựng có kiểm chứng. Ghi chat_options, Ollama 0.40.19 và toàn bộ digest mô hình từ report/06. Prompt của console đối chiếu riêng với rag_study/rag_answer.py.

- [ ] Rà thuật ngữ ở lần dùng đầu; thống nhất “đoạn”, “phần chồng lấn”, “tập phát triển”, “truy xuất”, “sinh câu trả lời”. Mỗi đoạn giải thích một ý; chỉ giữ công thức và hình khi có diễn giải nghiệp vụ.
- [ ] So Word trước/sau theo từng bảng và giá trị; kiểm tra số chương/mục, số hình, số bảng, tài liệu tham khảo, mục lục và footer. Cập nhật mục lục, xuất tạm PDF, rà từng trang. Chú thích bảng dưới bảng bằng Heading 5, chú thích hình Heading 6, số trang dưới phải.
- [ ] Ghi vào TIEN_DO phần đã sửa và phần còn mở. Nhắc người dùng đọc thử Q09 từ đầu đến cuối, test câu đơn lớn, băng keo đã bóc bao và câu thiếu đơn giá; đối chiếu nguồn bằng /nguon S1. Việc chạy 16 câu test chính thức vẫn chờ duyệt nhãn, chia tập và tiêu chí chấm. Không mở thêm benchmark chỉ để hoàn thiện hình.

Sau mỗi phiên, cập nhật TIEN_DO.md, đối chiếu docs/TIEU_CHI_NGHIEM_THU.md và docs/RUI_RO.md. Ghi phiên bản mã, cấu hình và nguồn cho mọi phép đo mới. Phân biệt kiểm thử phần mềm, phép đo dev và đánh giá trên bộ đã duyệt.
