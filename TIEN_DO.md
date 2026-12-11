## 07/12/2026 — Làm rõ phạm vi báo cáo: so sánh lựa chọn RAG

Người dùng yêu cầu báo cáo tập trung sâu hơn vào lý do chọn các cấu hình RAG và kiểm tra bằng phép đo hiệu quả: chiến lược chunking, overlap, cosine similarity, lựa chọn RAG so với cách làm gần giống, và phân tích từ kết quả. Định dạng trang cần ở góc dưới bên phải. Chưa sửa Word, chưa chạy benchmark.

Đối chiếu báo cáo hiện tại với code và artifact: chunking có phép đo dev trên một chính sách giả lập/năm câu hỏi, trong đó bốn câu có đáp án và nhãn còn nháp; kết quả 4/4 giống nhau nên chưa phân biệt được phương pháp. Dense retrieval hiện xếp hạng exact cosine theo top-k; code không đặt ngưỡng cosine tuyệt đối. BM25/dense/hybrid có so sánh dev nhỏ; chưa có reranker, ANN/HNSW/IVF hoặc đối chứng generator đủ điều kiện. Nhãn gold chưa được duyệt độc lập; PDF/OCR/bảng/hình chưa có tập trang chuẩn. Xem AC-C02–C05, AC-B01–B03, AC-V01–V04, AC-T02–T04, AC-E02–E06, AC-L02–L04; RV-01/RV-07/RV-08/RV-09/RV-10 còn mở.

Người dùng bổ sung ưu tiên: cần nghiên cứu thực nghiệm vừa sức để kịp nộp, không dừng ở minh họa. Sau đó người dùng xác nhận miền nghiên cứu phải giữ là chính sách mua hàng của cửa hàng giả định. Đính chính: không dùng pilot Wikipedia về AI làm corpus chính. Bộ cửa hàng hiện có một tài liệu v2 và năm câu dev draft; một đáp án hư hỏng đã được người dùng xác nhận ở tài liệu quyết định, nhưng chưa duyệt cả bộ nhãn. Artifact chunking v1 trên một file/năm câu cho bốn chiến lược cùng đạt 4/4 câu có đáp án ở top 1; đây là preview quá nhỏ, không phân biệt được phương pháp. Muốn có phép thử chunking/retrieval đủ ý nghĩa cần giữ miền cửa hàng giả định, tăng độ phong phú có kiểm soát của chính sách và bộ câu hỏi, rồi người dùng rà đáp án/neo; không dùng nhãn nháp làm benchmark.

Hướng thiết kế gọn đang cân nhắc: (1) mở rộng cùng một cửa hàng giả định thành corpus chính sách đủ đa dạng về điều kiện/ngoại lệ, (2) so một số chiến lược chunking/kích thước/overlap, (3) BM25 so dense exact cosine so hybrid, (4) đối chứng end-to-end giới hạn giữa LLM không truy xuất và RAG có nguồn, có oracle context nếu thời gian cho phép. So chất lượng bằng độ phủ bằng chứng/đáp án/trích dẫn/từ chối; so hiệu quả bằng thời gian lập chỉ mục, kích thước và latency lặp. Mô tả fine-tuning/long-context bằng lý thuyết nếu chạy thực nghiệm vượt thời gian. Ngưỡng cosine chỉ thêm nếu nghiên cứu quyết định chặn/từ chối theo điểm; hệ thống hiện chỉ xếp hạng top-k. Quy mô corpus, câu hỏi, cấu hình và test cần người dùng duyệt trước benchmark chính thức.

Điều cần hiểu trước mốc tiếp theo: top-k cosine khác với ngưỡng chấp nhận/trả lời; chất lượng retrieval phải tách khỏi độ trễ, bộ nhớ và chi phí; kết quả dev nhỏ không chứng minh hệ thống RAG tốt hơn mọi phương án. Bước tiếp là thiết kế bản mở rộng corpus chính sách giả định và bộ câu hỏi vừa sức, sau đó trình người dùng duyệt phạm vi trước khi tạo/duyệt nhãn. Không tự mở test hoặc benchmark chính thức.

## 07/12/2026 — Rà báo cáo theo miền chính sách mua hàng giả định

Đã đọc lại báo cáo Word v2, phương pháp, tiêu chí, luồng code, corpus/run cửa hàng và sổ rủi ro. Mạch sáu chương đã có nền tốt để giải thích RAG, nhưng chương kết quả hiện nghiêng về demo/dev hơn là một nghiên cứu so sánh đủ sức bảo vệ lựa chọn cấu hình. Corpus hiện là một Markdown 851 ký tự với ba nhóm quy tắc; năm câu hỏi (4 trả lời được, 1 ngoài phạm vi) đều còn draft trong JSONL. Một đáp án đã được người dùng xác nhận riêng; không coi toàn bộ nhãn đã duyệt.

Bằng chứng hiện có: bốn chiến lược × hai ngân sách E5 × hai mức overlap trên một file cho cùng 4/4 câu có bằng chứng ở top 1; một số strategy tạo một chunk chứa gần/toàn văn. So BM25/dense/hybrid trên cùng tình huống cho thấy khác biệt ở top 1 (4/4, 2/4, 3/4) và hội tụ ở top 2 (4/4); cỡ mẫu/nhãn nháp chưa cho phép kết luận ưu thế. Console smoke và timing model không thay generation benchmark. M31/M33 trên sáu tài liệu khác là kết quả cấu trúc, không phải đánh giá chính sách mua hàng. Code dense dùng exact cosine để xếp hạng top-k, chưa có score threshold. DOCX có số trang field; vị trí góc dưới bên phải cần xác nhận khi render cuối. Chú thích bảng hiện ở trước bảng và style hình/bảng chưa theo yêu cầu mới.

Để nộp như một bài tìm hiểu RAG có thực nghiệm vừa sức, cần bổ sung câu hỏi nghiên cứu gắn với chính sách giả định; mở rộng có kiểm soát corpus/câu hỏi hoặc giới hạn rõ kết luận; rà người dùng đáp án/evidence/answerability; khóa split và phép đo; so chunking/overlap, BM25/dense/hybrid và tối thiểu no-context vs RAG/oracle nếu chạy generation. Đo quality tách latency/index size, và ghi lỗi cụ thể. Không nhất thiết triển khai OCR, ANN, reranker hay fine-tuning nếu không nằm trong câu hỏi trọng tâm. AC-D02/D04/D05/D06, AC-C02–C05, AC-T02–T04, AC-E02–E06, AC-L02–L04 và AC-R02/R05 còn liên quan; RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 vẫn mở. Chưa sửa Word, chưa chạy test/benchmark; bước kế là cùng người dùng chốt quy mô và thiết kế phần so sánh trước khi thay nội dung.

## 07/12/2026 — Bổ sung kế hoạch nộp bài theo miền chính sách cửa hàng giả định

Đã bổ sung vào kế hoạch nghiên cứu hiện có `docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md`, không tạo file mới. Bổ sung chốt miền cửa hàng giả định; ghi baseline và giới hạn của corpus v2; xác định ba RQ về chunking/overlap, BM25-dense-hybrid và chất lượng đầu cuối; chia việc thành các phiên có cổng người dùng duyệt corpus/nhãn/protocol; thêm phép đo quality/efficiency, cách xử lý cosine top-k so với score threshold, yêu cầu dẫn nguồn, viết lại báo cáo và định dạng Word. Đã để OCR/ANN/fine-tuning/reranker làm nhánh ngoài phạm vi chính để tập trung tiến độ nộp.

Điều cần hiểu: cấu hình nhiều hơn không đảm bảo thí nghiệm tốt hơn; cần giữ cùng corpus/câu hỏi/ground truth khi đối chiếu và chỉ thay đúng yếu tố đang nghiên cứu. Rủi ro chưa đổi: corpus một file/năm câu hỏi còn quá nhỏ, toàn bộ nhãn JSONL còn draft, benchmark và generation evaluation chưa đủ điều kiện. AC-D02/D04/D05, AC-C02–C05, AC-T02–T04, AC-E02–E06, AC-L02–L04 và AC-R02/R05 còn mở; RV-01/RV-02/RV-07/RV-09/RV-10 còn mở. Không sửa Word, không tạo dữ liệu mới, không chạy test/benchmark. Bước tiếp: người dùng duyệt hướng corpus và bộ câu hỏi trước khi tạo một phiên bản dữ liệu mới.

## Console — Phản hồi khi chờ Ollama

Tái hiện câu “tôi nên hỏi gì”: bản trước im lặng tới khi nhận cả đáp án. Launcher hiện thông báo ngay khi nhận câu hỏi, sau đó in phần nội dung khi Ollama sinh. Lần đo sau sửa: chữ trả lời đầu tiên sau 21,185 giây, cả phiên 21,753 giây. [Lệnh, cấu hình và kết quả](report/console-stream-verified.json). 239/239 test đạt, gồm kiểm tra không hiển thị trường thinking và phát hiện stream bị ngắt. Reviewer xác nhận phần phản hồi người dùng; chưa đo hiệu năng lặp hoặc xác định nguyên nhân phiên cụ thể trên màn hình người dùng. AC-G04/R05; RV-02 còn mở.

## 28/11/2026 — Sửa console và kiểm thử lặp

[Nhật ký kiểm thử Markdown](report/experiments/console-fixes-v1/README.md). Tích hợp engine vào repo gốc, pin digest model, cache BM25, mở nguồn bằng /nguon, sửa diễn đạt lẫn sản phẩm và bổ sung replay từ snapshot. Ba test fail trước sửa, 237 test đạt ở bản cuối; hai phiên hỏi thật với Ollama. AC-G04/E01/R02/R06/R08 có thêm bằng chứng phần mềm. Cần phân biệt đo BM25 trên fixture với thời gian trả lời end-to-end. RV-02 còn giới hạn máy/Python; RV-01/RV-07/RV-08 còn mở. Các lần kiểm thử tiếp theo ghi Markdown. Chỉ tạo Word khi người dùng yêu cầu báo cáo theo mẫu.

## 28/11/2026 — Kiểm thử và đánh giá thực dụng

[Báo cáo Word](BaoCao/Bao_cao_kiem_thu_va_danh_gia_thuc_dung_RAG.docx) và [bản Markdown có đường dẫn bằng chứng](BaoCao/Bao_cao_kiem_thu_va_danh_gia_thuc_dung_RAG.md). Hai reviewer độc lập đọc tuần tự cùng scope. Chạy lại 232 test và năm tình huống launcher; model áp dụng đúng ngoại lệ tuýp keo đã mở nhưng đưa thêm điều kiện của băng keo. Bằng chứng trong report/experiments/product-audit-v1. Phân biệt xử lý thao tác, độ đúng của kết luận và độ chính xác của từng điều kiện. AC-E03/R02/R06/R08/L04 còn mở; ưu tiên kiểm tra digest embedding khi dùng cache, hiển thị nguyên đoạn bằng chứng và khóa dữ liệu/nhãn trước đối chứng. Không nghiệm thu nghiên cứu từ kết quả smoke.

## 28/11/2026 — Tài liệu 12 câu hỏi bảo vệ

[12 câu hỏi, thông số và ví dụ](BaoCao/12_cau_hoi_bao_ve_RAG.md) giải thích từ Document đến chấm câu trả lời, phân biệt số cấu hình, số đo dev và số công bố. Đã kiểm tra 12 mục, đích liên kết nội bộ và đối chiếu số liệu với artifact; reviewer PASS WITH OPEN ITEMS. Tài liệu phục vụ AC-L01–L04. Bước tiếp cho nghiệm thu là đối chứng trên nguồn và nhãn được duyệt; RV-01/RV-02/RV-07/RV-08 còn mở.

## 28/11/2026 — So sánh retrieval trong chương 4

[Word v2, mục 4.4](BaoCao/Bao_cao_Tim_hieu_RAG_v2.docx) và [kết quả từng truy vấn](report/experiments/store-retrieval-dev-v1/results.json). Giữ cố định một file, tám chunk, câu hỏi, neo và top 5. Đủ bằng chứng ở top 1: BM25 4/4, dense 2/4, hybrid 3/4; ở top 2 cả ba đạt 4/4. Truy vấn đổi mẫu ổ điện minh họa tiêu đề có thể được xếp cao hơn đoạn nêu điều kiện. Reviewer đối chiếu 15 hàng, bảng và mục lục. Đã lưu bản mã và index đúng checksum trong replay-inputs.zip sau review. Cần Ollama/BGE-M3 đúng digest để tái chạy. Bước tiếp theo theo kế hoạch là đối chứng trên dữ liệu được duyệt; AC-T/AC-M/R02/R05 vẫn mở.

## 28/11/2026 — Báo cáo Word theo mẫu

[Báo cáo 6 chương](BaoCao/Bao_cao_Tim_hieu_RAG.docx) gồm 12 trang, 5 bảng, mục lục tự động; đã kiểm tra bằng Word. Reviewer xác nhận định dạng mẫu, số liệu M31, dev và kết quả console. Đã bổ sung cách đọc bảng embedding theo Bảng 3 VN-MTEB (15 bộ retrieval, trung bình chỉ số chính tính theo %, dữ liệu dịch). AC-G02/L03 có thêm bằng chứng trình bày. Cần hiểu ranh giới giữa kết quả công bố, kết quả dev và benchmark. RV-01/RV-07/RV-08 còn mở cho nhãn, so sánh thành phần, PDF/OCR và nghiệm thu nghiên cứu.

