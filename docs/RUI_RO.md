# Sổ rủi ro và việc cần báo lại

28/11/2026 — RV-02 giảm trong bản console gốc: index kiểm digest trước/sau embedding, test đổi tag target đạt; launcher không yêu cầu worktree. Đã chạy ở venv mới cùng máy và replay từ archive. Chưa xác nhận máy khác/Python 3.11. RV-07 giảm phần kiểm tra citation nhờ /nguon; prompt tránh lẫn điều kiện ở vòng thử thứ hai, chưa chứng minh trên tập nhãn độc lập. [Kết quả vòng sửa](../report/experiments/console-fixes-v1/README.md).

Kiểm thử thực dụng 28/11/2026: RV-02 còn mở do cache index xét tag model mà chưa bắt buộc khớp digest; launcher phụ thuộc worktree và cài đặt sẵn, runner đọc DB hiện hành. RV-07: câu trả lời đúng kết luận nhưng lẫn điều kiện sản phẩm; console mới hiện heading, chưa hiện đoạn gốc để chứng minh từng ý. RV-01/RV-09: bốn câu có đáp án từ ba nhóm trên một tài liệu; RV-08: thiếu trang chuẩn cho OCR/bảng/hình. Phát hiện, mức ưu tiên và phép thử sau sửa nằm trong [báo cáo kiểm thử](../BaoCao/Bao_cao_kiem_thu_va_danh_gia_thuc_dung_RAG.md).

Mục 4.4 so retrieval: RV-01/RV-07 còn mở vì chỉ có bốn câu có đáp án và neo nháp. RV-02: đã đóng gói SQLite và mã theo hash; replay độc lập với Ollama/model đúng phiên bản chưa kiểm chứng.

28/11/2026 — Bản Word v2 có bảng BM25/E5 trên một Markdown và bốn câu có đáp án. RV-01/RV-07 còn mở vì neo nguồn chưa duyệt độc lập, nhiều cấu hình chỉ tạo một chunk; không dùng 4/4 làm độ chính xác RAG. RV-08 còn thiếu chuẩn PDF/scan/bảng/hình. RV-02: đã lưu snapshot mã, môi trường, phiên bản metric và tái chạy cùng máy cho kết quả giống nhau; chưa có tái lập độc lập từ môi trường sạch.

28/11/2026 — RV-07 tiếp tục mở cho bản Word: reviewer ghi nhận các mục chunking, embedding, retrieval và generation mới có nội dung mở đầu. Cần nguyên lý, đối chứng, bảng số liệu và tài liệu tham khảo trước khi nghiệm thu AC-L01–L04. Bản sửa nguồn số liệu và mục lục chưa qua confirmation review.
Cập nhật 17/11/2026 — M25 audit static review PASS WITH OPEN ITEMS; gate attribution đã sửa, final confirmation PASS; không chạy tests/benchmark. M24 blueprint reviewer PASS WITH OPEN ITEMS; G2 status và missing progress entry đã sửa, final status confirmation PASS; chưa triển khai. M25 audit xác nhận preview cũ/0 human labels/PDF chỉ có 2 trang rasterized clean; không mở benchmark. M23 reviewer PASS WITH OPEN ITEMS; TATR threshold và document-group split đã xác nhận, chưa chạy parser/OCR. M22 reviewer NEEDS FIX (1 Important/2 Minor); findings đã sửa và final confirmation PASS; không chạy generation benchmark. M21 review PASS WITH OPEN ITEMS; wording findings đã sửa, final confirmation PASS; không đóng AC/benchmark readiness. M20 reviewer xác nhận 1 Important + 2 Minor đã sửa; stale M19/M20 status được đồng bộ, status confirmation PASS; chưa benchmark/backend. M19 confirmation PASS cho wording/protocol, chưa benchmark. M18 tích hợp tại commit 6fda7a0; full suite lịch sử 118 passed + 18 subtests. RV-03/RV-05 đóng trong phạm vi software đã hỗ trợ; RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 vẫn mở.
Yêu cầu người dùng: về sau nếu chưa giải quyết rủi ro thì phải báo lại.

## Khi nào báo?

- Cuối mỗi mốc: cập nhật bằng chứng và báo các rủi ro còn mở ảnh hưởng bước tiếp/nghiệm thu.
- Trước benchmark chính thức, dùng điểm trong báo cáo, mở test hoặc batch API có phí: rà toàn bộ điều kiện phụ thuộc, nhãn/protocol/ngân sách.
- Nếu lỗi tái xuất: mở lại trạng thái và ghi ví dụ, không tiếp tục tuyên bố đã đóng.
- Chưa kiểm tra thì ghi chưa xác nhận. Báo ngắn và dẫn file này; không cần lặp toàn bộ lịch sử.

## Trạng thái hiện tại

