# Nhật ký thực hiện

## 15/11/2026 — Mốc 01

Repo: C:\Nam 4\It project, nhánh study/foundation. Làm tuần tự theo yêu cầu. Dùng nhánh riêng tại thư mục người dùng chỉ định; repo mới chưa có commit nên chưa tạo linked worktree.

Ruling: dùng unittest chuẩn Python thay pytest ở mốc nền — tránh dependency chưa cần; lệnh kiểm tra nằm trong TIEN_DO.md.

Đã tìm CPython 3.14.5 qua uv. Lỗi python trước đó do Windows Store alias. Tạo venv, editable install thành công.

Trước sửa: 18 tests, 7 failures và 2 errors. Nguyên nhân: thiếu offset trong Block; heading bị bỏ; TXT bị phân tích Markdown; validator chấp nhận tập câu hỏi/corpus rỗng, đáp án rỗng thay null, không chuyển UnicodeDecodeError thành validation error. Sau sửa: 18/18 đạt.

Demo convert/chunk/validate-eval chạy thành công. JSON sinh tại data/processed (Git ignore). Chưa đo chất lượng RAG.

Thêm hướng dẫn học Document/Block/Chunk, tổng quan bản nháp và bảng đọc ba nguồn. Hai bài báo chỉ mới kiểm tra abstract, chưa khai báo đọc đầy đủ.

Tiếp theo: parser edge cases, provenance độc lập converter, corpus thật và pilot người kiểm tra. Không kết luận model hay phương pháp tối ưu.
## 15/11/2026 — Mốc 02

Bổ sung 12 tests cho parser/chunker. Đã xác nhận 7 tests mới thất bại trước khi sửa; tổng 30 tests đạt sau sửa.

Nguyên nhân: regex heading xóa dấu # thuộc nội dung, hierarchy lưu theo độ dài đường dẫn thay vì cấp thật, code closing chỉ dùng startswith, strip làm mất indentation, và boundary selection cho phép tạo chunk chỉ gồm overlap.

Ruling: overlap v2 giữ chính xác số đơn vị và không tạo cửa sổ không có nội dung mới. Chỉ ưu tiên ranh giới Block khi cửa sổ dài hơn overlap; nếu không thì dùng giới hạn chiều dài. Đổi tên strategy để kết quả trước/sau không bị đánh đồng.

Converter Markdown đổi sang markdown_v2. Chưa tuyên bố CommonMark đầy đủ. Đã đọc quy tắc liên quan tại https://spec.commonmark.org/0.31.2/ ngày 15/11/2026.

Demo convert/chunk/validate-eval đều đạt, 6 Block và 3 Chunk có độ dài 54/60/43. Chưa có benchmark retrieval.

Thêm bài 02 và hướng dẫn chuẩn bị pilot. Việc kế tiếp: neo bằng chứng gốc độc lập parser và tìm corpus có quyền dùng rõ ràng; không coi hướng dẫn là bộ pilot hoàn thành.
## 15/11/2026 — Mốc 03

Xây pilot văn bản AI/học máy: 10 lead section Wikipedia theo revision cụ thể; 33 paragraph, 19.365 byte TXT, 40 câu nháp (24 dev/16 test), 43 anchors. Snapshot/raw checksum, license/attribution và giới hạn được ghi tại data/pilot.

Ruling: dùng TXT dẫn xuất cố định làm nguồn neo cho pilot đầu. Nó độc lập downstream parser/chunker, nhưng không phải offset HTML/PDF. Raw HTML/revision được giữ để truy ngược; bộ PDF/OCR/bảng/hình sẽ cần annotation riêng.

Ruling: 40 câu do agent soạn/đối chiếu nguồn vẫn là draft; không thay cho duyệt độc lập. Lệnh require-reviewed chặn đủ 40 câu. Không chạy benchmark để đưa kết luận chất lượng khi chưa duyệt.

Schema v2: evidence_sets AND/OR, checksum toàn nguồn, offset ký tự original decoded text, review và group/split validation. Giữ tương thích mẫu v1.

TDD: bổ sung test source anchors/review, extraction reference/table/error notice, và chống ghi đè nhãn đã sửa. Suite 47/47 đạt. Corpus builder gặp HTTP429; giữ snapshot đã tải và tiếp tục sau khi giãn request. Lỗi hiển thị Wikipedia bị lọt vào paragraph đã có test tái hiện rồi sửa.

Offline rebuild từng gặp mismatch do JSON mới tạo dùng newline Windows. Chuẩn hóa riêng hai JSON draft mới trong phiên này sang LF, sau đó offline rebuild khớp. Raw snapshot giữ nguyên byte và dùng -text trong Git để giữ checksum. Không chuẩn hóa snapshot bằng tay.

Audit kiểm tra hash TXT/raw, revision, quote exact, ID/group split; không đo Recall/MRR hay chất lượng câu trả lời. Bản xem để duyệt là file sinh tự động; sửa nhãn gốc JSONL rồi chạy lại audit.
## 15/11/2026 — Mốc 04

Theo hướng triển khai tuần tự, xây bộ đo trước khi so chunking. Nhãn human-review còn thiếu không ngăn phát triển/chạy kiểm tra kỹ thuật trên dev, nhưng không được tự duyệt nhãn hoặc dùng điểm test.