## 28/11/2026 — Bản console test tay trên máy dự án

Mở Chay-RAG.cmd để nhập nhiều câu độc lập hoặc truyền file Markdown/TXT riêng. Launcher dùng engine, tokenizer, hai model Ollama và môi trường sẵn có trên máy. App lập/kiểm tra index và lấy nguồn mới theo từng câu. Kiểm tra trực tiếp: hai câu liên tiếp, một câu đủ nguồn và một câu hỏi giá ngoài tài liệu, thoát bằng /thoat; đã mở thêm file ocr_quality.md. Bộ kiểm thử engine 232/232 đạt. [Đầu vào và kết quả cuối](report/console-interactive-final.txt).

Reviewer nêu hai finding về trạng thái thiếu trích dẫn và metadata phiên. Đã bổ sung thông báo, kiểm tra nhánh này bằng phản hồi mô phỏng, ghi lệnh/câu hỏi/hash vào log và chạy lại launcher. AC-E01/R05 có thêm bằng chứng vận hành. Bước tiếp là người dùng test tay. RV-02/RV-07 còn mở với môi trường sạch và đánh giá độ đúng/trích dẫn trên bộ dữ liệu được duyệt.

## 28/11/2026 — Bước 2–4: dữ liệu dev, truy vết Markdown và bảng chunking

Từ một tài liệu tự xây dựng, đã lưu 5 câu dev thuộc 4 nhóm, 4 có đáp án và 1 ngoài phạm vi. Validator đối chiếu được hash/quote/offset. Chạy BM25 trên 16 cấu hình chunk theo E5; hai lần chạy độc lập bằng cùng môi trường cho JSON trùng SHA-256. Hai chiến lược tạo 1 chunk, hai chiến lược tạo 8 chunk. Cả bốn cách đều đủ neo ở top 1 trên 4/4 câu có đáp án. Một chunk có thể chứa cả tài liệu nên kết quả chưa phân biệt chất lượng xếp hạng. [Bằng chứng số liệu](report/experiments/store-policy-dev-v1/README.md), [Word v2](BaoCao/Tim_hieu_RAG_v2.docx).

Reviewer xác nhận tĩnh 30 checksum và bảng số liệu, PASS WITH OPEN ITEMS. Đã bổ sung source-snapshot.zip và environment.json cạnh results.json theo finding AC-R01/R02/R05. Các bước còn thiếu gồm rà nhãn/độ phủ và chia tập theo nhóm (AC-D), chuẩn đối chứng PDF/scan/bảng/hình (AC-P), benchmark chunking, embedding, index, retrieval và re-ranking (AC-C/B/V/T), chấm câu trả lời (AC-E) và tái lập/nghiệm thu báo cáo. Bước kế tiếp theo kế hoạch là hoàn thiện corpus và chuẩn bằng chứng trước đánh giá chính thức. Chưa đóng thêm AC.

## 28/11/2026 — Console RAG trên chính sách cửa hàng v2

Trong worktree chunk-strategy-child, rag-index đã nhận manifest kho tài liệu mới có một file. Chạy E5 chunking, BGE-M3, SQLite, hybrid top 5 và Qwen3 4B tạo câu trả lời từ nguồn. Cần hiểu truy xuất chọn đoạn trước, sau đó model dùng đoạn đó để sinh câu trả lời. Một tài liệu tạo 8 chunk; đoạn đúng đứng thứ nhất trong truy vấn về đổi màu đèn sau đóng gói. [Output](report/store-policy-v2-smoke.txt) và [lệnh, phiên bản, fingerprint](report/store-policy-v2-run.txt). Bộ kiểm thử 232/232 đạt. Không dùng bộ đáp án để lập index.

Review PASS WITH OPEN ITEMS. Đã bổ sung metadata tái lập theo finding AC-R02/R05, RV-02. Chưa có replay độc lập. Một truy vấn kiểm tra vận hành chưa đủ để nghiệm thu chất lượng. Các mốc đánh giá và rủi ro dữ liệu vẫn mở.

## 28/11/2026 — Đổi nhóm sản phẩm cho ví dụ báo cáo

Dùng [chính sách giả lập v2](data/corpus-examples/cua-hang-gia-dinh-v2/chinh-sach-mua-hang.md) cho ổ điện, bóng đèn, keo silicone, băng keo và đèn âm trần. Người dùng đã [duyệt câu 1 về bóng đèn bị vỡ](docs/duyet-cua-hang-gia-dinh-v2.md). Câu tiếp theo xét điều kiện đổi băng keo khi chọn nhầm khổ.

## 28/11/2026 — Chốt dùng cửa hàng giả định cho ví dụ báo cáo

Người dùng duyệt hướng dùng chính sách tự xây dựng, không tên thương hiệu. [Bộ dữ liệu giả lập v1](data/corpus-examples/cua-hang-gia-dinh-v1/chinh-sach-mua-hang.md) gồm đổi màu, xử lý gạch vỡ và phí giao bù. Dùng bản này cho ví dụ báo cáo. Đã ghi nhận [đáp án câu 1 về điều kiện đổi màu](docs/duyet-cua-hang-gia-dinh-v1.md) do người dùng duyệt. Tiếp theo là câu 2 về gạch vỡ khi giao.

## 28/11/2026 — Chọn ví dụ mua vật liệu xây dựng online

Đã thêm [tài liệu minh họa v1](data/corpus-examples/mua-hang-online-v1/chinh-sach-khieu-nai.md) diễn giải từ quy chế Hoa Sen Home. Bắt đầu bằng câu hỏi về thời hạn phản hồi khiếu nại. Dùng riêng cho học và thử truy xuất; bộ pilot M35 giữ lịch sử 2/6. Tài liệu mới chưa có nhãn được duyệt hoặc benchmark.

## 28/11/2026 — Duyệt đáp án pilot M35

Người dùng đã xác nhận đáp án vi-dev-01 và vi-dev-02. Tiến độ duyệt đáp án 2/6. [Quyết định duyệt](docs/pilot-m35-quyet-dinh.md). Bước tiếp là vi-dev-03 và rà độ phủ bằng chứng trước khi chấm Recall.

## 28/11/2026 — Đã dựng bản thảo báo cáo từ mẫu

[Bản Word](BaoCao/Tim_hieu_RAG.docx) có 8 mục, ví dụ Document–Block–Chunk và kết quả kỹ thuật M31/M33/M34. Word đã mở, cập nhật và lưu mục lục tương ứng trang 3–10. M31 là trạng thái ở sổ chính, M35 ở worktree chunk-strategy-child. Mục đích học là truy ngược từ đoạn được lấy đến dòng nguồn và phân biệt số đo cấu trúc với chất lượng truy xuất.

Reviewer đã rà bản đầu theo [manifest](docs/reviews/2026-11-28-word-scope.md). Đã bổ sung tham số và fingerprint bằng chứng, cập nhật mục lục bằng Word. Bản sửa chưa qua confirmation review. AC-G02/R02/R05 có thêm bằng chứng; AC-L01–L04 còn mở. Bước tiếp là rà nguồn và duyệt pilot, sau đó bổ sung lý thuyết, trích dẫn và bảng thực nghiệm từng chương. RV-01/RV-07/RV-08 còn ảnh hưởng nghiệm thu.

Đã lập [quy trình 9 bước từ M35 đến khi nộp báo cáo](docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md). Mỗi bước có đầu ra, nhóm AC và phần cần viết. Bắt đầu bằng đối chiếu M31/M35 và dựng bản Word từ mẫu.

- **Sản phẩm** là báo cáo Word mang đúng tên “Tìm hiểu Retrieval Augmented Generation (RAG)”. Dùng mẫu [ITProject_Report.docx](BaoCao/ITProject_Report.docx), giữ bố cục và định dạng, chỉ thay nội dung và cập nhật mục lục theo các heading thực tế. App console minh họa từng phần sinh viên đã cài đặt.
- **Mục lục dự kiến** đi từ (1) câu hỏi nghiên cứu và quy trình RAG, (2) chuyển đổi tài liệu và cấu trúc Document–Block–Chunk, (3) chunking, (4) embedding cho tiếng Việt, (5) vector store và chỉ mục, (6) retrieval và re-ranking, đến (7) đánh giá đầu cuối, giới hạn và kết luận.
- Ở chương tài liệu, lần theo một ví dụ từ file nguồn đến chunk, chỉ rõ trường dữ liệu, quan hệ và cách truy ngược trang/vị trí. Với bảng, hình và bản scan, trình bày cách nhận diện, trích xuất, liên kết với văn bản và kiểm tra lỗi.
- Với từng nhóm thuật toán, giải thích nguyên lý, ưu nhược điểm và điều kiện sử dụng. So sánh chunking và các embedding trên cùng corpus và bộ câu hỏi tiếng Việt đã duyệt. Với vector store, retrieval và re-ranker, ghi rõ thành phần được thay đổi, đo chất lượng truy xuất cùng độ trễ và tài nguyên. Đánh giá riêng khả năng tìm đúng bằng chứng (Recall@k, nDCG@k) và chất lượng câu trả lời (đúng đáp án, được nguồn hỗ trợ, trích dẫn đúng).
- **Bước tiếp** là đối chiếu từng chương với [tiêu chí nghiệm thu](docs/TIEU_CHI_NGHIEM_THU.md) và artifact hiện có, viết trước phần đã kiểm chứng. Mỗi bảng số liệu cần ghi phiên bản mã, config, dữ liệu và đường dẫn run. Dùng số M31 cho phân tích độ dài token. Phần so sánh chất lượng và lựa chọn model tiếng Việt chờ gold được duyệt độc lập và thí nghiệm tương ứng.

## Mốc 31 — Hiệu chuẩn kích thước bằng tokenizer E5

**Trạng thái: implementation/report review PASS. Đây là calibration tokenization; chưa phải token-budget chunking hay retrieval benchmark.**

- Theo lựa chọn của người dùng, dùng tokenizer `intfloat/multilingual-e5-base`, revision `ed97393e42a7c4d4fb3309b29b6c66ae9c241205`; chỉ tải `tokenizer.json` 17,082,660 byte, SHA-256 `62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626`. Không tải model weights.
- Bộ đếm tính `passage: ` + chunk text, có special tokens, tắt truncation. `tokenizers==0.23.3` là optional extra; asset nằm trong `data/processed/` bị gitignore.
- [M31 E5 token calibration](report/experiments/e5-token-calibration-v1/README.md) đo 16 cấu hình trên 6 docs, 9,391 source units; không đọc nhãn. Ví dụ whitespace cap 256 cho paragraph-aware: E5 p50 398, p95 669, max 767; 10/43 chunk vượt giới hạn 512. Fixed-window max 792, 14/40 vượt 512. Kết quả cho thấy whitespace cap không tương đương token cap ở corpus này.
- Reviewer xác nhận report/pinned hash/metadata; các finding optional dependency, special-token test và overwrite reproduction đã sửa. Full suite: **146 tests — OK** với optional extra; môi trường base **146 tests — OK, 1 skipped**. Không chạy retrieval/benchmark.
- AC giữ nguyên **3/63 = 4,8%**; calibration không tick AC. UI không sửa.

**Rủi ro còn mở:** RV-01 gold labels chưa được duyệt; RV-07 cần token-budget chunker thật và phương pháp/quality evaluation; RV-09/RV-10 corpus còn nhỏ, có bản dịch/tóm lược pending review. Chưa có kết luận retrieval.

**Tiếp theo:** M32 thêm chunking theo max E5 passage-token budget để các strategy không vượt cap và không silent-truncate; sau đó lặp lại phép đo cấu trúc/tokenization.

---

## Mốc 30 — So sánh cấu trúc bốn chiến lược chunking

**Trạng thái: M26–M29 code review PASS; M30 structural-only report review PASS. Chưa benchmark retrieval.**

- Worktree cô lập `codex/chunk-strategy-child` bổ sung `fixed_window_v1`, `structure_first_child_v1` và `sentence_packed_heuristic_v1`; runner BM25 cho chọn strategy và ghi metadata. Mặc định paragraph-aware giữ nguyên. Thay đổi chưa merge vào nhánh dùng chung.
- Full suite tại worktree: **143 tests — OK**; reviewer không còn finding cho M29. Không chạy retrieval/benchmark.
- Báo cáo [M30 — so sánh cấu trúc chunking](report/experiments/chunk-structure-v2/README.md), script và JSON ở cùng thư mục. Sáu file từ manifest `rag-vietnamese-v2`, 3 link-only bỏ qua, 0 câu gold. 16 tổ hợp strategy/cỡ 256/512 whitespace units/overlap 0/15%; 9.391 source-unit identities, 0 thiếu ở mọi dòng.
- Ở corpus/config này, sentence-packed cho cùng số đếm cấu trúc với structure-first; overlap của sentence-packed không phát sinh. Đây không phải kết luận về semantic coherence hay retrieval quality.
- **Đơn vị hiện vẫn là whitespace-delimited unit, không phải model token.** Môi trường chưa có `tokenizers`, `transformers`, `tiktoken` hoặc `sentencepiece`; lựa chọn tokenizer chung đang chờ chốt.
- AC vẫn **3/63 = 4,8%**; M30 là thống kê kỹ thuật, không tick thêm AC. UI không sửa.