| ID | Nội dung | Trạng thái | Bằng chứng / điều còn thiếu |
| --- | --- | --- | --- |
| RV-01 | Draft/corpus nhỏ | CÒN MỞ — P1 | 40/40 draft; 10 bản trích. Cần duyệt, kiểm tra câu ngoài phạm vi và tính đại diện trước kết luận. Reviewer M15 cũng yêu cầu ví dụ gold phải giữ phạm vi/qualifier đầy đủ; spans ví dụ đã mở rộng nhưng vẫn synthetic, không thay human review. |
| RV-02 | Checkpoint/nhận diện mã | ĐÃ GIẢM, CHƯA ĐÓNG HẾT | Có 10cd570 và e4bb513; run v2 có code snapshot/hash, Git/environment, full archive và isolated replay. Còn clean setup, completion/recovery; run v1 giữ giới hạn lịch sử |
| RV-03 | Chunk chưa nối runner | ĐÃ ĐÓNG — software integration | M18 commit `6fda7a0` tích hợp chunk→BM25, parser source map, multi-range metric v2 và opt-in CLI; full suite 118 passed + 18 subtests trên integrated tree; reviewer confirmation 29/29 hashes, không finding mới. AC-C01 đạt. AC-P02 đạt với TXT/Markdown; PDF/OCR chưa có page/bbox mapping nên không dùng làm evidence. |
| RV-04 | benchmark_ready gây hiểu sai | ĐÃ SỬA LỖI KỸ THUẬT | Tách gates; fixture 0 answerable không tự ready. Protocol/data acceptance vẫn chưa đạt và phải báo trước benchmark |
| RV-05 | Strict range/separator/metric proxy | ĐÃ ĐÓNG — implementation contract | M18 khóa half-open source ranges, LF/CRLF map, reject separator ngoài policy, union overlap idempotent và không lấp gap; metric v1/v2, AND/OR; kiểm tra checksum/provenance và test gap/overlap. Reviewer confirmation không finding mới; AC-M03 đạt. Chất lượng/gold labels và benchmark protocol còn thuộc RV-01/RV-09, chưa nghiệm thu. |
| RV-06 | Định dạng ngày duyệt | ĐÃ SỬA | Chỉ YYYY-MM-DD và ngày lịch hợp lệ; compact/week/impossible date bị chặn. Mở lại nếu import mới bỏ validator |
| RV-07 | Lý thuyết chưa đủ sâu | ĐÃ GIẢM, CÒN MỞ — P1 học thuật | M19 đã đọc VN-MTEB, ViRE và model cards. Reviewer phát hiện common token cap không bảo đảm common encoded text và anchors chưa định nghĩa passage qrels; dev đã thêm common source slice qua tokenizer, cấm silent truncation, frozen qrels/evidence-unit rules. Cấu hình ViRE và wording Legal Zalo cũng làm rõ; confirmation review M19 PASS cho wording/protocol; chưa benchmark. M20 đọc Flat/HNSW/IVF/filter/store. M21 đọc BM25/dense/hybrid/reranker; hai Minor về metric ceiling và normalization đã sửa, final confirmation PASS; chưa benchmark. M22 đã thiết kế generation/citation/abstention evaluation; reviewer phát hiện 1 Important về citation metrics và 2 Minor về rỗng/status. Dev đã sửa công thức pair-vs-claim, quy tắc denominator/aggregation và stale progress text; reviewer xác nhận denominator/aggregation/status; mâu thuẫn cuối giữa pair support và complete evidence set đã tách đúng, final confirmation PASS; chưa run. M23 đã thiết kế mixed PDF/native/OCR/layout route và quality metrics, chưa có Vietnamese gold pages hoặc benchmark. Không kết luận model/parser phù hợp trước khi qrels/source pages được human approve. |
| RV-08 | Nguồn scan/giấy phép và corpus chuyển đổi | CÒN MỞ — P1 trước kết luận OCR | Đã audit source PDF và chọn 2 trang (76/119): zero raster-embedded image và kiểm tra trực quan; source license CC BY-NC 4.0 except where otherwise noted. Chưa audit các media/trang còn lại; chưa có 20–30 trang gold, chưa có OCR; license VOER chưa xác minh. Rasterized pages chỉ là scan mô phỏng sạch, không thay scan tự nhiên |
| RV-09 | Corpus RAG seed lệch một upstream và claim nguồn chưa tái lập | CÒN MỞ — P1 trước benchmark, đã giảm một phần | rag-vietnamese-v2 có 6 tài liệu từ 4 tổ chức/nhóm xuất bản (2 Nôm kế thừa, 2 Microsoft, 2 tóm lược AI-assisted từ bài báo). Độ đa dạng tăng nhưng chưa đại diện; chưa có gold questions/evidence. Riêng audit JORIT nêu thêm nguy cơ gold Recall@5 phụ thuộc tập tài liệu retriever đã lấy ra; chưa rõ độ phủ toàn corpus và chưa tái lập số liệu. Chưa review bản dịch/tóm lược. HOU vẫn link-only; ViHERMES gated; ViCH-QA chưa rõ license riêng. Cần nguồn chuyên sâu và protocol/nhãn người duyệt trước khi chấm.
| RV-10 | Chất lượng bản dịch và bản tóm lược nguồn | CÒN MỞ — P1 trước dùng làm corpus nghiên cứu | Cả hai Microsoft lesson có disclaimer dịch AI; cả hai bản dịch và hai summary tiếng Việt chưa được người có chuyên môn rà. Summary corpus v2 vẫn giữ snapshot abstract-level; report M13 đã audit thêm full-text JORIT nhưng cần người duyệt; CTU mới xác minh abstract do PDF không đọc được. Không dùng để gán gold/evaluate cho tới khi human review; nếu không review được thì giới hạn ở demo ingest/học thuật có ghi rõ draft. |

