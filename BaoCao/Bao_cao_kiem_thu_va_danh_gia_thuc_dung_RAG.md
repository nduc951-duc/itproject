# Báo cáo kiểm thử và đánh giá mức độ thực dụng của đề tài “Tìm hiểu Retrieval Augmented Generation (RAG)”

**Ngày đánh giá: 28/11/2026.** Đối tượng kiểm tra là bản console trên máy dự án, chạy từ `Chay-RAG.cmd`. Mục tiêu là xác định sản phẩm làm được gì khi người dùng tự hỏi, phần nào đủ bằng chứng để trình bày với giảng viên và thí nghiệm nào còn thiếu.

**Kết luận:** Có thể dùng bản hiện tại để minh họa trực tiếp luồng Markdown/TXT → chunk → truy xuất → trả lời có trích dẫn. Đối với tra cứu nội bộ, sản phẩm phù hợp thử có người kiểm tra nguồn trên máy đã cấu hình. Khả năng bàn giao sang máy khác, độ trung thực của từng phát biểu và hiệu quả trên kho nhiều tài liệu còn thiếu bằng chứng. Yêu cầu học thuật được đáp ứng rõ nhất ở phần tổ chức dữ liệu, truy vết và phép đo kỹ thuật chunking. Các kết luận lựa chọn model tiếng Việt, index, re-ranker và xử lý tài liệu có hình cần thêm đối chứng.

## 1. Cách kiểm tra và phân công độc lập

- Phiên chính chạy lại toàn bộ test engine, thực hiện năm tình huống qua launcher Windows, lưu câu nhập, đầu ra, mã thoát, thời gian từng tiến trình, phiên bản và checksum. Đối chiếu câu trả lời với chính sách giả lập.
- Reviewer kỹ thuật đọc mã và log để tìm sai lệch im lặng, phụ thuộc môi trường và khó khăn người dùng gặp khi kiểm tra căn cứ. Reviewer học thuật rà mẫu số, nhãn, biến kiểm soát, khả năng khái quát và yêu cầu của giảng viên. Hai lượt review chỉ đọc và thực hiện tuần tự trên cùng bộ bằng chứng đã khóa. Reviewer không thay người duyệt nhãn.
- Phạm vi kiểm thử gồm unit/integration trong repo, smoke console trên máy hiện tại và phân tích lại artifact dev đã có. Không mở tập test nghiên cứu. Trạng thái “đúng” dưới đây chỉ áp dụng cho hành vi được nêu ở từng dòng. Checklist AC là checklist nội bộ của đề tài; giảng viên quyết định nghiệm thu cuối cùng. [Scope và SHA-256](../report/experiments/product-audit-v1/scope.txt) · [Tiêu chí hiện hành](../docs/TIEU_CHI_NGHIEM_THU.md)

## 2. Kết quả kiểm thử mới

**Môi trường và cấu hình.** Windows, engine trong worktree `.worktrees/chunk-strategy-child`, Python của dự án, Ollama local, BGE-M3 và Qwen3 4B. Chỉ mục mẫu gồm một file Markdown, tám chunk và vector 1.024 chiều. Console dùng hybrid top 5. Digest model, SQLite, mã nguồn và thông tin Python/OS của lần chạy nằm trong [bản ghi máy đọc được](../report/experiments/product-audit-v1/console-verified.json).

**Bộ tự động:** chạy `python -W error::ResourceWarning -m unittest discover -s tests -v` từ worktree, với site-packages tương ứng. Kết quả **232 test đạt trong 3,375 giây**. Trong đó có 25 test CLI, 14 test chunking E5, 12 test index, 9 test retriever và 15 test bằng chứng nguồn. Các kiểm tra bao gồm phát hiện index cũ, không thay index đang dùng bằng vector sai số chiều, xử lý tokenizer có truncation và kiểm tra mã đoạn trích. Test dùng fixture hoặc client mô phỏng chỉ xác nhận hợp đồng mã. Kết quả model thật nằm ở bảng sau. [Log chi tiết từng test](../report/experiments/product-audit-v1/suite.txt)