**Rủi ro còn mở:** RV-01 (gold/nhãn người duyệt), RV-07 (lý thuyết và đo theo tokenizer), RV-09/RV-10 (độ đại diện, bản dịch/tóm lược cần rà). RV-03/RV-05 chỉ giữ trạng thái đã đóng trong phạm vi integration baseline hiện có; strategy mới ở worktree chưa tích hợp.

**Tiếp theo:** chốt tokenizer dùng chung rồi chạy so sánh kích thước theo token thật; sau đó chỉ mở retrieval dev khi qrels được người duyệt.

---

## Mốc 25 — Audit checklist, code và bằng chứng hiện có

**Trạng thái: audit tĩnh reviewer PASS WITH OPEN ITEMS; Minor attribution đã sửa và confirmation PASS. Không chạy tests/benchmark/model/API.**

- Đối chiếu CLI/modules với acceptance criteria, run manifests, preview metrics, pilot label queue, PDF audit và risk ledger.
- CLI hiện hỗ trợ inspect/convert/chunk/validate-eval/search-bm25/evaluate-bm25; TXT/Markdown + BM25 בלבד. Dense/vector store/OCR/PDF/reranker/generator chưa triển khai trong `rag_study`.
- Preview-02 là run draft dev ở commit `e4bb513…`, `benchmark_ready=false`, review/protocol gate false; metric `source_document_rr` là proxy, không phải passage MRR. Không dùng số này làm benchmark/model conclusion.
- 40 câu vẫn draft, 0 human-approved; PDF sample chỉ 2 trang rasterized sạch; không có OCR score hoặc gold page set.
- Bài: [Bài 18](docs/hoc-cung-du-an/18-audit-code-artifact-va-tieu-chi.md). Báo cáo: [M25](report/17-audit-code-artifact-va-tieu-chi.md).
- AC đúng **3/63 = 4,8%**; audit/review không tick thêm. RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 còn mở.

**Cần hiểu:** có command và số preview khác với có hệ RAG hoàn chỉnh hoặc benchmark được duyệt.

**Tiếp theo:** review M25; sau đó có thể tiếp tục software work độc lập, còn quality benchmark cần người duyệt labels/sources và chốt phạm vi/budget.

---
## Mốc 24 — End-to-end research harness và nghiệm thu theo phase

**Trạng thái: blueprint đã soạn; reviewer PASS WITH OPEN ITEMS, hai status finding đã sửa và confirmation PASS. Chưa triển khai commands/modules.**

- Nối source/legal → revision → converter/layout → blocks/assets → chunks/source refs → BM25/dense/exact/ANN → fusion/rerank/context → generation/citation/abstention → evaluator → immutable run/replay.
- Định nghĩa contract, artifacts, manifest/completion state và thứ tự phase để đổi từng biến, tránh trộn parser/chunker/model/reranker/generator.
- Reviewer yêu cầu sửa G2 để tách software integration đã đạt (TXT/Markdown) khỏi data/empirical comparison còn thiếu; và thêm M24 entry vào progress. Đã sửa và confirmation PASS.
- Bài: [Bài 17](docs/hoc-cung-du-an/17-end-to-end-rag-blueprint.md). Báo cáo: [M24](report/16-end-to-end-rag-blueprint.md).
- AC hiện **3/63 = 4,8%**; không thêm AC nào chỉ vì blueprint/review. G2 remains unaccepted; reviewer không duyệt nhãn/benchmark. UI không sửa.
- RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 còn mở; không triển khai generation/OCR/vector store hoặc quality benchmark khi chưa qua gates.

**Cần hiểu:** review design và test code là bằng chứng khác với human-approved research dataset/empirical result.

**Tiếp theo:** M25 audit đã làm; xem [Bài 18](docs/hoc-cung-du-an/18-audit-code-artifact-va-tieu-chi.md).

---
## Mốc 23 — PDF conversion, OCR, bảng và hình cho RAG

**Trạng thái: reviewer PASS WITH OPEN ITEMS; TATR threshold và document-group split đã được sửa, final confirmation PASS. Chưa cài parser/OCR hay benchmark.**

- Mô hình hoá `Document`/`DocumentRevision`/`Block`/`Chunk`/`Asset`; lưu hash, parser/config revision, page, bbox, reading order, confidence và source transform.
- Phân biệt born-digital, scan, mixed/broken text layer; chọn native text, OCR theo vùng/page, layout-aware table/image handling.
- Đánh giá nhiều tầng: CER/WER, layout/reading order, cell/value/table, bbox/source mapping, downstream evidence/answer/citation và cost.
- Đối chiếu số liệu PDF parser comparison 2024 (DocLayNet, đa số English/born-digital) và InduOCRBench ACL 2026; không coi đó là project results. Nguồn: [reading matrix](reference/reading-matrix.csv).
- Bài học: [Bài 16](docs/hoc-cung-du-an/16-pdf-ocr-bang-hinh-conversion.md). Report: [M23](report/15-pdf-ocr-bang-hinh.md).
- AC-P01/P02/P03/P04, AC-E01/E03 chưa nghiệm thu PDF/OCR. Acceptance vẫn **3/63 = 4,8%**; không đổi UI.
- RV-08/RV-09/RV-10 vẫn chặn conversion/quality claims; gold hiện chỉ audit 2 trang, chưa có scan tự nhiên/page gold/licensing đầy đủ; cần lấy dev/test theo document-family group và giữ các revision/variant cùng group.

**Cần hiểu:** OCR text score không đủ; sai thứ tự đọc, row/cell và relation trong hình có thể phá retrieval dù CER thấp.

**Tiếp theo:** M24 đã tổng hợp architecture/gates; xem [Bài 17](docs/hoc-cung-du-an/17-end-to-end-rag-blueprint.md).

---
## Mốc 22 — Đánh giá generation, faithfulness, citations và abstention

**Trạng thái: reviewer vòng 1 NEEDS FIX (1 Important, 2 Minor); các finding đã sửa và final confirmation PASS. Chưa chạy generator/judge/benchmark.**

- Tách correctness, completeness, faithfulness với context, answer relevance, citation correctness/coverage, citation faithfulness và abstention.
- Đề xuất claim-level annotation; answerability confusion matrix; paired no-context/retrieved/oracle context; human rubric, agreement/adjudication và LLM-judge calibration.
- Đọc ARES, RAGAS, RAGTruth, citation attribution, GaRAGe, long-form context size và Answering with Faithfulness papers; nguồn đã vào [reading matrix](reference/reading-matrix.csv).
- Bài học: [Bài 15](docs/hoc-cung-du-an/15-danh-gia-generation-va-faithfulness.md). Báo cáo: [M22](report/14-danh-gia-generation-faithfulness.md).
- AC-E01/E03, AC-M06 chưa đạt; 40 câu chưa được human-approved. Chưa gọi model/API, không sửa UI. Acceptance vẫn **3/63 = 4,8%**.
- RV-01/RV-09/RV-10 còn chặn tuyên bố chất lượng corpus; RV-07 còn generation/evaluation thực nghiệm. Không benchmark đến khi data/qrels/protocol gate được duyệt.

**Cần hiểu:** correctness khác faithfulness; citation đúng tài liệu khác citation có đoạn hỗ trợ và khác với nguồn model thực sự dùng lúc sinh.

**Tiếp theo:** M23 conversion và M24 architecture/gates đã soạn, xem [Bài 16](docs/hoc-cung-du-an/16-pdf-ocr-bang-hinh-conversion.md) và [Bài 17](docs/hoc-cung-du-an/17-end-to-end-rag-blueprint.md). Human approval và benchmark vẫn gated.

---
## Mốc 21 — BM25, dense, hybrid và reranker

**Trạng thái: protocol đã soạn; reviewer vòng 1 PASS WITH OPEN ITEMS, hai Minor đã sửa và final confirmation PASS. Chưa benchmark dự án.**

- Nối BM25, dense exact, score fusion/RRF, cross-encoder; phân biệt candidate recall, ranking quality và evidence completeness.
- Bổ sung bẫy tiếng Việt: syllable/word segmentation, diacritics, chunk-level IDF/avgdl, overlapping duplicate chunks.
- Đề xuất fixed candidate pool/top-R reranker, same qrels/context budget, Recall@R trước rerank và MRR/nDCG/evidence completeness sau; đo per-stage/total latency.
- Bài: [Bài 14](docs/hoc-cung-du-an/14-bm25-hybrid-reranker.md). Báo cáo: [M21](report/13-bm25-hybrid-reranker.md).
- Chưa tải model/chạy pipeline; AC-T01/T02/T03/T04 chưa đạt. Tiêu chí nghiệm thu vẫn **3/63 = 4,8%**.
- M20 reviewer xác nhận 1 Important + 2 Minor đã sửa; cập nhật một stale M19 status trong progress, chưa đánh giá backend/benchmark. M21 review PASS WITH OPEN ITEMS; hai wording findings đã sửa và final confirmation PASS; không đóng AC.
- RV-01/RV-09 còn chặn benchmark relevance; RV-07 còn generator/evaluation.

**Cần hiểu:** reranker chỉ sắp lại top-R, không tìm missing evidence; candidate recall là giới hạn tối đa.

**Tiếp theo:** xem [M22](report/14-danh-gia-generation-faithfulness.md); protocol đã review, benchmark vẫn chặn bởi labels/qrels.

---

## Mốc 20 — Exact search, ANN và vector store

**Trạng thái: reviewer ban đầu NEEDS FIX ở filtered ANN Recall; Important và hai Minor đã sửa, fix-confirmation PASS. Chưa cài store/chạy benchmark.**

- Phân biệt embedding, index/ANN, store và relevance evaluation.
- Đọc HNSW, FAISS, pgvector, Qdrant docs; so Flat exact, HNSW, IVF-Flat, filtering, CRUD, metadata/source mapping.
- Đề xuất FAISS + sidecar so pgvector; exact top-k làm chuẩn, filtered ANN Recall riêng với relevance Recall. Đo p50/p95, memory/disk, build/ingest, filter selectivity, update/delete và ít nhất hai scale.
- Bài: [Bài 13](docs/hoc-cung-du-an/13-vector-index-store.md). Báo cáo: [M20](report/12-vector-index-store.md).
- Chưa cài dependency/store, benchmark, sửa code/UI. AC-V01/V02/V03/V04 chưa đạt; nghiệm thu giữ **3/63 = 4,8%**.
- M19: reviewer NEEDS FIX; 2 Important + 2 Minor đã được sửa và confirmation PASS (5/5 hashes); không benchmark/model selection. M20 reviewer NEEDS FIX ban đầu; eligible denominator/ties, pre-filter và IVF-Flat đã sửa, confirmation PASS tại [review M20](docs/reviews/moc-20-review.md).
- RV-07 đã giảm ở vector-index theory nhưng còn retrieval/hybrid, reranker, generator và evaluation; RV-01/RV-09 vẫn chặn quality benchmark.

**Cần hiểu:** ANN Recall đo giữ neighbor của exact; không đo đúng evidence. Filter/index có thể làm thiếu result dù encoder tốt.

**Tiếp theo:** review M20 follow-up nếu cần; M21 so retrieval dense/BM25/hybrid và fusion (đã soạn). Chạy local benchmark chỉ khi labels, model và environment gates đã qua.

---

## Mốc 19 — Khảo sát embedding tiếng Việt và protocol đánh giá

**Trạng thái: reviewer ban đầu NEEDS FIX; 2 Important + 2 Minor đã sửa và confirmation PASS (5/5 hashes). Chưa benchmark/chọn model.**

- Đọc VN-MTEB (41 datasets/6 task, phần lớn mẫu dịch tự động) và nghiên cứu ViRE 2026 (6 miền/10 datasets); phân biệt retrieval score, điểm tổng task và thứ hạng aggregate.
- Đối chiếu model card Vietnamese_Embedding_v2, BGE-M3, Qwen3-Embedding-0.6B, multilingual-e5-large/instruct. Shortlist là giả thuyết, chưa tải weights hoặc chạy inference.
- Protocol yêu cầu source slice chung qua tokenizer, không silent truncation, frozen passage qrels/evidence-unit semantics trước Recall/MRR, exact trước ANN. Finding và xử lý: [review M19](docs/reviews/moc-19-review.md).
- Bài: [Bài 12](docs/hoc-cung-du-an/12-embedding-tieng-viet.md). Report: [M19](report/11-embedding-tieng-viet.md). Nguồn: [reading matrix](reference/reading-matrix.csv).
- Không sửa code/UI, không chạy benchmark hay mở test. AC-B01/B02/B03 và AC-L01/L02/L03 chưa đạt cấp dự án; nghiệm thu giữ **3/63 = 4,8%**.
- RV-07 giảm ở embedding nhưng còn mở cho vector store, retrieval, reranker, generator và evaluation. Hai Important về token exposure/qrels và hai Minor về ViRE/model card đã xử lý; confirmation PASS chỉ cho wording/protocol. RV-01/RV-08/RV-09 chặn kết luận benchmark; RV-02 còn clean setup/recovery.

**Cần hiểu:** similarity là thứ tự xếp hạng, không phải xác suất liên quan. Benchmark công khai không thay phép đo trên qrels dự án.

**Tiếp theo:** review M19; rồi M20 — exact vector search/ANN, Flat/HNSW và tiêu chí vector store. Benchmark chỉ sau human review corpus/labels và risk gate.

---

## Mốc 18 — Chunk BM25 với source-map và metric nhiều range

**Trạng thái: đã tích hợp vào `study/foundation` (commit `6fda7a0`); confirmation review PASS WITH OPEN ITEMS; full suite trên integrated tree 118 passed, 18 subtests. Đây là nghiệm thu phần mềm, chưa nghiệm thu nghiên cứu.**

