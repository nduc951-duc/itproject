# Tiến độ tìm hiểu RAG

**Cập nhật: 15/11/2026 — mốc 06: đã sửa gate/ngày duyệt, lưu phiên bản mã và theo dõi rủi ro.**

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
| 3. Chuyển đổi/OCR/bảng/hình | Chưa bắt đầu thí nghiệm | Chưa có converter PDF/DOCX/OCR |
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