| Ca kiểm tra | Điều mong đợi | Quan sát được | Đánh giá |
|---|---|---|---|
| Khởi động mặc định, nhập dòng trống rồi hỏi hai câu liên tiếp | Bỏ qua dòng trống, trả lời theo tài liệu, thoát bằng /thoat | Phiên hoàn thành, mã 0. Hai câu và chi tiết chất lượng được phân tích bên dưới. | Đạt luồng thao tác |
| Truyền file Markdown riêng | Mở đúng tài liệu được chỉ định | Hiện ocr_quality.md, nhận lệnh thoát, mã 0 | Đạt khâu mở file; chưa chấm câu trả lời trên file này |
| Truyền bản báo cáo DOCX | Báo định dạng hỗ trợ và dừng có kiểm soát | Yêu cầu chọn Markdown/TXT, mã 1 | Đạt xử lý đầu vào sai |
| Truyền đường dẫn TXT không tồn tại | Báo lỗi thay vì vào phiên hỏi đáp | Mã 1 và WinError 2 kèm đường dẫn | Đạt logic; thông báo kỹ thuật còn khó đọc |
| Kết thúc stdin ngay sau khi khởi động | Phiên kết thúc sạch | Hiện lời nhắc rồi thoát, mã 0 | Đạt |

Hai câu được chọn để kiểm tra **áp dụng ngoại lệ** và **từ chối đúng phạm vi**:

1. **Tuýp silicone đã mở, mới nhận hôm qua.** Mong đợi từ chính sách: yêu cầu đổi do chọn nhầm màu nằm trong bảy ngày, nhưng tuýp phải nguyên niêm phong. App kết luận đúng là không đủ điều kiện đổi và dẫn đúng mục [S2]. Tuy nhiên, câu giải thích ghép thêm điều kiện “cuộn băng keo còn nguyên bao” vào cùng câu. Với khách chỉ hỏi silicone, cách diễn đạt khiến người đọc có thể tưởng phải thỏa cả hai điều kiện. Khi chấm phải tách *kết luận đúng* khỏi *áp dụng đúng điều kiện cho đúng sản phẩm*.
2. **Phí giao thêm ổ cắm đến Đà Lạt.** Chính sách không có biểu phí theo địa phương. App báo thiếu bằng chứng, không đoán một số tiền. Nó liệt kê năm nguồn, trong đó có tiêu đề chung. Đáp án phù hợp; danh sách nguồn dài làm tăng công kiểm tra. Một lần từ chối đúng chưa cho biết tỷ lệ từ chối nhầm trên các câu thực sự có đáp án.

Cả phiên hai câu mất **19,394 giây** tính từ mở đến thoát; mở file Markdown riêng rồi thoát mất **0,820 giây**. Đây là thời gian quan sát một lần, bao gồm khởi động và I/O. Muốn báo p50/p95 cần đo nhiều lượt, ghi riêng thời gian truy xuất và sinh, khai báo model đang nóng hay lạnh. Lần gọi thử ban đầu dùng tên batch thiếu tiền tố đường dẫn đã thất bại ở trình chạy kiểm thử; bảng chỉ dùng lần gọi đúng `.\Chay-RAG.cmd`. [Log lần chạy đúng](../report/experiments/product-audit-v1/console-verified.json) · [Chính sách đối chiếu](../data/corpus-examples/cua-hang-gia-dinh-v2/chinh-sach-mua-hang.md)

## 3. Đối chiếu từng yêu cầu của giảng viên