- Parser TXT/Markdown tạo source map có bounds; adapter chuyển chunk thành passage BM25 giữ nhiều source ranges; metric v2 strict-union không lấp gap; CLI chunk mode là opt-in, paragraph vẫn mặc định.
- Review vòng 1 phát hiện 2 Important + 2 Minor đã sửa; confirmation 29/29 SHA-256, không finding mới. Xem [findings/fix log](docs/reviews/moc-18-review-round-1.md) và [confirmation](docs/reviews/moc-18-confirmation-review.md).
- Verification trên integrated commit: **118 passed, 18 subtests passed**, `git diff --check` không lỗi whitespace. Synthetic integration chứng minh đổi `max_units` đổi passage count nhưng giữ gold anchors; replay giữ rankings/metrics. Không chấm corpus/nhãn dự án, không mở test split, không benchmark.
- AC-C01 và AC-M03 đạt trong phạm vi contract/test hiện tại. AC-P02 đạt cho TXT/Markdown source mapping; PDF/OCR chưa hỗ trợ và vẫn cần page/bbox mapping trước khi dùng làm evidence. Xem [tiêu chí nghiệm thu](docs/TIEU_CHI_NGHIEM_THU.md).
- RV-03 đã đóng cho chunk BM25 integration; RV-05 đã đóng cho separator/range metric implementation. RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 vẫn mở; các giới hạn corpus, human review, clean setup/recovery, lý thuyết, license/OCR chưa thay đổi.
- Không đổi UI, corpus hay labels; không tạo ZIP. Code/test commit tích hợp, tài liệu M18 và review artifacts nằm trong workspace.

**Tiếp theo:** học sâu và thiết kế so sánh embedding tiếng Việt; trước benchmark vẫn cần xử lý label/corpus review và setup/recovery theo risk ledger.

---

## Mốc 17 — Chốt source-map schema và kế hoạch adapter

**Trạng thái: PASS WITH OPEN ITEMS qua Reviewer vòng 2; design accepted, chưa triển khai.**

- Chốt `decoded_text_codepoint_v1`: raw SHA-256 gắn bản byte; offsets là Unicode code-point sau UTF-8-SIG decode, BOM bỏ, newline nguồn giữ nguyên, ranges half-open.
- Parser map theo segment: text 1:1; một LF chuẩn hóa map về LF/CRLF gốc; syntax bị bỏ và trim không map. Chunk `\n\n` tổng hợp không có source range.
- Hit giữ nhiều source ranges. Union range overlap/kề nhau cùng nguồn để không cộng trùng; không lấp gaps. Metric chunk sẽ version `source_range_coverage_v2`; paragraph baseline/run cũ giữ nguyên.
- Bài học: [Bài 11](docs/hoc-cung-du-an/11-source-map-schema.md). Kế hoạch chi tiết: [implementation plan](docs/superpowers/plans/2026-11-17-chunk-bm25-source-map.md). Báo cáo: [M17](report/09-source-map-schema.md).
- Reviewer vòng 1: 2 finding MEDIUM — unsupported separators ngoài LF/CRLF và thiếu source extent trong validation API. Dev đã bổ sung policy từ chối, `source_char_length`, validation bounds/tests plan và scheme ngầm định cho schema-v2 anchors. Reviewer vòng 2 xác nhận không còn finding; [review 1](docs/reviews/moc-17-review-round-1.md), [confirmation](docs/reviews/moc-17-confirmation-review.md), [scope](docs/reviews/moc-17-confirmation-scope.json).
- Chưa sửa code, không thêm/chạy tests, không tạo run/retrieval/benchmark. AC-C01/AC-P02/AC-M03 vẫn chưa đạt.
- Metric strict range không tự bỏ qua source gaps; anchor gồm gap có thể không được phủ. PDF/OCR cần tọa độ page/bbox riêng.

**Cần hiểu:** source map piecewise xử lý được phép biến đổi có chủ đích mà không đoán offset. Separator của chunk không phải evidence. Hợp range là phép hợp tập nên overlap không tăng recall.

**Bước tiếp theo:** Task 1 source-map primitives theo TDD; cần tạo và chạy test trước khi code. Sau từng task cập nhật tiến độ và review snapshot riêng.

---
## Mốc 16 — Thiết kế source range cho chunk retrieval

**Trạng thái: PASS WITH OPEN ITEMS qua Reviewer; tài liệu thiết kế, chưa triển khai/benchmark.**

- Chunker dùng Block-local offset; BM25 dùng source-text offset sau decode; checksum tính trên raw bytes. Parser trim/ghép dòng/bỏ cú pháp nên không thể cộng offset hoặc suy từ line number.
- Đề xuất source map do parser tạo; mỗi chunk hit giữ nhiều source ranges rời; evaluator so ranges top-k với gold source anchors. Không gộp min/max vì false coverage. Baseline paragraph/run cũ giữ nguyên.
- Bài học: [Bài 10](docs/hoc-cung-du-an/10-source-range-cho-chunk-retrieval.md). Báo cáo: [M16](report/08-source-range-cho-chunk-retrieval.md).
- Reviewer không có finding mới; 11/11 hash khớp trước/sau. Handoff/scope/review: [handoff](docs/reviews/moc-16-handoff.md), [scope](docs/reviews/moc-16-review-scope.json), [review](docs/reviews/moc-16-review.md).
- Chưa sửa code, không thêm/chạy tests, không chạy retrieval. AC-C01/AC-P02/AC-M03 chưa tick.
- RV-03 mở đến khi có adapter và integration evidence; RV-05 mở đến khi khóa metric/separator. RV-01/RV-02/RV-08/RV-09/RV-10 còn các phần mở.

**Cần hiểu:** Block offset, decoded-source offset và byte checksum là khái niệm khác nhau. Chunk qua nhiều Block cần nhiều ranges. PDF/OCR sau này cần page/bbox.

**Bước tiếp theo:** Chốt schema/source map/metric, gồm separator `\n\n`, CRLF→LF, half-open ranges khi parser bỏ syntax và ranges lặp/chồng lấn; sau đó mới triển khai adapter test-first.

---
## Mốc 15 — Walkthrough thủ công chunking trên đoạn tiếng Việt

**Trạng thái: PASS WITH OPEN ITEMS qua 2 vòng Reviewer. Ví dụ tổng hợp/draft, không phải benchmark.**

- Cùng 57 whitespace units được chia theo paragraph-aware window (max 25/overlap 5), sentence-packed (25/0) và structure-first child (25/0); đếm block/unit/char counts khớp và kiểm tra ba source range khớp substring nguồn (end-exclusive).
- Câu hỏi minh họa cần ba evidence ranges độc lập B02 `[0,88)`, B03 `[0,42)`, B04 `[25,76)`; round 1 reviewer chỉ ra cần giữ cả nhóm sinh viên và quan hệ “trước”; report đã mở rộng spans và reviewer round 2 xác nhận sửa. Đổi chunker không đổi gold ranges. Không chạy retrieval, nên không có ranking/score.
- Kết quả cơ học: paragraph-aware tạo 4 chunks với tổng 72 indexed units, lặp 15 units; sentence packing tạo 3 body chunks (55 units); structure-first tạo 4 children (55 units). Counts dùng whitespace, không phải model tokens.
- Artifact: [Bài 09](docs/hoc-cung-du-an/09-walkthrough-chunking.md), [báo cáo M15](report/07-walkthrough-chunking-vi.md), [review round 1](docs/reviews/moc-15-review-round-1.md), [review round 2](docs/reviews/moc-15-review-round-2.md). Finding LOW về phạm vi evidence đã sửa; review round 2 không có finding mới. Ví dụ tổng hợp chỉ giải thích boundaries/source range, không đại diện corpus.
- AC-C01..C06 và AC-L01..L03 chưa tick. RV-03/RV-05/RV-01/RV-07 tiếp tục mở; nhãn còn draft. RV-08/RV-09/RV-10 không đổi.
- UI và corpus/manifest không đổi. Không chạy tests, OCR, indexing, retrieval hoặc benchmark.

**Cần hiểu:** source evidence ổn định qua chunker; chunk ID/boundary thay đổi không được làm gold answer thay đổi. Overlap lặp text chứ không tạo evidence mới; chunk structure có thể ít noise hơn nhưng câu hỏi tổng hợp cần lấy nhiều child.

**Bước tiếp theo:** Xử lý source-range adapter để nối chunker với BM25 runner; sau đó rà AC-C01..C06. Chưa benchmark đến khi nhãn, tokenizer và metric sẵn sàng.

---
## Mốc 14 — Chunking: phương pháp, bằng chứng số và protocol so sánh

**Trạng thái: PASS WITH OPEN ITEMS qua 2 vòng Reviewer. Tổng hợp literature; chưa có benchmark nội bộ.**

- Đã học fixed-window, sentence/paragraph packing, recursive delimiter, structure-aware/hierarchical, semantic breakpoint/clustering, proposition chunking và late chunking; phân biệt late chunking là cách embedding theo ngữ cảnh, không phải boundary splitter.
- Đã đọc chọn lọc methods/results của 4 nguồn: NAACL Findings 2025, multi-dataset chunk-size preprint 2025, COINS/DLR 2025 và Late Chunking. Ghi số gốc và giới hạn dataset/metric, không quy kết quả nguồn thành kết quả dự án.
- Kết quả literature cho thấy phụ thuộc dữ liệu: NAACL fixed-size thắng evidence F1@5 ở 3/5 dataset; breakpoint thắng ConditionalQA 19.83% so 18.23%. Bhat et al. báo SQuAD* Stella R@1 64-token 64.19% so 1024-token 38.55%, trong khi TechQA* tăng 16.50% ở 128 lên 61.92% ở 1024. DLR báo token IoU 0.099 cho text-embedding-3-small + SentenceSplitter 512/200; đây là kết quả tổ hợp model–chunker trên scientific papers. Reviewer nhắc các mốc 0.093 và 0.092 cũng phải ghi đủ embedder; báo cáo đã sửa để không gán gain riêng cho splitter.
- Thiết kế protocol dự án: 3 baseline trước semantic, evidence neo theo source range độc lập, same tokenizer/retriever, top-k và context-token budget, đo IoU/evidence-set success, fragmentation, indexed tokens và latency. Chưa chạy vì AC-C01/02 và nhãn chưa đủ.
- Artifact: [Bài 08](docs/hoc-cung-du-an/08-chunking.md), [báo cáo M14](report/06-so-sanh-chunking-va-thiet-ke-danh-gia.md), [review round 1](docs/reviews/moc-14-review-round-1.md), [review round 2](docs/reviews/moc-14-review-round-2.md). Hai finding LOW về attribution IoU và dấu phân cách đã được xử lý; vòng 2 không có finding mới.
- AC-L01/L02/L03 được bổ sung tư liệu nhưng chưa đánh dấu đạt; AC-C01/C02/C04/C05/C06 chưa tick. RV-07 giảm một phần; RV-03/RV-05/RV-01 và các rủi ro gold còn mở. RV-08 không đổi.
- UI, corpus/manifest không đổi. Không chạy code, tests, OCR hay retrieval.

**Cần hiểu:** hai nghiên cứu có thể báo kết quả ngược nhau mà không mâu thuẫn nếu corpus, câu hỏi, embedding, metric hoặc budget khác nhau. Con số literature giúp hình thành giả thuyết; chỉ benchmark trên gold độc lập, cùng điều kiện mới chọn được chunker cho đề tài.

**Bước tiếp theo:** Làm walkthrough thủ công hai chunker trên cùng đoạn tiếng Việt có heading/điều kiện/source span; sau đó rà cổng AC-C01..C06 trước benchmark dev. Chưa benchmark đến khi adapter, tokenizer, metric và nhãn người duyệt sẵn sàng.

---

## Mốc 13 — Đối chiếu phương pháp và đánh giá bài RAG

**Trạng thái: PASS WITH OPEN ITEMS qua 2 vòng Reviewer; audit phương pháp, không tái lập số liệu và không phải benchmark.**

- Đọc các phần phương pháp/kết quả chính của bài JORIT: dataset 170 tài liệu luật (~1,8M tokens), normalization + fixed-window overlap, dense cosine top-5, Chroma, Qwen2.5 và quy trình gán nhãn/đánh giá. Bảng số liệu nguồn gồm Recall@5 0,88, faithfulness 4,3/5, citation accuracy 98,2%, latency 3,8s; tất cả là author-reported.
- Audit phát hiện paper không nêu chunk size/overlap, không mô tả BM25 fusion hay reranker trong pipeline chính; rating citation 98,2% chưa có công thức rõ; không thấy CI/agreement statistic. Reviewer round 1 còn phát hiện Recall@5 được định nghĩa khác nhau giữa Table 4 và §3.3.5, đồng thời việc tạo gold từ tài liệu đã truy xuất có thể làm tập nhãn phụ thuộc retriever; report đã ghi rõ đây là nguy cơ/chưa xác định, không kết luận số 0,88 sai. Không dùng làm kết luận model/chunker tốt nhất.
- CTU/SACR: xác minh được trang và abstract; PDF endpoint không trích được phần phương pháp trong lượt này. Giữ claim ở mức abstract; ViCH-QA không tải.
- Artifact: [audit bài báo](report/05-doi-chieu-phuong-phap-bai-rag.md); [review round 1](docs/reviews/moc-13-review-round-1.md); [review round 2](docs/reviews/moc-13-review-round-2.md). Finding LOW về nguy cơ gold phụ thuộc retriever và định nghĩa Recall@5 đã được sửa; round 2 không có finding mới. Reading matrix cập nhật trạng thái và giới hạn gán nhãn.
- Không sửa corpus v2 hoặc summary lịch sử; không chạy code, OCR, retrieval hay benchmark; UI không đổi.
- AC-L01 giảm một phần; AC-D10/D11 chưa tick. RV-07 giảm một phần; RV-09/RV-10/RV-08 còn mở.