RV-04 đã sửa cờ không có nghĩa benchmark được duyệt.

## Rủi ro vận hành tiếp tục theo dõi

- Run nhiều file chưa có completion marker/transaction. Nếu gián đoạn, không coi partial directory là kết quả hợp lệ.
- Chưa nghiệm thu clean setup/Python tối thiểu 3.11; mới xác nhận 3.14.5.
- Model/OCR/API chưa được đo chi phí; trước chạy lớn phải dự toán/cache.
- group_id không phát hiện hết câu gần trùng về nghĩa; cần duyệt dữ liệu.
- Chưa có corpus PDF/OCR/bảng/hình đủ đại diện và đã audit; hai trang sample không đủ suy kết quả lên các nhóm đó. RV-08 theo dõi license/scan và gold set.

## Đóng rủi ro

Ghi ID, thay đổi, fail trước/pass sau, artifact/version, AC, giới hạn và ngày. Giữ review gốc là ảnh chụp lịch sử; trạng thái hiện tại ở file này và TIEN_DO.md.
Cập nhật 18/11/2026 — M26–M30: chunk strategies và báo cáo M30 được review; đây chỉ là structural accounting trên 6 tài liệu/0 gold questions, không chạy retrieval. Code mới ở worktree riêng, chưa merge; tokenizer thực chưa cài/chưa pin. Không đổi trạng thái AC hoặc rủi ro: RV-01/RV-07/RV-09/RV-10 vẫn mở; RV-03/RV-05 chỉ phản ánh integration baseline đã nghiệm thu.
Cập nhật 18/11/2026 — M31 dùng tokenizer E5 revision đã pin; tokenization calibration PASS, nhưng whitespace-unit chunks có thể vượt giới hạn 512 E5 tokens (ví dụ paragraph-aware 256 units: 10/43 vượt 512). Chưa có token-budget chunker, retrieval run, hay nhãn gold được duyệt; RV-01/RV-07/RV-09/RV-10 còn mở. Tokenizer asset ở data/processed bị ignore; không tải model weights.
30/11/2026 — Review console latency: 6/6 hash scope và 26/26 hash artifact khớp. RV-02 (AC-R02/R05) còn thiếu runner đo, thông tin phần cứng/môi trường đầy đủ, trạng thái cache/model và source map từng lượt. RV-01/RV-07/RV-09: một câu, thứ tự cố định, lượt nhanh nhất thiếu citation. Cần đo lặp có kiểm soát và duyệt độ đúng theo nguồn trước khi chọn mặc định.

07/12/2026 — RV-01/RV-07/RV-09 còn mở. Bộ chính sách gồm một tài liệu giả định, 40 nhãn nháp. Cần người duyệt điều khoản, đáp án và cách nhóm câu trước khi khóa bộ đo. RV-02: các lệnh phát lại cũ phụ thuộc đường dẫn nguồn/nhãn đã thay nội dung; kết quả cũ chỉ mô tả văn bản cũ.

Sau review 07/12: test dành riêng các nhóm hủy/hoàn tiền, giao thiếu/nhầm và bảo hành. RV-01/RV-07: độ khó giữa dev/test có thể khác; cần chốt mục đích của split khi duyệt. RV-02: runner cũ đòi hash lịch sử hoặc tệp toàn dev; cần đường chạy chọn đúng tập cho bộ mới trước phép đo.

07/12/2026 — RV-01/RV-07: phí giao chính xác và bảo hành từng mã cần cửa hàng xác nhận. Chấm câu trả lời theo dữ kiện này; không gán một mức phí hoặc thời hạn cố định khi nguồn chưa quy định.

07/12 — Hồ sơ bản Word và phép đo dev. RV-02: runner --current-dev chạy được, ghi 72 thời gian từng retriever, thời gian embedding, phiên bản metric/tokenizers, hash mã/config/dữ liệu. Kết quả xếp hạng và nội dung sinh trùng khi chạy lại trên cùng máy. Chưa kiểm tra tái lập trên máy độc lập. RV-01/RV-07/RV-09 còn mở vì một nguồn, nhãn draft, chấm generation do trợ lý thực hiện, top 2 lấy cả kho. Chờ người dùng duyệt nhãn/split và test trước khi nghiệm thu nghiên cứu.

10/12 — Tác giả xác nhận đã đọc và đối chiếu đủ 18 phản hồi với chính sách, đồng ý toàn bộ kết quả sơ bộ của AI. RV-01/07/09 còn mở ở phạm vi nhãn, dữ liệu và tính độc lập của đánh giá; việc thống nhất sau khi xem kết quả sơ bộ không phải hai lần chấm mù.