| Giảng viên cần biết | Bằng chứng có thể bảo vệ ngay | Khoảng trống để kết luận | Mã AC |
|---|---|---|---|
| Đề tài RAG tổng quát, console thể hiện hiểu từng khâu | Có launcher, ví dụ TXT/Markdown và luồng nguồn → chunk → index → top k → câu trả lời. Sinh viên có thể giải thích phần tự cài và phần gọi model. | Console cần cho xem chính đoạn đã chọn để tự kiểm tra ngay khi demo. | G04, E01, L04 |
| Document Class, Chunk và chuyển đổi | Document có phiên bản nguồn; Block có cấu trúc; Chunk có nhiều source span và truy ngược offset. Ví dụ [150,345) đối chiếu được với điều khoản đổi màu. | Quy tắc TXT/Markdown chưa chứng minh được truy vết page/bbox của PDF. | P01–P03 |
| Tài liệu có hình, bảng, scan | Đã nêu cách phân luồng native/OCR, CER/WER, đánh giá quan hệ hàng–cột và hình–caption. | Thiếu trang chuẩn và số đo thực tế, kể cả lỗi nhận đúng chữ nhưng gắn sai ô. | P04–P07 |
| Thuật toán chunking, khi nào dùng, ưu nhược bằng số | Bốn thuật toán × hai ngân sách × hai mức overlap. Với cap 256 đơn vị khoảng trắng, 10/43 chunk theo đoạn và 14/40 cửa sổ vượt 512 token E5. | Bộ chính sách ngắn khiến hai cách chia thu toàn văn vào một chunk. Cần văn bản dài, đoạn gây nhiễu và cùng ngân sách context khi so retrieval. | C01–C06, L03 |
| Embedding nào phù hợp tiếng Việt | BGE-M3 chạy local; báo cáo đã tách điểm VN-MTEB công bố khỏi kết quả của dự án. | Thiếu so trực tiếp model chuyên tiếng Việt và đa ngôn ngữ, theo nhóm diễn đạt lại, có/không dấu và mã sản phẩm. | B01–B03 |
| Vector store, thuật toán retrieval | Có SQLite exact cosine, BM25 và hybrid RRF; có thứ hạng từng câu. | SQLite là cách lưu; một backend chạy được chưa chứng minh lợi ích của ANN. Thiếu so exact–HNSW/IVF theo kích thước, độ trễ, RAM và độ phủ láng giềng. | V01–V04, T01–T02 |
| Re-ranker hữu ích lúc nào | Đã có lỗi minh họa dense tìm tiêu đề trước đoạn điều kiện. Đây là ứng viên tốt để kiểm tra xếp hạng lại. | Chưa chạy cross-encoder trên cùng danh sách ứng viên để đo được/mất và chi phí. | T03–T04 |
| Đánh giá độ chính xác toàn hệ thống | Đã tách tìm đủ bằng chứng, tính đúng, đủ ý, trích dẫn và từ chối. Có ví dụ thật cho hai hướng trả lời/từ chối. | Thiếu nhãn độc lập, đối chứng no-RAG/oracle và kiểm tra cuối trên tập khóa. Chưa có accuracy đại diện để báo. | D02–D09, E02–E06 |

**Cách đọc số top 1.** Trên cùng tám chunk, BM25 đủ bằng chứng cho **4/4**, dense **2/4**, hybrid **3/4**; đến top 2 cả ba đạt 4/4. Mẫu số là bốn câu có đáp án thuộc ba nhóm nội dung. Một câu thay đổi làm tỷ lệ đổi 25 điểm phần trăm; hai câu đổi hàng còn dùng chung chính sách. Với cấu hình chỉ trả một chunk chứa toàn văn, lấy đúng chunk cho biết rất ít về chất lượng xếp hạng. Đây là lý do có thể trình bày **lỗi cụ thể** nhưng chưa chọn “thuật toán tốt nhất”. [Bảng xếp hạng thô](../report/experiments/store-retrieval-dev-v1/results.json) · [So sánh chunking](../report/experiments/store-policy-dev-v1/README.md)

## 4. Vấn đề đặt ra khi dùng thật và cách kiểm chứng sau sửa