**Cần hiểu:** “hybrid RAG” của bài JORIT là retrieval kết hợp generation/fallback; đừng hiểu nhầm là lexical BM25 + dense fusion. Author-reported metric không đồng nghĩa với kết quả độc lập; metric cần định nghĩa, qrels, mẫu và bất định rõ thì mới so sánh được.

**Bước tiếp theo:** Rà thuật ngữ/bản dịch và summary bằng người thật; tìm toàn văn CTU đọc được hoặc để giới hạn abstract-only tiếp tục mở. Chỉ thiết kế benchmark sau khi gold evidence và protocol được người có trách nhiệm duyệt.

---
## Mốc 12 — Mở rộng và audit corpus RAG tiếng Việt

**Trạng thái: PASS WITH OPEN ITEMS qua 2 vòng Reviewer; chỉ cho corpus học tập/provenance, không phải benchmark hay corpus đại diện.**

- Tạo corpus v2 theo kiểu additive, kế thừa nguyên trạng 2 file v1; thêm 2 bài học tiếng Việt Microsoft snapshot theo commit MIT và 2 bản tóm lược AI-assisted do dự án soạn từ abstract/trang bài của CTU và Acadlore. Tổng 6 tài liệu từ 4 tổ chức/nhóm xuất bản; xem [corpus v2](data/corpus/rag-vietnamese-v2/README.md), [manifest](data/manifests/rag-vietnamese-v2.json), [audit report](report/04-audit-mo-rong-corpus-rag-vietnamese-v2.md).
- Git blob SHA của hai snapshot Microsoft khớp API GitHub: 09e022d188d80132ed1cccfa9af36fcafa870554 và ad36005ae5f7b01fb49c4de82d800de7e57d7121. Có SHA-256 từng artifact trong manifest.
- ViHERMES (CC BY-NC-SA 4.0) yêu cầu sign-in/form để truy cập nên để link-only; ViCH-QA chưa rõ license riêng; HOU vẫn link-only vì chưa rõ quyền tái phân phối. Không tải bộ QA, không chạy benchmark.
- Hai bản tóm lược ghi rõ là draft AI-assisted, chỉ dựa abstract/trang bài; chưa có người duyệt. Cả hai bản dịch Microsoft có disclaimer Co-op Translator; cần người rà thuật ngữ. Số liệu bài nghiên cứu là claim của tác giả, chưa tái lập.
- Bổ sung AC-D11 để kiểm soát loại nguồn/ngôn ngữ/độ độc lập; AC-D10, AC-D11 đều chưa tick. Rủi ro RV-09 còn mở nhưng giảm bớt một phần; RV-10 mới mở về chất lượng bản dịch/tóm lược.
- Kiểm tra: manifest JSON hợp lệ; SHA-256 6/6 tài liệu và 3/3 license snapshot khớp; 24 dòng reading matrix đủ 6 cột; git diff --check sạch; Git blob SHA khớp source snapshot. Chưa chạy tests, ingest thật, OCR hay retrieval.
- Reviewer gpt-6.1-sol/medium: vòng 1 có 4 finding LOW; Dev đã sửa attribution, scope digest rule, metadata dịch AI và claim byte length. Vòng 2 xác nhận không có finding mới; xem [review](docs/reviews/moc-12-review.md), [round 1 scope](docs/reviews/moc-12-review-scope.json), [fix scope](docs/reviews/moc-12-review-fix-scope.json).
- UI không đổi.

**Cần hiểu:** snapshot có thể tái lập nguồn nhưng không bảo đảm bản dịch chính xác; DOI cố định giúp trỏ bản ghi bài báo nhưng không đồng nghĩa đã audit toàn văn; kết quả trong bài không phải kết quả của đề tài; link-only/gated data không được coi là ingest.

**Bước tiếp theo:** M12 đã qua review. Nhờ người thật duyệt hai summary và thuật ngữ/bản dịch, đọc sâu toàn văn phương pháp của hai bài, audit license riêng của ViCH-QA, rồi thiết kế bộ QA nhỏ có gold evidence trước khi chạy bất kỳ so sánh nào.

---

# Tiến độ tìm hiểu RAG

**Cập nhật: 17/11/2026 — M15/M14/M13/M12 PASS WITH OPEN ITEMS; M15 qua 2 vòng Reviewer; chưa benchmark.**

## Mốc 11 — Seed corpus RAG tiếng Việt

**Trạng thái: PASS WITH OPEN ITEMS qua review độc lập; chỉ cho seed/provenance, không phải bộ đánh giá.**

- Tạo data/corpus/rag-vietnamese-v1/ với 2 Markdown từ cùng repository Nôm-VN, ghim commit 2c99458ff55d7aa6b8c97398e2f0b1282efbcb73; giữ Apache-2.0, attribution, source blob SHA-1 và SHA-256 trong manifest.
- Tài liệu gồm pipeline chuyển đổi tài liệu và trích đoạn recipes về dense/BM25/hybrid/RRF/reranking. Chưa coi các claim benchmark của upstream là kết quả của đề tài.
- Bài báo HOU DOI 10.59266/houjs.2026.1173 chỉ ghi link/metadata; không chép PDF vì chưa tìm thấy giấy phép mở tái phân phối rõ ràng trên các trang đã kiểm tra.
- Artifact: [README corpus](data/corpus/rag-vietnamese-v1/README.md), [manifest](data/manifests/rag-vietnamese-v1.json), [audit report](report/03-corpus-rag-tieng-viet.md).
- Thêm AC-D10 vào tiêu chí nghiệm thu nhưng chưa tick; AC-D01..D09 và các AC khác không tự đạt nhờ việc tạo corpus.
- Chưa tạo câu hỏi/gold evidence, chưa chạy retrieval/OCR/benchmark. Không sửa UI.
- Rủi ro mở: RV-01/RV-07/RV-08/RV-09 tiếp tục mở; seed chỉ 2 tài liệu một nguồn, thiếu độ phủ và nhãn.
- Reviewer gpt-6.1-sol/medium: PASS WITH OPEN ITEMS; không có finding cần sửa trong snapshot. 13/13 SHA-256 và canonical scope digest khớp; xem docs/reviews/moc-11-review.md.
- Handoff/scope: docs/reviews/moc-11-handoff.md và docs/reviews/moc-11-review-scope.json.

## Mốc 10 — Audit nguồn mẫu và rasterization pilot

**Trạng thái: `PASS WITH OPEN ITEMS` qua lượt xác nhận; chỉ hai trang, chưa có OCR hay benchmark.**

- Theo lựa chọn của bạn, đã tải PDF từ MSU Open Books, kiểm tra metadata/text layer bằng PyMuPDF 2.1 tạm ngoài repo: 354 trang vật lý, 6,622,946 byte, SHA-256 `749aba2c7f6d8d583de68a9966aa80ba7eaa072ee7c24253e40f2f10b83963ed`.
- License sách ghi CC BY-NC 4.0, “except where otherwise noted”; Image Credits và PDF có media attribution của bên thứ ba. Không đưa PDF đầy đủ, bìa hay các trang media chưa audit vào repo.
- Chọn PDF trang 76/119 (số in 66/109), zero raster-embedded image theo parser, đã kiểm tra bằng mắt là text/bullets/vector background. Rasterized 300 DPI thành scan mô phỏng sạch.
- Artifact: [manifest + ảnh + text draft + attribution](data/pilot/raw/msu-basic-vietnamese/README.md), [báo cáo audit](report/02-audit-nguon-mau-basic-vietnamese.md). Text trích xuất chỉ là draft, chưa được người kiểm tra xác nhận.
- PyMuPDF chỉ cài trong thư mục tạm; dependencies của repo không đổi. Chưa chạy OCR, không có CER/WER, không chạy tests.
- **AC-P01..AC-P07 chưa tick.** Hai trang chưa đáp ứng AC-P05 (20–30 trang gold, gồm scan khó) hay benchmark Gói 3.
- **Rủi ro còn mở:** RV-01/02/03/05/07/08; RV-08 được giảm một phần cho đúng hai trang, vẫn mở vì license các trang/media khác, thiếu 20–30 trang gold và chưa có scan tự nhiên.
- Review lượt 1 tìm một Low: Bài 07 phần mở đầu/kết luận còn nói chưa tải/chỉ có nguồn ứng viên. Đã cập nhật để thống nhất với M10; xem [review](docs/reviews/moc-10-review.md).
- Review lượt 2 xác nhận: PASS WITH OPEN ITEMS, 21/21 input hashes khớp, nội dung Low đã xử lý. Có hai lỗi metadata trong snapshot/handoff; xem [xác nhận và digest chuẩn hóa](docs/reviews/moc-10-review-confirmation.md). Snapshot history giữ nguyên.

## Mốc 09 — Chuyển đổi PDF, OCR, bảng và hình

**Trạng thái: `PASS WITH OPEN ITEMS` trong phạm vi lý thuyết/protocol; chưa có converter, tài liệu mẫu được kiểm tra, gold set hay số đo.**

- Bài học: [Bài 07 — Chuyển đổi PDF, OCR, bảng và hình](docs/hoc-cung-du-an/07-chuyen-doi-pdf-ocr-bang-hinh.md). Tách PDF born-digital, scan, mixed và DOCX; mô tả luồng parser/OCR, thứ tự đọc, bảng, hình/caption, schema block, metric và giao thức so sánh.
- Nguồn kỹ thuật đã thêm vào [reading matrix](reference/reading-matrix.csv): tài liệu chính thức PyMuPDF/Tesseract/pdfplumber/Docling và paper TEDS. Chỉ ghi năng lực/API, không suy năng lực thành chất lượng trên corpus này.
- Basic Vietnamese đã được audit ở mốc 10 và có hai trang mẫu; xem báo cáo 02. VOER vẫn chỉ là nguồn cần khảo sát, chưa xác minh được license.
- Phương án pilot: dùng cùng một PDF mở sau khi audit quyền, tạo rasterized paired pages làm scan mô phỏng để kiểm soát text chuẩn; không gọi là scan tự nhiên. Chưa có nguồn scan tiếng Việt được xác minh quyền dùng lại.
- Metric đề xuất: CER/WER với normalization/tokenization khóa trước; reading-order pairwise inversion hoặc Kendall tau-b; exact cell accuracy/quan hệ row-column và TEDS nếu phù hợp; rubric fact/unsupported claims cho hình; sau đó đo retrieval theo nhóm.
- **AC-P01..AC-P07 chưa tick đạt**; hiện mới có thiết kế tiêu chí, chưa có bằng chứng triển khai hay phép đo. Không chạy test vì mốc chỉ tạo tài liệu nghiên cứu.
- **Rủi ro còn mở:** RV-01 nhãn/corpus; RV-02 clean setup/completion/recovery; RV-03 chunk chưa nối runner; RV-05 policy metric/separator; RV-07 lý thuyết RAG tổng thể còn thiếu; RV-08 nguồn scan/giấy phép và corpus gold chưa được audit.
- Review lượt 1: `PASS WITH OPEN ITEMS`, 3 finding Low; các finding đã xử lý gồm nuance PyMuPDF sort, citation partial OCR và header risk. VOER license chưa xác minh. [Kết quả lượt 1](docs/reviews/moc-09-review.md).
- Review lượt 2 xác nhận: `PASS WITH OPEN ITEMS`, 12/12 SHA khớp; còn một finding Low ở mục nguồn `sort`, Dev đã sửa sau review nhưng chưa được reviewer xác minh lại vì quy trình giới hạn 2 lượt. [Xác nhận lượt 2](docs/reviews/moc-09-review-confirmation.md). [Scope lượt 1](docs/reviews/moc-09-review-scope.json), [scope lượt 2](docs/reviews/moc-09-confirmation-scope.json).

## Mốc 08 — Nền tảng RAG gốc và DPR

**Trạng thái: Reviewer đã xác nhận `PASS WITH OPEN ITEMS`; nội dung được review nhưng chưa tick AC.**