Ruling: baseline mới dùng paragraph nguyên gốc TXT để có source range trực tiếp, không map sai offset Block đã chuẩn hóa về bản gốc. Chưa so chunking hoặc giới hạn token; ghi rõ đơn vị paragraph.

BM25 tự cài đặt positive IDF, NFC/casefold/Unicode word runs, query term binary, k1=1.2/b=.75. Đối chiếu tài liệu BM25Similarity chính thức của Lucene; không tuyên bố parity điểm Lucene.

Metric: đủ neo nguồn qua hợp khoảng, best alternative AND/OR, source document recall và inverse first source-hit passage rank. Không báo passage MRR/nDCG khi chưa có qrels tương ứng. Câu ngoài phạm vi có relevance metric null, loại khỏi macro; chưa có answerability/generation.

TDD: bộ retrieval chưa tồn tại được xác nhận trước triển khai, sau đó 19 tests thuật toán/coverage đạt. Runner có 9 integration tests cho review gate, không preview test, không ghi đè run, nhãn sai và unanswerable. Toàn suite 75/75 đạt.

Đã chạy một preview 24 dev, 22 answerable +2 unanswerable, k=5; không chạy test và không tuning. Macro evidence_recall=0.8863636364; all_evidence_success=0.8636363636. Đây là điểm draft, không phải kết quả benchmark hay độ đúng câu trả lời.

Pilot-031: source recall=1 nhưng evidence recall=0 do trả về sai đoạn trong đúng file. Pilot-010 và pilot-032 cũng thiếu bằng chứng. Config/summary sao chép vào report/experiments/bm25-dev-preview-01; prediction đầy đủ ở runs (ignored). Mỗi run giữ hash, config, selected questions và môi trường. Timing chỉ một lượt chẩn đoán, không benchmark latency.

Thêm bài 04 và report/02-bm25-baseline.md, cập nhật TIEN_DO.md. Chưa thay nhãn review hoặc đáp án nào.
## 15/11/2026 — Mốc 05: review và nghiệm thu

Theo yêu cầu người dùng, review trực tiếp tuần tự; không tuyên bố reviewer độc lập. Không sửa production code hoặc nhãn trong mốc này.

Chạy toàn suite: 75/75 OK. Audit checksum 10 TXT +10 raw đạt. Replay 24 dev bằng working tree hiện tại khớp 4 metric tới 1e-12; không chấm test. Điều đó không giải quyết thiếu mã phiên bản/commit cho tái lập lâu dài.

Findings RV-01..RV-07 được ghi trong report/2026-11-15-review-tong-ket.md. Reproduce script và JSON tại report/reviews/2026-11-15; synthetic probes không thay pilot. Đã xác nhận benchmark_ready=true với 0 answerable và review date dạng compact được chấp nhận; metric strict không tính đủ quote nếu thiếu khoảng trắng giữa hai phần đã lấy.

Thêm docs/TIEU_CHI_NGHIEM_THU.md: cổng software/data/protocol/research/delivery, tiêu chí có ID, artifact và cách xác nhận. Bổ sung master plan/README/progress; các finding vẫn mở.

Ruling: không tự đặt threshold Recall để coi thuật toán thắng là điều kiện nghiệm thu. Ưu tiên độ đúng phép so sánh, nhãn, tái lập và khả năng giải thích; ngưỡng chất lượng ứng dụng phải được thống nhất trước test nếu có yêu cầu.

Ruling: mốc này là review và tài liệu tiêu chí, không sửa âm thầm thuật toán sau khi đã lưu điểm. Các fix tiếp theo phải có test tái hiện và phiên bản/biên bản rõ ràng.
## 15/11/2026 — Mốc 06

Người dùng yêu cầu ghi nhớ và báo lại các rủi ro tương lai còn mở. Đã tạo docs/RUI_RO.md và AGENTS.md, cập nhật TIEN_DO.md.

Checkpoint nền local: 10cd570. Raw snapshots giữ nguyên byte, -text -diff để không in HTML khổng lồ; kiểm tra whitespace source không coi blank EOF của file sinh tự động là lỗi. Không sửa snapshot để làm đẹp check.

TDD cho readiness/date/provenance: tái hiện fail trước sửa; sau sửa 83/83 tests đạt. Checkpoint implementation e4bb513.

Run v2 tách integrity/review/sample/protocol gates, không tự chứng nhận benchmark. Ngày compact/week và impossible calendar bị chặn.

Code snapshot dùng explicit Python sources + pyproject, canonical LF, không đọc .env. Manifest lưu code hashes, Git/dirty, installed versions, CPU, seed/cache và metric version.

Đã chạy dev preview 02 từ e4bb513 sạch, không test. Hash mã 8b8f90ce3ee656e6aa7cc8a69cfe2aca37bb7a1cf3fc16b73705bc091bf75f64; 17 file mã. Replay isolated từ snapshot cho metric/hash giống nhau. Full run lưu vào report/experiments/bm25-dev-preview-02.

RV-04 lỗi cờ và RV-06 định dạng được sửa. RV-02 giảm nhưng chưa đóng hết. RV-01/03/05/07 còn mở và đã báo lại. Mọi nhãn pilot giữ draft.