| Ưu tiên | Phát hiện và ảnh hưởng | Cải tiến, điều kiện kiểm tra |
|---|---|---|
| Cao — toàn vẹn chỉ mục | Cấu hình cache lưu tag embedding. Khi `bge-m3:latest` trỏ sang digest mới cùng số chiều, chương trình có thể dùng vector tài liệu cũ với vector câu hỏi mới. Đây là rủi ro xác định bằng đọc mã; lần kiểm thử này không thay model trên máy. [rag_index.py](../.worktrees/chunk-strategy-child/rag_study/rag_index.py#L94) | Lưu digest khi build, so lại trước khi dùng index. Test cùng tag + cùng chiều + digest khác phải báo index cũ trước khi tìm. AC-R02/R08, RV-02. |
| Cao — bằng chứng để nghiệm thu | Năm câu dev đều mang nhãn máy đọc draft. Chỉ mục một file ít có đoạn gây nhiễu. Một câu đã được người dùng duyệt nội dung đáp án nhưng bộ neo ký tự và các tập thay thế chưa được duyệt đầy đủ. | Đưa nhiều chính sách tương tự nhưng quy định khác nhau vào cùng kho; khóa nguồn, duyệt bằng chứng và nhóm paraphrase trước khi mở test. AC-D02/D05/D08/D09, RV-01/RV-09. |
| Vừa — kiểm chứng câu trả lời | Console chỉ hiện tên file và heading. Ở câu phí giao hàng, hai citation cùng hiện một heading, người dùng khó biết chúng khác nhau ở đâu. [hoi_dap.py](../scripts/hoi_dap.py#L75) | Cho nhập lệnh xem S1/S2, hiển thị đoạn nguyên văn, ID, vị trí nguồn. Test hai đoạn chung tiêu đề; người dùng phải phân biệt được bằng chính console. AC-G04/E01, RV-07. |
| Vừa — lẫn điều kiện và trích dẫn | Trả đúng kết luận về tuýp keo nhưng diễn giải thêm điều kiện sản phẩm khác. Kiểm tra mã [S2] hợp lệ không bắt được việc gán nhầm chủ thể. | Tạo nhóm câu cùng điều khoản có hai đối tượng. Chấm riêng sản phẩm, điều kiện, thời hạn và đơn vị. So lỗi trước/sau khi bảo toàn cấu trúc điều kiện; tránh sửa prompt dựa trên test cuối. AC-E03/E04, RV-07. |
| Vừa — bàn giao và replay | Launcher cần mã và site-packages trong worktree cùng tokenizer local. Runner retrieval đọc SQLite hiện hành; ghi hash hiện hành chưa xác nhận đó là đúng hash kỳ vọng của lần chạy cũ. [Launcher](../Chay-RAG.cmd) · [Runner](../report/experiments/store-retrieval-dev-v1/replay.py) | Thử cài từ checkout mới; xác minh snapshot, DB và model theo manifest trước replay. Nếu digest khác, dừng và báo thành phần khác. AC-R01/R02/R06, RV-02. |
| Sau khi mở rộng kho — hiệu năng | Nhánh BM25 đọc toàn bộ inventory bằng exact vector search rồi dựng lại BM25 mỗi truy vấn; hybrid đã chạy thêm một lần dense. Chi phí tăng theo kho. Chưa đo độ chậm ở tải thực. [rag_retrieval.py](../.worktrees/chunk-strategy-child/rag_study/rag_retrieval.py#L79) | Đọc trực tiếp văn bản hoặc cache BM25 theo fingerprint. So thứ hạng trước/sau và đo truy vấn lặp trên ít nhất hai kích thước kho. AC-V03/V04/T02, RV-07. |

## 5. Mức độ thực dụng theo người sử dụng

| Tình huống | Đánh giá | Lý do |
|---|---|---|
| Sinh viên giải thích pipeline trực tiếp với thầy | Dùng được trên máy hiện tại | Có console, bằng chứng nguồn, so sánh định lượng và trường hợp tìm đúng tiêu đề nhưng thiếu điều kiện. Cần mở artifact để xem chi tiết đoạn. |
| Một người tra cứu chính sách ngắn dạng Markdown/TXT | Dùng thử được khi có người đối chiếu | Đọc được file riêng, trả lời được quy định và có thể từ chối ngoài phạm vi. Lỗi lẫn điều kiện đã xuất hiện ngay trong kiểm tra thực tế. |
| Một nhóm khác tự cài trên máy mới | Chưa xác nhận | Thiếu lần cài sạch có người khác chạy lại; máy hiện tại có sẵn Ollama, model, tokenizer và worktree. |
| Tra cứu nhiều tài liệu scan/bảng hoặc sử dụng làm căn cứ ra quyết định | Chưa đủ bằng chứng | Thiếu đầu vào đa định dạng đã đánh giá, phép đo quy mô lớn, chất lượng citation cấp mệnh đề và tỷ lệ sai trên dữ liệu đại diện. |

## 6. Các cải tiến đáng làm theo thứ tự

1. **Làm cho kết quả hiện tại kiểm chứng được.** Pin digest embedding trong index và cho người test mở nguyên đoạn bằng chứng từ console. Đầu ra cần có hai kiểm thử hồi quy: đổi digest bị phát hiện; hai chunk chung heading vẫn truy ngược chính xác.
2. **Thiết kế lại tập đánh giá trước khi tăng số mô hình.** Thêm tài liệu gây nhiễu có cùng từ khóa nhưng khác phạm vi, câu cần hai điều kiện, câu gần nghĩa và câu thật sự ngoài phạm vi. Người duyệt kiểm tra toàn nguồn, ghi tập bằng chứng thay thế. Khóa nhóm câu cùng chủ đề vào cùng split. So chunking theo cả top k và ngân sách token context; báo số đếm theo câu trước khi tổng hợp.
3. **Đối chứng embedding và chỉ mục.** Giữ chung lát văn bản, prefix đúng model, gold và exact search; so ít nhất một model chuyên tiếng Việt với các model đa ngôn ngữ. Ghi thời gian encode, bộ nhớ, mức cắt ngắn và truy xuất theo nhóm câu. Sau khi khóa embedding, giữ nguyên vector để so exact với ANN; đối chiếu recall theo láng giềng exact và recall bằng chứng theo người duyệt.
4. **Đo đóng góp của re-ranker và generator.** Lưu cùng candidate pool cho hai nhánh, giữ cutoff/context budget. Báo trần chất lượng khi ứng viên đã thiếu bằng chứng, số trường hợp reranker đẩy đúng lên hoặc sai xuống, latency tăng thêm. Với generator, so không RAG, RAG thường và context chuẩn; chấm đúng, đủ, bám nguồn, từ chối sai và từ chối đúng. Người chấm dùng cùng rubric.
5. **Khép phần tài liệu có hình.** Chọn trang có quyền dùng, gồm chữ native, scan khó, bảng và chú thích hình. Lập bản chép và cấu trúc chuẩn. So hai đường chuyển đổi trên cùng trang bằng CER/WER, lỗi số/dấu, ô bảng và thứ tự đọc; giữ cùng bộ tìm kiếm để xem lỗi chuyển đổi nào thực sự làm mất đáp án.

**Quyết định bàn giao:** có thể demo console ngay với phạm vi đã ghi. Để trình bày là nghiên cứu đánh giá đầy đủ theo yêu cầu giảng viên, các ưu tiên về dữ liệu và đối chứng vẫn là công việc thực nghiệm còn mở. Báo cáo này không thay đổi nhãn, triển khai các cải tiến hoặc đóng thêm tiêu chí nghiệm thu. [Báo cáo đề tài Word](Bao_cao_Tim_hieu_RAG_v2.docx) · [Tài liệu bảo vệ](12_cau_hoi_bao_ve_RAG.md)