- Đọc các phần phương pháp/kết quả được chọn từ paper RAG NeurIPS 2020 và DPR EMNLP 2020; tổng hợp thành [Bài 06](docs/hoc-cung-du-an/06-nen-tang-rag-goc-va-dpr.md).
- Điều cần hiểu: RAG-Sequence lấy tổng qua passage sau khi tính xác suất cả chuỗi; RAG-Token lấy tổng qua passage ở từng token. DPR học hai encoder độc lập bằng nội tích và loss softmax trên passage đúng so với negatives.
- Phân biệt rõ paper RAG 2020 với pipeline modular của repo; repo hiện chưa cài DPR/dense retrieval, RAG-Sequence/Token hay generation.
- Reading matrix ghi đúng phần đã đọc và giới hạn; [handoff mốc 08](docs/reviews/moc-08-handoff.md) ghi các điểm Reviewer cần soi.
- **AC-L01/AC-L02 đề nghị review, chưa tick đạt.** Chưa tái hiện paper hoặc chạy benchmark.
- Rủi ro còn mở: RV-01/RV-02/RV-03/RV-05/RV-07. Mốc lý thuyết không đóng nhãn draft, clean setup/completion-recovery, nối Chunk, policy metric hay phần lý thuyết còn lại.
- **Review lượt 1:** `PASS WITH OPEN ITEMS`, 1 finding MEDIUM (AC-L02: thiếu complexity analysis) và 1 finding LOW (RV-07 ghi trạng thái cũ). Đã thêm ước lượng với giả định rõ cho exact dense scan/storage, DPR in-batch, HNSW và top-K generation; cập nhật RV-07 thành đã giảm nhưng vẫn mở. Xem [review lượt 1](docs/reviews/moc-08-review.md).
- **Review lượt 2:** `PASS WITH OPEN ITEMS`, không có finding mới; Reviewer xác minh 21/21 SHA-256 khớp trước/sau review. Scope SHA-256 `0be20cbf6656619cf7c904842411df76601b2c0c4498a53f7e8a662094625573`.
- Finding MEDIUM về độ phức tạp đã được xác nhận; finding LOW về mô tả RV-07 đã được cập nhật. Xem [review lượt 1](docs/reviews/moc-08-review.md) và [xác nhận lượt 2](docs/reviews/moc-08-review-confirmation.md).
- **Kết luận mốc:** bài học được review về tính đúng của nội dung trong phạm vi snapshot; AC-L01/L02 vẫn chưa tick đạt. Chưa tái hiện paper hoặc chạy benchmark.

**Tiếp theo:** chuyển sang phần học sâu tiếp theo theo master plan sau khi xử lý các phụ thuộc dữ liệu/metric. Pilot vẫn cần người thật duyệt; agent không tự duyệt thay. RV-01/RV-02/RV-03/RV-05/RV-07 còn mở; xem `docs/RUI_RO.md`.

## Mốc 07 — Quy trình model Dev → Reviewer (thử nghiệm)

- Cấu hình project-local: Dev `gpt-6-luna` / `high`; Reviewer `gpt-6.1-sol` / `medium`.
- Thứ tự: Dev hoàn tất mốc và ghi handoff → Reviewer đọc diff/AC/rủi ro, chỉ đọc → Dev xử lý finding → cập nhật sổ rủi ro và tiến độ.
- Cấu hình giới hạn tối đa 1 child agent (không khóa Dev ở primary thread). Tuần tự được vận hành bằng handoff có checksum và đóng băng repo trong lúc review; tối đa 2 lượt Reviewer/mốc.
- Quy trình: [docs/quy-trinh-dev-reviewer.md](docs/quy-trinh-dev-reviewer.md). Handoff thử: [docs/reviews/moc-07-handoff.md](docs/reviews/moc-07-handoff.md).
- **Review lượt 1:** `PASS WITH OPEN ITEMS`; 1 finding MEDIUM và 2 LOW được xử lý trước xác nhận.
- **Review lượt 2:** `PASS WITH OPEN ITEMS`; không còn finding mới trong snapshot. Reviewer xác minh 10/10 SHA-256 và HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`; scope SHA-256 `45710920e8ca6ff3520f4e3956438c5e16bbf11a0f359d0dd512b3db5f7ecbad`.
- Chưa tick AC mới. [Review lượt 1](docs/reviews/moc-07-review.md), [xác nhận lượt 2](docs/reviews/moc-07-review-confirmation.md), [snapshot đầu vào](docs/reviews/moc-07-review-scope.json).
- Phạm vi đánh giá thử chỉ là quy trình và tuyên bố tiến độ; không phải duyệt nhãn hay nghiệm thu nghiên cứu.

**Điều cần hiểu:** hai agent có thể yêu cầu model/reasoning riêng. Reviewer mới thật sự độc lập nếu được gọi sau handoff, tự đọc bằng chứng thay vì chép lại tóm tắt của Dev. Lượt review là lượt model bổ sung nên chỉ dùng ở cuối mốc.

**Rủi ro còn mở:** RV-01/RV-03/RV-05/RV-07 vẫn ảnh hưởng điều kiện thí nghiệm; clean setup/completion-recovery thuộc RV-02 chưa đóng. Cấu hình yêu cầu model cụ thể; quyền truy cập/khả năng nạp project config phụ thuộc client/tài khoản và cần xác nhận trong phiên Codex của người dùng.

**Rủi ro còn mở sau review:** chưa xác nhận client của người dùng đã nạp model config; RV-01, RV-03, RV-05, RV-07 và các phần còn lại của RV-02 tiếp tục chặn benchmark/kết luận học thuật theo điều kiện đã ghi. Workflow review không đóng các rủi ro RAG đó.

Đây là trang mở đầu để bạn theo dõi. Mỗi mốc ghi việc đã làm, bằng chứng, kiến thức cần hiểu và bước tiếp theo. Có code chưa có nghĩa là đã có kết quả nghiên cứu.

## Đọc theo thứ tự

1. Trang này: biết đang ở đâu.
2. [Bài 01: từ tài liệu tới Chunk](docs/hoc-cung-du-an/01-document-block-chunk.md).
3. Chạy demo bên dưới, mở JSON để xem dữ liệu.
4. [Tổng quan RAG bản nháp](report/01-overview.md).
5. [Kế hoạch đầy đủ](docs/superpowers/plans/2026-11-15-rag-deep-study-plan.md).

## Bảng trạng thái

| Gói | Trạng thái | Bằng chứng / còn thiếu |
| --- | --- | --- |
| 0. Môi trường và scaffold | Đạt mốc parser/overlap cơ bản | 30 tests đạt; còn giới hạn parser ghi ở bài 02 |
| 1. Tổng quan | Đang làm | Có bản nháp và bảng đọc nguồn; chưa khảo sát xong thuật toán |
| 2. Schema và corpus chuẩn | Có pilot nháp; đang chờ duyệt nghĩa | 10 TXT, 40 câu, 43 neo; cấu trúc/checksum đạt; 0 câu được người duyệt độc lập |
| 3. Chuyển đổi/OCR/bảng/hình | Protocol và audit hai trang đã qua M10 review (`PASS WITH OPEN ITEMS`) | Chưa có converter/OCR chạy, gold set hay benchmark |
| 4. Chunking | Có baseline đơn vị khoảng trắng | Chưa có tokenizer model và benchmark so sánh |
| 5. Embedding | Chưa bắt đầu | Chưa tải/chạy model |
| 6. Vector store/index | Chưa bắt đầu | Chưa có số liệu |
| 7. Retrieval/reranker | Có BM25 và bộ đo; mới preview dev | Đã chạy 24 câu dev draft; chưa có dense/hybrid/reranker hay benchmark chính thức |
| 8. Generation/evaluation | Chưa bắt đầu | Chưa gọi LLM/API |
| 9. Tổng hợp/bảo vệ | Chưa bắt đầu | Viết dần sau từng thí nghiệm |

Không tính phần trăm tổng vì khối lượng và dữ liệu thực tế chưa xác định đầy đủ.

## Mốc 06 — Khắc phục rủi ro đầu tiên

- Checkpoint nền 10cd570, checkpoint sửa lỗi e4bb513.
- Run mới có snapshot/hash mã, Git commit/dirty, package versions, phần cứng/seed/cache và metric version.
- Tách data/review/sample/protocol gates; benchmark_ready không còn suy từ CLI. Protocol chưa tự nghiệm thu.
- Ngày review chỉ nhận YYYY-MM-DD và ngày hợp lệ.
- **83 tests — OK**, có regression test fail trước sửa.
- Dev preview 02 giữ nguyên metric, đã replay từ snapshot trong Python isolated mode.
- [Full artifact preview 02](report/experiments/bm25-dev-preview-02/README.md).
- [Bài 05 để đọc theo](docs/hoc-cung-du-an/05-phien-ban-run-va-cong-nghiem-thu.md).
- AC-G01 và phần định dạng AC-D07 có bằng chứng sửa; AC-R01/R02/R04/R05 cải thiện cho run mới, chưa coi toàn G4 đạt.

**Rủi ro còn mở:** nhãn chưa duyệt (RV-01), Chunk chưa nối runner (RV-03), separator/metric policy (RV-05), lý thuyết còn mỏng (RV-07). RV-02 đã giảm nhưng clean setup/completion/recovery còn cần kiểm tra.

## Mốc 05 — Review tổng kết và tiêu chí nghiệm thu

**Đọc [review tổng kết](report/2026-11-15-review-tong-ket.md) và [tiêu chí nghiệm thu](docs/TIEU_CHI_NGHIEM_THU.md).**

- Đã chạy lại 75 tests: OK; toàn bộ checksum nguồn/snapshot khớp.
- Replay dev bằng mã hiện tại khớp bốn metric đã lưu (sai số <1e-12); không chạy test.
- Đánh giá: nền kỹ thuật hoạt động, chưa đủ nghiệm thu nghiên cứu hoặc toàn hệ thống RAG.
- Review từng tính năng, lập 7 findings và sổ rủi ro; có script/JSON tái hiện tại report/reviews/2026-11-15.
- Điểm cần ưu tiên: 40 nhãn chưa duyệt; chưa có commit/code fingerprint; Chunk và BM25 chưa dùng chung luồng; lý thuyết chưa đủ sâu.
- Tái hiện cờ benchmark_ready=true với fixture 0 answerable: chưa đủ làm cổng nghiệm thu.
- Tái hiện ngày review 20261115 được chấp nhận dù hợp đồng yêu cầu YYYY-MM-DD.
- Metric strict range bỏ sót trường hợp lấy đủ chữ nhưng thiếu separator: cần chốt chính sách neo trước khi thay chunking.
- Bổ sung AC cho phần mềm, nhãn/nguồn, phương pháp, so từng thành phần, toàn RAG, tái lập và khả năng giải thích.
- Chưa sửa production code trong mốc review, chưa tự đổi nhãn approved; các finding vẫn mở.

**Cách nghiệm thu từ nay:** có mã AC, artifact/lệnh chứng minh, ngày/người kiểm tra và giới hạn. Tests đạt không tự coi là nghiên cứu đạt. Không đặt mốc Recall tùy ý để ép phương pháp phải thắng.

## Mốc 04 — Baseline BM25 và cách đo retrieval

- Đã cài BM25 minh bạch, tự kiểm tra điểm với ví dụ tính tay; không cần embedding/LLM.
- Truy xuất theo paragraph gốc TXT, giữ checksum/vị trí chính xác; 10 file tạo 43 paragraph.
- Đã có evidence recall, đủ tập bằng chứng, source-document recall và proxy thứ hạng nguồn.
- Bằng chứng được hợp theo khoảng nguồn; overlap/trùng không làm tăng điểm giả.
- Lượt preview duy nhất: k=5, k1=1.2, b=0.75; 24 dev (22 có đáp án nháp, 2 ngoài phạm vi), không chấm 16 test.
- **75 tests — OK**. Search/evaluate console chạy được, lưu cấu hình và dự đoán.
- Một lỗi quan sát được: pilot-031 tìm đúng hai file nhưng chưa lấy được hai đoạn chứa quote.
- Đọc [bài 04](docs/hoc-cung-du-an/04-bm25-va-cach-do-retrieval.md) và [báo cáo preview](report/02-bm25-baseline.md).

**Nhãn vẫn chưa được duyệt. Đây là thử kỹ thuật để kiểm tra phép đo, không phải kết luận độ chính xác RAG.** Runner mặc định chặn draft; chỉ --allow-draft trên dev mới chạy preview.

## Mốc 03 — Pilot và neo bằng chứng

**Mở [hàng chờ duyệt 40 câu](data/evaluation/pilot-v1-review.md) để đọc câu hỏi, đáp án nháp và trích dẫn.**

- 10 bản trích tiếng Việt về AI/học máy từ Wikipedia, lưu revision và attribution/CC BY-SA 4.0.
- Có raw snapshot, TXT cố định và manifest checksum. Tổng 33 đoạn, 19.365 byte TXT.
- 40 câu nháp: 13 trực tiếp, 10 diễn đạt lại, 7 từ khóa, 6 nhiều nguồn, 4 ngoài phạm vi.
- 24 dev / 16 test; cùng group_id không đi qua hai split. Chưa dùng điểm test để chọn cấu hình.
- 43 neo vào checksum và vị trí ký tự TXT; không phụ thuộc Block/Chunk. TXT là nguồn dẫn xuất cố định, không phải offset trong HTML.
- Tất cả quote/checksum qua audit; dựng lại offline từ snapshot thành công.
- Suite hiện **47 tests — OK**.
- **0 câu human-approved**. Review gate chặn đủ 40 câu draft; chưa sẵn sàng benchmark kết luận.
- Đọc [bài 03](docs/hoc-cung-du-an/03-pilot-va-neo-bang-chung.md), [hướng dẫn chạy](data/pilot/README.md) và [audit JSON](report/pilot-v1-data-audit.json).

Giới hạn: corpus nhỏ, chỉ trích phần mở đầu; chưa có PDF/OCR/bảng/hình. Câu hỏi do agent soạn và cần người duyệt về nghĩa, độ tự nhiên và độ khó.

## Mốc 02 — Parser và overlap

- Đã sửa mất dấu # thuộc từ (C#), gắn nhầm heading cùng cấp sau khi nhảy cấp.
- Đã sửa đóng code fence quá sớm và mất thụt đầu dòng trong Block code.
- Đã sửa chunk chỉ chứa overlap cũ; phiên bản mới giữ đúng số đơn vị overlap qua nhiều Block.
- Đã đặt phiên bản markdown_v2 và paragraph_aware_window_v2 để phân biệt kết quả.
- Đã chạy **30 tests — OK**; demo hiện tạo 6 Block và 3 Chunk (54, 60, 43 đơn vị).
- Đọc [bài 02](docs/hoc-cung-du-an/02-parser-overlap-va-bang-chung.md) để hiểu bằng ví dụ.
- Có [hướng dẫn gán nhãn pilot](docs/pilot-annotation-guide.md); chưa có 40 câu được duyệt.

Đây vẫn là kiểm tra tính đúng phần mềm. Chưa chạy benchmark chất lượng RAG.

## Mốc 01 đã làm gì?

- Tìm được CPython 3.14.5 qua uv. Lệnh python trước đó trỏ vào Windows Store alias.
- Tạo .venv và cài local project để có lệnh rag-study.
- TXT đọc như chữ thuần; Markdown mới phân tích heading/list/table/code.
- Giữ tiêu đề trong chunk để không mất từ khóa chỉ có ở tiêu đề.
- Chunk lưu offset bắt đầu/kết thúc trong từng Block để lấy lại đúng phần nội dung.
- Validator từ chối corpus thiếu/rỗng, câu hỏi rỗng, quote sai và đáp án không nhất quán.
- Thêm 18 kiểm tra tự động bằng unittest; chạy đạt.
- Tạo data/processed/ocr.document.json và data/processed/ocr.chunks.json.

**Đây là kiểm tra phần mềm, chưa phải đánh giá chất lượng RAG.** Hai câu tự soạn chưa đủ để kết luận thuật toán.

## Tự chạy trên PowerShell

Mở terminal tại It project. Không cần kích hoạt venv:

    .\.venv\Scripts\python.exe -m rag_study inspect data/corpus/ocr_quality.md
    .\.venv\Scripts\python.exe -m rag_study convert data/corpus/ocr_quality.md --output data/processed/ocr.document.json
    .\.venv\Scripts\python.exe -m rag_study chunk data/corpus/ocr_quality.md --max-units 60 --overlap-units 10 --output data/processed/ocr.chunks.json
    .\.venv\Scripts\python.exe -m rag_study validate-eval data/evaluation/questions.example.jsonl --corpus data/corpus
    .\.venv\Scripts\python.exe -m unittest discover -s tests -v

Kết quả hiện tại: **Ran 83 tests — OK**; editable install thành công; convert/chunk lưu JSON; validate-eval đối chiếu được nhãn với nguồn.

## Bạn nên hiểu sau mốc này

- Document là một phiên bản file nguồn.
- Block là đơn vị cấu trúc: heading, đoạn, bảng…
- Chunk là đoạn chia để tìm kiếm; một Block dài có thể thành nhiều Chunk.
- Checksum nhận biết phiên bản; offset chỉ đúng chỗ trong Block.
- Ground truth là đáp án/bằng chứng đã được người kiểm tra, không phải đáp án hệ thống tự sinh.
- Whitespace unit hiện tại không phải token của model.

## Việc tiếp theo

1. RV-01/RV-07: duyệt/cải thiện pilot và viết sâu lý thuyết; agent không tự duyệt thay người.
2. RV-03/RV-05: nối Chunk vào passage bằng source range, khóa separator policy trước so sánh.
3. Hoàn thiện completion/recovery và clean setup để đóng các phần traceability còn lại.
4. Sau đó so chunking/embedding với protocol cố định; chưa mở test để tuning.
5. PDF/OCR/bảng/hình vẫn cần dữ liệu chuẩn và nghiên cứu riêng.
## Quy tắc cập nhật

Mỗi mốc có ngày, việc làm, mã AC nghiệm thu, artifact/lệnh kiểm tra và điều chưa kết luận được. Xem [nhật ký](docs/nhat-ky.md) để biết các quyết định. Chỉ ghi kết quả nghiên cứu sau khi chạy và lưu cấu hình.
## Quy tắc báo lại rủi ro chưa giải quyết

Theo yêu cầu người dùng, mỗi mốc phải rà [sổ rủi ro](docs/RUI_RO.md). Nếu còn rủi ro ảnh hưởng bước tiếp/nghiệm thu, phải báo ngắn trong câu trả lời; không chỉ cập nhật file.

Trước benchmark chính thức, mở test hoặc batch API có phí, rà toàn bộ rủi ro và AC phụ thuộc. Chưa xử lý thì ghi rõ chưa xử lý; không âm thầm bỏ qua hoặc tự đổi draft thành approved. Quy tắc này cũng được giữ trong AGENTS.md cho các phiên sau.

## 30/11/2026 — Đo lại độ trễ console (dev preview)

Câu hỏi cũ, corpus cửa hàng v2, hybrid top 5, temperature 0, streaming, hai lượt liên tiếp mỗi model (8B trước, 3B sau). Đo từ khi gọi answer_question, sau khi chuẩn bị index. 8B: chữ đầu 24,545 / 3,172 giây; xong 31,834 / 9,828. 3B: chữ đầu 7,918 / 0,176; xong 9,272 / 0,882. 3B lượt hai thiếu trích dẫn. Có thể chọn qua Chay-RAG.cmd --chat-model qwen2.5:3b. Giữ mặc định. [Artifact](report/experiments/console-latency-0ab36e50.json). AC-G04/R05, RV-01/RV-02/RV-09 còn mở. Bước tiếp: so sánh nhiều câu khác nhau, cân bằng thứ tự và trạng thái model trước khi đổi mặc định.
30/11/2026 — Review console latency: 6/6 hash scope và 26/26 hash artifact khớp. RV-02 (AC-R02/R05) còn thiếu runner đo, thông tin phần cứng/môi trường đầy đủ, trạng thái cache/model và source map từng lượt. RV-01/RV-07/RV-09: một câu, thứ tự cố định, lượt nhanh nhất thiếu citation. Cần đo lặp có kiểm soát và duyệt độ đúng theo nguồn trước khi chọn mặc định.

## 30/11/2026 — Bổ sung lựa chọn model vào báo cáo đề tài

Mục 4.5 của BaoCao/Bao_cao_Tim_hieu_RAG_v2.docx phân biệt thông số gói, giới hạn VRAM và kết quả dev; 3.5 4B là ứng viên. Word nhận một heading 4.5 và xuất PDF tạm 13 trang. Ba bản Word cũ chuyển vào Thùng rác; đường dẫn lịch sử đến các bản ấy đã nghỉ dùng. AC-G02/R05; bước tiếp là đối chứng có kiểm soát. RV-01/RV-02/RV-07/RV-09 còn mở.
Sau review đã ghi rõ cấu hình lịch sử tại mục 3.4. Bằng chứng phần cứng đo lại bằng nvidia-smi --query-gpu=name,memory.total --format=csv,noheader trả về NVIDIA GeForce RTX 5050 Laptop GPU, 8151 MiB. SHA-256 Word sau chỉnh lý 601eb38682397ae6c4fd4158ff466ee02d976a32c95062a78c613447804fb9a5. Chưa xác nhận trực quan toàn bộ 13 trang.

## 30/11/2026 — Hình minh chứng trong báo cáo đề tài

Trang 14–16 có sáu hình MC1–MC6 về retrieval, source range, latency và phiên console. Đã xuất bằng Word và kiểm tra trực quan ba trang. AC-G02/R05. Các hình diễn giải dữ liệu dev cũ; RV-01/RV-02/RV-07/RV-09 còn mở. Bước tiếp là so model trên nhiều câu khi triển khai.
Reviewer đối chiếu 6/6 hash và cả sáu hình với nguồn. Đã bổ sung lưu ý lượt 3B thiếu trích dẫn dưới MC3 và MC4 sau review; Word vẫn xuất 16 trang.

## 30/11/2026 — Biểu đồ định lượng ngay trong chương 4

Hình 4.1 (trang 8) so số chunk khi đổi ngân sách E5 256/512, overlap 0, trên sáu tài liệu. Hình 4.2 (trang 9) đặt số chunk cạnh số câu đủ neo top 1 trên một tài liệu. Đọc riêng phép đo cấu trúc và phép đo dev. Word xuất 17 trang, đã rà hình và chú thích ở cả hai trang. AC-G02/R05; RV-01/RV-07/RV-09 còn mở. Bước tiếp cần mẫu đa dạng, nhãn duyệt độc lập.

## 07/12/2026 — Bản chính sách và câu hỏi để duyệt

Đã cập nhật trực tiếp chính sách giả định, 10 mục trong một tài liệu. Bộ nhãn gồm 32 câu có đáp án và 8 câu ngoài phạm vi, dự kiến 24 dev và 16 test. Validator của repo kiểm tra cấu trúc, vị trí trích dẫn và mã nhóm, trả về 0 lỗi. Kiểm tra này chưa đánh giá chất lượng RAG. Console chọn đường dẫn chỉ mục theo hash manifest để tránh dùng chỉ mục nguồn cũ.

AC-D01–D08, RV-01/RV-02/RV-07/RV-09. Bước tiếp là duyệt điều khoản và nhãn, đăng ký cấu hình đo trước khi so sánh. Nhãn đều còn draft.

### Phạm vi reviewer

HEAD b2dfde7405add01fdf92478facd2522a72bed6f0

- cc36102ad6b0359918199ce4fd1369c79dbb1450bddef1982cafbffd35ce2ac6  data/corpus-examples/cua-hang-gia-dinh-v2/chinh-sach-mua-hang.md
- 1be42e91393ba25b94a3065f75b09170e51571e921dbcd0236c42d1ec2740bfc  data/corpus-examples/cua-hang-gia-dinh-v2/manifest.json
- d1725a884f269ffae49bb2340e02fb3df44b3f255df8bc79bf8cd341a5813ae3  data/evaluation/store-policy-v2-dev-v1.jsonl
- d385e300998e178120f645e8d89a2c127f91be514aa5b2e2d641b58a9a57f22f  docs/duyet-cua-hang-gia-dinh-v2.md
- d445ee961f05e7eadda376509bcb8ea87b7f400039f9ba823cfb7c04909ecf09  docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md
- 5897c9da0cf0f0802dd7343bd5a53278bd56a4b2d94033d4b0808fc9f5dd4a76  docs/RUI_RO.md
- 3bc445f743d1080c1fe5fbcdc9c97025b4e111c36f40cc44e17692755e8b8f99  scripts/hoi_dap.py

Reviewer khớp HEAD, 7/7 hash và cả 43 neo trích dẫn; 40 ID duy nhất. Kế hoạch phiên C đã ghi mục đích của split theo chủ đề và việc chuẩn bị đường chạy chỉ nạp dev. RV-02 còn mở đến khi có lệnh đo đã xác minh; AC-D05 chờ người duyệt split. Chưa chạy console hay benchmark trên bản mới.

## 07/12/2026 — Cập nhật chính sách đơn lớn và bảo hành

Đã sửa nguồn theo mô tả của người dùng, đồng bộ tám câu liên quan và trích dẫn. Khoảng một triệu đồng là mốc tham khảo để khách liên hệ lập hóa đơn; bảo hành cần tra theo sản phẩm. Validator nhãn không báo lỗi, loader đọc được một tài liệu. AC-D01/D04/D06/D07; RV-01/RV-02/RV-07/RV-09 còn mở. Bước kế tiếp là duyệt nhãn trước khi đo.

Phạm vi reviewer, HEAD b2dfde7405add01fdf92478facd2522a72bed6f0

- 6de2426c97512c9436e705a099bc3b09cd4eb60a65d3d52f2c6940b00e7ae90c  data/corpus-examples/cua-hang-gia-dinh-v2/chinh-sach-mua-hang.md
- 71cd8f410a45cb726aee0f612bb6cf49abd32e5cdd9edc0847f142f8bc295362  data/evaluation/store-policy-v2-dev-v1.jsonl
- 87d9677bac467fa43966299811f4b4343d5094eafa8e6c79ea8aef426773092f  data/corpus-examples/cua-hang-gia-dinh-v2/manifest.json
- fd5f463f8e6c0a24538753790a0b9d7c928ef0fc9226eddf10d3dd981330b09a  docs/duyet-cua-hang-gia-dinh-v2.md
- fc211cace08ea0657bdca07e4535786b1e9d394a787dca12dbc8d9ac223f811f  docs/RUI_RO.md
Reviewer xác nhận 5/5 hash, 46/46 neo khớp nguồn và tám câu đã đồng bộ. AC-D02/D05/D08 chờ duyệt nhãn và split. RV-02 về runner còn mở trước benchmark.

## 07/12 — Mốc đo dev và đối chứng generation

24 câu dev, 10 cấu hình, 3 retriever, 18 đầu ra. Đoạn đầu BM25 đủ neo 19/19 ở cửa sổ 512/0, nhưng generation có thể trộn quy tắc. AC-C01/M03/R02/R05/G02; RV-01/RV-07/RV-09 còn mở. Bước sau là viết báo cáo và duyệt kết quả.

HEAD b2dfde7405add01fdf92478facd2522a72bed6f0

- ce1681c7fb9c346a0f586f0efada3ee23b0bcfbb569e6ba32fb619f54a9b155d  scripts/replay_store_retrieval.py
- 17a9c0116bf943854f80e8da6b409cf9e60f06e3cfeaee3557294f5ec75dbd74  report/06-so-sanh-chunking-va-thiet-ke-danh-gia.md
- cbec150d6d6569bf9a3edc3a1baf85e3d9b80a70f86b9e82c93dd2f7d4a15a3c  docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md
- 71cd8f410a45cb726aee0f612bb6cf49abd32e5cdd9edc0847f142f8bc295362  data/evaluation/store-policy-v2-dev-v1.jsonl
- 6de2426c97512c9436e705a099bc3b09cd4eb60a65d3d52f2c6940b00e7ae90c  data/corpus-examples/cua-hang-gia-dinh-v2/chinh-sach-mua-hang.md

## 07/12 — Báo cáo 15 trang và kiểm tra lại đường chạy

Đã xử lý finding về thời gian: lưu mẫu thô, phiên bản metric/dependency và token overlap thực. Hai lượt đo trùng xếp hạng và 18 văn bản sinh. Word có 7 bảng Heading 5, 6 hình Heading 6, số trang dưới phải, mục lục đã cập nhật. Đã render rà 15 trang. Chạy 239 test phần mềm đạt, thử launcher và /nguon, đo 18 lượt console. AC-G02/L02–L04/R02/R05. Rủi ro còn chờ người dùng: nhãn và chấm độc lập; 16 câu test chưa đánh giá. Nhắc chạy Chay-RAG.cmd, kiểm tra câu đơn lớn, băng keo và giá theo hướng dẫn mục 5.1.

HEAD b2dfde7405add01fdf92478facd2522a72bed6f0

- e5d916cfe65619379ab8d2328db7e5af377ef5da7a283294e27c758337d2b29a  BaoCao/Bao_cao_Tim_hieu_RAG_v2.docx
- 4e380474ff488a6564c75264ed7aa062b916044a48251c330b4149ead1ed3139  scripts/replay_store_retrieval.py
- 049966ee0aa2ccd7d096908d80210e22efd1bb732e7a03e04f031a078c749626  report/06-so-sanh-chunking-va-thiet-ke-danh-gia.md
- 1e3417e6a59cd13ac21137a625b4f037d03c0e3ba7f38abdad36927aaa4879e5  report/14-danh-gia-generation-faithfulness.md
- 83f5a1e32bad9fea4435f1eba500966ac6610c9e0e9c702a11cae1f6668f4232  docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md
- e42873a30c85b36f11898ee81109471974d15e5f13c2aaeed455bc8ab62bd20c  docs/RUI_RO.md
Reviewer xác minh 6/6 hash handoff, số liệu và bố cục 15 trang. Đã sửa tham chiếu chỉ mục cũ ở Bảng 5.1 sang hiện vật nguồn hiện hành, xuất lại Word/PDF và so ảnh của 15 trang. Chỉ trang 10 thay đổi, đã xem lại. SHA-256 bản Word giao người dùng: 8aac9a3f378f71b103028bf1bd44c13c71bce79454986c63bef951827bc0e174. Phần chờ người dùng gồm duyệt nhãn, kiểm tra lại phần chấm và test console; chưa nghiệm thu trên tập test độc lập.
07/12 — Biên tập văn phong: viết lại 20 đoạn và tiêu đề, nối ví dụ băng keo ở phần mở đầu với kết quả thật; diễn giải quy trình, token, cosine, cách đọc bảng. AC-L02/L04/G02. Đã xuất Word kiểm tra, không đổi dữ liệu. RV-01/RV-07/RV-09 còn mở; bước kế tiếp là người dùng đọc và test. Phạm vi reviewer: HEAD b2dfde7405add01fdf92478facd2522a72bed6f0, SHA-256 5CD2A57FC5FE60FC3B124F351F40FF17BFCEE6ADCB3471004BE48606F60FC91B BaoCao/Bao_cao_Tim_hieu_RAG_v2.docx.
Sau review đã định nghĩa vector ở mục 3.2 và k ở mục 4.1 ngay trước khi dùng. Word cuối 15 trang, SHA-256 518C57392595EE7E802465BEF989352961B29C4E69267E4783E7DCC7A020D8AC. Rủi ro và trạng thái nhãn như trên.
07/12 — Đối chiếu cách viết và thân đoạn với mẫu ITProject_Report. Đã chỉnh mở đầu, phương pháp, dẫn bảng, thảo luận và vận hành. Word xuất 17 trang; số liệu dev và trạng thái nhãn như trước. AC-L02/L04/G02; RV-01/RV-07/RV-09 còn mở. Bước sau: người dùng đọc và test. Scope HEAD b2dfde7405add01fdf92478facd2522a72bed6f0.
- 54EDE6327F7F5697A5F7C5CD6FBB1D31F5994CC64C363113F5CAADCA510D7772  BaoCao/Bao_cao_Tim_hieu_RAG_v2.docx
- 850C20B7780363770A6EC43A5BE3A4CB3A5D158076FEFBD60FD88E5CA1EDB209  BaoCao/ITProject_Report.docx
Reviewer đã xác nhận HEAD, 2/2 hash, thân đoạn theo mẫu, 7 chú thích bảng và số liệu ở chương 4. Không có finding mới về biên tập. Phần duyệt nhãn và test độc lập vẫn mở.
10/12 — Tổ chức lại báo cáo thành bốn chương. Chương 1 có 1.1–1.4, chương 2 có 2.1–2.7 và chương 3 có 3.1–3.6. Kiểm tra Heading, chú thích bảng, mục lục. AC-G02/L04. Bước tiếp là đọc và duyệt bản nộp; RV-01/RV-07/RV-09 còn mở. Scope reviewer HEAD b2dfde7405add01fdf92478facd2522a72bed6f0; SHA-256  BaoCao/Bao_cao_Tim_hieu_RAG_v2.docx.

Mốc đánh giá tổng và lập kế hoạch sửa sau phản hồi. Đã đối chiếu bốn chương, Q09/Q10, BM25 và cấu hình console, cập nhật bốn phiên ở đầu plan. AC-L02/L04/G02/R05; RV-01/RV-07/RV-09 còn mở. Bước kế tiếp là khóa ví dụ Q09 và đối chiếu nguồn. Scope HEAD b2dfde7405add01fdf92478facd2522a72bed6f0
- 996b467a3d475ab4e7e6a099dfca101f2a424319506e7561207c0ee7b913f225  docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md
- e443f8bc0c18f4a7f31223ec703bf9cb446cd1df309fc6f823a4005d866c76e9  BaoCao/Bao_cao_Tim_hieu_RAG_v2.docx
Reviewer xác nhận cấu hình và điểm Q09/Q10. Đã sửa chỉ dẫn ưu tiên cũ để trỏ về bốn phiên sửa báo cáo ở đầu kế hoạch.

Chốt mạch chương 2 trong plan: sơ đồ tổng quan trước, giải thích từng khối và lý do chọn công nghệ ngay tại khối, kiểm tra theo Q09. AC-L02/L04; số liệu dev và RV-01/RV-07/RV-09 vẫn như trước. Bước tiếp là triển khai vào Word. Scope HEAD b2dfde7405add01fdf92478facd2522a72bed6f0; SHA-256 5e055346cb2aa645a45007d52e3fe6dfd9a277adc04f1214a61572ff42d6026b docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md

Bổ sung độ tin cậy vào plan bốn phiên: kiểm tra tokenizer BM25, soạn mục hạn chế, bảng lỗi từ truy xuất và generation, thiết kế hai phép thử tùy nguồn lực. AC-L02/L04/R05; RV-01/RV-07/RV-09 còn mở. Bước tiếp: đưa bản thảo đã rà vào Word. Scope HEAD b2dfde7405add01fdf92478facd2522a72bed6f0; ac9c5b59caec49ab25bd8ac3ee84937caa37bca7fd042eccada6b283e25b58ef docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md

Gộp kế hoạch luồng RAG và bổ sung độ tin cậy thành một kế hoạch bốn phiên trong cùng tệp. Đã đối chiếu nội dung, giữ riêng hai phép thử tùy điều kiện. AC-L02/L04/R05. RV-01/RV-07/RV-09 chờ duyệt như trước. Bước tiếp: phiên 1. Scope HEAD b2dfde7405add01fdf92478facd2522a72bed6f0; SHA-256 7969a37218edec2feff0e00b548ef55f093eff94f02b04e4a5f982db46022e6f docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md

Rà lại năm góp ý trước phiên 2: đối chiếu Q09/Q11 từ JSONL, report/06 và report/14; cập nhật giới hạn, đơn vị đo, bảng lỗi và prompt năm hình trong plan. AC-L02/L04/R05; RV-01/RV-07/RV-09 còn mở. Bước tiếp là biên tập Word. Scope HEAD b2dfde7405add01fdf92478facd2522a72bed6f0; SHA-256 e5cac88dc7a98b3d4a1c7e0210b299f4b2def29ae688fe5c2dae02668afd1b97 docs/superpowers/plans/2026-11-28-hoan-thanh-nghien-cuu-rag.md

10/12/2026 — Biên tập bản Word hiện có. Chương 2 theo Q09 từ nguồn tới câu trả lời, năm hình và bảy bước. Bổ sung phân loại lỗi theo chế độ, bảng RQ, giới hạn và phụ lục lời nhắc. Word cập nhật ba mục lục và xuất 25 trang. SHA-256 Word d0f4ae6c2da5fb8f3099bfbf941b9fb610ebab94aee6b077268056f7750c55b4. AC-L02/L04/R05/G02: bằng chứng mô tả dev, chưa nghiệm thu nghiên cứu. RV-01/07/09 còn mở. Bước tiếp: review độc lập bản thảo, sau đó duyệt nhãn và tiêu chí trước khi mở tập kiểm tra.

Sau review 10/12: Reviewer xác nhận 7/7 hash khớp và các kết quả Q09, Q11, RQ khớp dữ liệu. Đã bổ sung tham số BM25, công thức cosine và chi phí duyệt kho, sửa lời văn mục 4.2 và nhấn đậm Q11 oracle. Bản Word cập nhật 26 trang, 3 mục lục, SHA-256 dfa135a3437ba72c60cc09805427cbb6b05cf9d889d64b5e069dbb3826842d7c. Mục 3.5 dùng trích bản ghi thật; thử chụp cửa sổ ẩn không thu được nội dung nên chưa có ảnh chụp thật. Hai phép thăm dò mở rộng chưa chạy. AC-L02/L04, RV-01/07/09 còn chờ duyệt dữ liệu và cách chấm.
10/12/2026 — Bản v3 đã xử lý 11 yêu cầu biên tập. HEAD b2dfde7405add01fdf92478facd2522a72bed6f0, SHA-256 Word 4248D2B43A0F899B689634FCAF2D7D92F6D9EA1995F3277BF33A46B520BE1B19. Rà PDF A4 27 trang, ba mục lục, đối chiếu từng ô bảng và các mục tài liệu tham khảo với v2. Reviewer đối chiếu 7/7 hash, xác nhận các điểm và khoảng trong hình. Chi tiết và vị trí theo trang ở BaoCao/Ghi_chu_giao_v3.md. AC-L02/L04/R05: mốc biên tập. Cần xác nhận động cơ chọn hybrid mặc định nếu muốn giải thích thêm; mã chỉ xác nhận cấu hình. RV-01/07/09 tiếp tục mở, nhãn và chấm chưa được duyệt độc lập. Bước tiếp: người dùng đọc bản giao và xác nhận lý do lịch sử nếu có căn cứ.

10/12 — Chốt bản nộp trên HEAD d44050739ac68247fda7159340009a723936577d. AC-L04/R05/G02: tác giả xác nhận 18/18 phản hồi thống nhất khi đối chiếu. Đã giải thích hòa điểm RRF Q10 theo report/06 và thứ tự mã đoạn trong rag_retrieval.py, cập nhật mô hình README và 12 câu bảo vệ theo Q09. Windows: python -m unittest discover -s tests -q, 239/239 đạt. Word 27 trang A4, ba mục lục; nội dung từng ô bảng trùng HEAD. RV-01/07/09 còn mở với nhãn nháp, chưa mở test nghiên cứu. Bước tiếp: duyệt độc lập bộ nhãn trước benchmark chính thức.
Reviewer xác nhận 6/6 hash handoff khớp, nội dung 18/18, Q10 và lệnh README khớp nguồn. Không có finding cần sửa.
11/12/2026 — V4, bản xin góp ý. AC-L02/L04/R05: chạy scripts/replay_store_retrieval.py --current-dev --retrieval-256 trên 24 câu phát triển, kiểm tra cùng engine, mô hình, nguồn, manifest, nhãn và tokenizer với report/06. Hạng đầu BM25/dense/hybrid là 19/17/18 trên 19, khi lấy hai trong bốn đoạn đều đạt 19/19. Artifact report/experiments/store-dev-256-20261211.json và runner tại 1a9d293. Bảng 3.3, quá trình 1.5, hiện trạng 4.5, Word/PDF 25 trang. Ollama hai lượt khác phiên bản, không đối chiếu độ trễ. RV-01/07/09 còn mở. Tiếp theo duyệt nhãn và tiêu chí trước khi mở test; người dùng chưa yêu cầu gửi thầy.
Sau rà soát: reviewer kiểm 5/5 hash, kết quả và phân vùng dev. Đã bổ sung cả hai cấu hình vào hàng RQ2, ghi rõ cấu hình trong hạn chế và sửa thuật ngữ, trích dẫn lặp. 239/239 kiểm thử phần mềm đạt trên Windows. Word và PDF cuối 25 trang.
