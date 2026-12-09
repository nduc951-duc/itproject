# Tiêu chí nghiệm thu nghiên cứu RAG

Phiên bản 1 — 15/11/2026. Áp dụng từ mốc review tổng kết 05.
Đây là tiêu chí nội bộ đề xuất để bám nhận xét thầy; không thay tiêu chí chấm chính thức của giảng viên. Các quy mô nghiên cứu chính cần đối chiếu thời hạn/thực lực trước khi khóa protocol.

## 1. Cách sử dụng

Ba lớp độc lập:
1. **Phần mềm:** chạy đúng hợp đồng và có kiểm tra.
2. **Dữ liệu/phương pháp:** nguồn/nhãn/metric/protocol có thể bảo vệ.
3. **Kết luận nghiên cứu:** có thí nghiệm đủ điều kiện, phân tích và giới hạn.

Trạng thái mỗi AC: CHƯA LÀM / ĐANG LÀM / ĐẠT / KHÔNG ĐẠT / KHÔNG ÁP DỤNG (có lý do). Chỉ ghi ĐẠT khi có artifact, lệnh/bằng chứng, người kiểm tra và ngày.

Mỗi mốc TIEN_DO ghi: AC nào đạt, AC nào còn mở, lỗi nào được tái hiện, và điều chưa kết luận được. Test pass không tự đổi trạng thái nhãn hoặc nghiệm thu nghiên cứu.

Không đặt trước “Recall phải trên 90%” để ép kết quả. Một phương pháp thua baseline vẫn là kết quả nghiên cứu hợp lệ nếu so sánh công bằng, tái lập và phân tích đúng. Nếu có mục tiêu chất lượng/latency sản phẩm thì phải thống nhất và khóa trước test.

## 2. Các cổng tổng

| Cổng | Điều kiện | Hiện trạng sau review |
| --- | --- | --- |
| G0: nền kỹ thuật | CLI cơ bản và test hợp đồng chạy | Đạt baseline; chưa nghiệm thu converter tổng quát |
| G1: sẵn sàng thí nghiệm có nhãn | Nhãn được duyệt, nguồn đúng, protocol/metric khóa | Chưa đạt: 0/40 approved |
| G2: so từng thành phần | Input/output dùng chung, baseline và điều kiện công bằng | Chưa đạt: chunk→BM25/source-range đã tích hợp (AC-C01/M03 đạt phần software); còn dữ liệu/nhãn được duyệt, so sánh component công bằng và bằng chứng thực nghiệm cho các cấu hình. PDF/OCR page/bbox chưa có adapter/gold pages. |
| G3: kết luận toàn RAG | Pipeline đủ, test cuối, oracle/no-RAG, rubric câu trả lời | Chưa đạt |
| G4: bàn giao/bảo vệ | Version mã, artifact, clean setup và giải thích được | Chưa đạt: đã có checkpoint local và archive run/replay; còn clean setup trên Python tối thiểu, completion/recovery, và giải thích sâu. Xem RV-02; checkpoint chưa đồng nghĩa G4 đạt. |

## 3. Tiêu chí chung

- [ ] **AC-G01 — Trạng thái không gây hiểu sai:** tách gate nhãn, toàn vẹn dữ liệu, đủ protocol và accepted; không dùng not allow_draft làm chứng nhận benchmark. Fixture thiếu nhóm answerable có status chưa đủ protocol retrieval.
- [ ] **AC-G02 — Không bỏ sót điều kiện:** mỗi bảng kết quả ghi corpus/version, số câu từng nhóm/split, cấu hình, unit/tokenizer, ngày/môi trường và giới hạn.
- [ ] **AC-G03 — Kiểm tra phần mềm:** toàn suite đạt; mỗi lỗi mới có test tái hiện fail trước sửa và pass sau sửa. Không lấy số test làm chỉ số hoàn thành luận văn.
- [ ] **AC-G04 — Đúng phạm vi:** console quan sát được từng bước; tên đề tài giữ nguyên; thay đổi phạm vi phải ghi trong kế hoạch/progress.

## 4. Nguồn và nhãn

- [ ] **AC-D01 — Nguồn:** 100% file tham gia kết quả có nguồn/quyền dùng, artifact gốc hoặc snapshot, checksum/version và bước chuyển đổi. Hash kiểm tra khớp; không gộp giấy phép văn bản với media.
- [ ] **AC-D02 — Pilot:** 10–15 tài liệu và ít nhất 40 câu là mục tiêu pilot hiện tại. 100% câu dùng chấm chính thức phải được người duyệt đối chiếu câu/đáp án/bằng chứng, ghi tên/ngày; không agent tự duyệt thay người.
- [ ] **AC-D03 — Đủ loại:** câu trực tiếp, diễn đạt lại, tên/mã/số, nhiều bằng chứng, ngoài phạm vi; nhóm bảng/hình/scan phải có tài liệu và nhãn riêng trước khi báo điểm nhóm đó.
- [ ] **AC-D04 — Bằng chứng đúng nghĩa:** tối thiểu nhưng đủ; hỗ trợ mọi ý của đáp án; có tập thay thế nếu tồn tại. Không bắt retriever dùng đúng một đoạn tùy ý khi nguồn khác cũng đủ.
- [ ] **AC-D05 — Split:** khóa dev/test trước tuning; nhóm gần trùng/paraphrase nằm cùng split. Ghi cả kiểm tra group_id và rà ý nghĩa; chỉ group_id không chứng minh hết leakage.
- [ ] **AC-D06 — Ngoài phạm vi:** kiểm tra toàn corpus và ghi lý do không trả lời được; không gán từ kết quả retriever rỗng.
- [ ] **AC-D07 — Validator:** từ chối hash/quote/offset sai, bool giả integer, ID trùng, evidence set rỗng, group xuyên split, review không hợp lệ và ngày không đúng chính xác YYYY-MM-DD.
- [ ] **AC-D08 — Kiểm tra chéo:** ít nhất 20% nhãn được người thứ hai kiểm tra nếu có thể; báo bất đồng và phân xử. Nếu chỉ một người, kiểm tra lại có ghi nhật ký và nêu hạn chế, không khai là independent agreement.
- [ ] **AC-D09 — Corpus nghiên cứu chính:** mục tiêu khởi đầu 40–60 tài liệu/180–240 câu như master plan; chốt quy mô và phân bố trước benchmark cuối. Nếu thu hẹp, ghi lý do và hạ phạm vi kết luận; không lấy pilot nhỏ thay kết luận phổ quát tiếng Việt.
- [ ] **AC-D10 — Corpus nguồn có provenance và quyền rõ:** mọi file ingest có revision nguồn, license/ghi công, checksum byte và mô tả chuyển đổi; nguồn link-only không được ingest; corpus nguồn tách khỏi bộ câu hỏi đánh giá. Claim định lượng trong nguồn phải gắn nhãn nguồn tự báo cáo cho tới khi được kiểm tra/tái lập. Không tuyên bố đại diện nếu chưa có kế hoạch độ phủ và người duyệt.

- [ ] **AC-D11 — Độ đa dạng và loại nguồn corpus:** manifest phân biệt snapshot nguồn, bản dịch, bản tóm lược do dự án viết và link-only; ghi ngôn ngữ gốc, revision/DOI, publisher, quyền, chuyển đổi và trạng thái human review. Có ít nhất 3 tổ chức nguồn độc lập trước khi tuyên bố corpus đa nguồn; nguồn gated/thiếu quyền không ingest; chưa human-review thì không dùng tài liệu đó làm gold evidence.

## 5. Document, converter và provenance

- [ ] **AC-P01 — Contract rõ:** Document/Block/Chunk/index record tách biệt, có version và ví dụ serialized; thay converter/chunker không nhầm cache hay ID.
- [x] **AC-P02 — Map về gốc:** mọi đoạn dùng làm bằng chứng có original-source range/page/bbox phù hợp. Không dùng offset trong Block chuẩn hóa như offset TXT/HTML/PDF. M18 verified source mapping for supported TXT/Markdown inputs. PDF/OCR page/bbox mapping remains unsupported and is not claimed.
- [ ] **AC-P03 — Lỗi chuyển đổi:** file rỗng/hỏng/không hỗ trợ và nội dung bị bỏ được báo; không âm thầm xem thành công nếu mất dữ liệu.
- [ ] **AC-P04 — So converter:** tối thiểu hai phương pháp/cấu hình cho trường hợp đang nghiên cứu, trên cùng trang/tài liệu chuẩn; giữ thứ tự đọc, tiếng Việt, bảng và vùng hình.
- [ ] **AC-P05 — OCR:** bộ 20–30 trang tham khảo có bản chép chuẩn, gồm scan khó; CER/WER định nghĩa normalization/tokenization; thống kê lỗi dấu và ảnh hưởng downstream. Nếu số trang khác, chốt lý do trước chạy.
- [ ] **AC-P06 — Bảng:** chấm cell cùng quan hệ hàng/cột, tiêu đề và đơn vị; có câu hỏi cần đọc bảng, không chỉ OCR đủ chữ.
- [ ] **AC-P07 — Hình:** so text-only, OCR và mô tả hình khi phù hợp; đánh giá fact/quan hệ bằng rubric; giữ ảnh/caption. Nếu không dùng VLM, ghi rõ giới hạn và không tuyên bố “hiểu hình” qua OCR.

## 6. Chunking

- [x] **AC-C01 — Nối luồng:** runner index đúng đầu ra chunker được chọn. Thay cấu hình làm đổi passage/index khi nguồn phù hợp; metric vẫn dùng cùng ground truth gốc. M18 integrated at commit `6fda7a0`; synthetic integration verifies changed max_units changes indexed passage count while source anchors stay fixed.
- [ ] **AC-C02 — Đếm đúng:** tokenizer/count unit, model limit, truncation, kích thước/overlap thực tế được ghi. Không gọi whitespace unit là model token.
- [ ] **AC-C03 — So chiến lược:** baseline độ dài cố định, recursive đoạn/câu, cấu trúc và semantic có mô tả nguyên lý/chi phí. Semantic có thể ở gói nâng cao riêng nhưng phải báo phần chưa khảo sát nếu chưa làm.
- [ ] **AC-C04 — Kiểm tra cấu hình:** tối thiểu hai kích thước và hai mức overlap trên nhóm phương pháp phù hợp; không cần quét mọi tổ hợp. Mọi phương pháp chưa thử ghi rõ.
- [ ] **AC-C05 — Công bằng:** cùng nguồn/câu hỏi/retriever; báo top-k và token/context budget. Có phép đối chiếu cùng budget để chunk dài không được lợi do nhiều ngữ cảnh.
- [ ] **AC-C06 — Bất biến dữ liệu:** không mất ý/source range; không chunk chỉ có overlap cũ; không vượt limit mà im lặng; thử heading, bảng, code, Unicode, đoạn rất dài, empty, overlap tối đa.

## 7. Metric và đánh giá

- [ ] **AC-M01 — Định nghĩa trước chạy:** unit relevance, cutoff, AND/OR, overlap, denominator và macro/group mean được ghi, có ví dụ tính tay.
- [ ] **AC-M02 — Proxy ghi đúng tên:** không gọi source_document_rr hiện tại là passage MRR hoặc accuracy câu trả lời.
- [x] **AC-M03 — Chính sách neo qua separator:** khóa cách dùng neo atomic/whitespace; kiểm tra hai phần chữ đủ nhưng thiếu newline, chunk bị cắt giữa quote và các tập thay thế. Nếu đổi metric, đặt version và giữ khả năng đọc kết quả cũ. M18 locks strict range union/no-gap-fill, AND/OR behavior and v1/v2 metric versions; synthetic edge tests pass.
- [ ] **AC-M04 — Không cộng trùng:** kết quả cùng nguồn/range không làm tăng recall giả; nhiều anchor cho cùng một fact phải được rà để tránh trọng số kép.
- [ ] **AC-M05 — Qrels:** muốn passage MRR/nDCG/MAP thì phải có relevance labels cùng unit và grade tương ứng; không suy từ “cùng file” thành passage liên quan.
- [ ] **AC-M06 — Không có đáp án:** không chấm relevance null thành 0/1 tùy tiện; chấm refusal riêng khi có generator/answerability model.

## 8. Embedding và vector index/store

- [ ] **AC-B01 — Embedding:** tối thiểu 3 ứng viên trong phạm vi phần cứng, có ít nhất một model chuyên tiếng Việt và một đa ngôn ngữ; model card/revision/license/preprocessing/prefix được ghi.
- [ ] **AC-B02 — Đầu vào công bằng:** cùng nội dung trong giới hạn chung để so model; khả năng long-context riêng là thí nghiệm khác. Báo truncation và normalization/dimension.
- [ ] **AC-B03 — Đo và phân nhóm:** retrieval metrics cùng encode time, RAM/VRAM, dung lượng; báo nhóm có dấu/không dấu, diễn đạt lại và tên/mã. Không dùng điểm STS thay kết quả retrieval.
- [ ] **AC-V01 — Exact reference:** cùng vector/metric, lấy exact top-k làm mốc; ANN recall tách khỏi relevance recall.
- [ ] **AC-V02 — So index/store:** ít nhất Flat/HNSW và hai cách lưu (ví dụ FAISS+metadata so với vector DB); kiểm tra filter/update/delete và đồng bộ metadata.
- [ ] **AC-V03 — Scale hợp lý:** ít nhất hai quy mô khi kết luận về scaling; dùng dữ liệu thật hoặc benchmark kỹ thuật tách riêng. Nếu corpus quá nhỏ, kết luận chỉ trong corpus nhỏ, không bịa ưu thế ANN.
- [ ] **AC-V04 — Thời gian/bộ nhớ:** ghi index time, p50/p95 sau warm-up và lặp đủ để nêu phương pháp, số lần, độ biến động; chi phí bộ nhớ/dung lượng đi kèm chất lượng.

## 9. Retrieval và reranker

- [ ] **AC-T01 — Baseline minh bạch:** BM25 có ví dụ tính tay và đối chiếu công thức nguồn gốc; công bố analyzer và variant, không tự nhận parity thư viện.
- [ ] **AC-T02 — So retrieval:** BM25/dense/hybrid cùng dữ liệu và điều kiện; fusion có công thức/normalization/params; báo theo nhóm câu hỏi.
- [ ] **AC-T03 — Rerank:** so không rerank/có rerank trên cùng candidate pool, cutoff và context budget; ghi model revision, gain và latency tăng.
- [ ] **AC-T04 — Phân tích lỗi:** tách candidate thiếu bằng chứng khỏi candidate có nhưng xếp thấp; có bảng theo từng câu và ít nhất ví dụ được/mất lợi.

## 10. Sinh câu trả lời và toàn RAG

- [ ] **AC-E01 — Chạy đủ pipeline:** nguồn → converter → chunk → index → retrieve → rerank/chọn context → generate → citations; mỗi bước có log đủ truy nguồn.
- [ ] **AC-E02 — Đối chứng:** LLM không RAG, baseline RAG, cấu hình chọn trên dev và oracle context; cố định LLM/prompt/decoding/budget trong từng so sánh.
- [ ] **AC-E03 — Đánh giá đủ nhóm:** correctness/completeness, faithfulness, citation precision/coverage; refusal đúng trên unanswerable và refusal sai trên answerable. Báo số mẫu mỗi nhóm, không một accuracy tổng che hết lỗi.
- [ ] **AC-E04 — Rubric chấm:** có định nghĩa 0/1/2 hoặc thang rõ, ví dụ chuẩn, người chấm và phân xử. LLM judge có model/prompt; kiểm tra mẫu với người trước khi tin.
- [ ] **AC-E05 — Test cuối:** khóa cấu hình/rubric trước test, lưu dự đoán từng câu và log mở test; không chọn mô hình từ điểm test.
- [ ] **AC-E06 — Phân tích kết luận:** metric macro/nhóm, độ bất định hoặc bootstrap paired theo câu hỏi khi phù hợp, ablation và trường hợp lỗi. Một run timing đơn không được gọi benchmark latency.

## 11. Tái lập và bàn giao

- [ ] **AC-R01 — Checkpoint:** có commit/tag local cho phiên bản đưa vào kết quả; working tree sạch hoặc dirty diff được fingerprint/đóng gói. Không có commit thì chưa nghiệm thu tái lập.
- [ ] **AC-R02 — Manifest đủ:** code commit/hash, dependency versions, Python/OS/phần cứng, seed, dữ liệu/model/config/checksum, query split/IDs, cache state và metric version.
- [ ] **AC-R03 — Run hoàn chỉnh:** manifest, selected questions, rankings/predictions, summary và completion status; interruption không để partial run bị coi complete; chạy lại không ghi đè.
- [ ] **AC-R04 — Replay:** BM25 deterministic tái lập ranking/metric trên phiên bản đã khóa; chấp nhận sai số số học theo ngưỡng ghi trước (gợi ý 1e-9). Timing không đòi giống tuyệt đối.
- [ ] **AC-R05 — Artifact báo cáo:** đóng gói toàn bộ run được trích dẫn hoặc chỉ ra artifact lưu trữ bền vững/checksum; không chỉ giữ summary trong khi predictions chỉ tồn tại ở runs bị ignore.
- [ ] **AC-R06 — Clean setup:** cài/chạy từ repo mới theo README, trên Python đã công bố hỗ trợ. Hiện khai >=3.11 nhưng mới xác nhận 3.14.5; cần kiểm tra version tối thiểu hoặc điều chỉnh support.
- [ ] **AC-R07 — Ngân sách:** trước batch lớn có dự toán số lượt/token/thời gian/dung lượng; cache theo input/model/config, ghi chi phí thực. Không có chi phí thì ghi local/no paid API.
- [ ] **AC-R08 — Dữ liệu dẫn xuất:** thay LF/CRLF, converter hoặc model phải đổi key/version phù hợp; snapshot không bị Git tự biến đổi làm sai hash.

## 12. Tiêu chí hiểu sâu để bảo vệ

- [ ] **AC-L01 — Reading note:** mỗi thành phần có nguồn gốc/official docs đã đọc phần cần thiết; phân biệt “đã xem abstract” với “đã nghiên cứu phương pháp”.
- [ ] **AC-L02 — Giải thích thuật toán:** mô tả input/output, công thức/giả định, độ phức tạp và ưu nhược điểm; có ví dụ tính tay hoặc walkthrough.
- [ ] **AC-L03 — Bảng quyết định:** mỗi phương pháp có khi nên dùng/khi không, dựa cả lý thuyết và số đo; chỉ kết luận trong phạm vi thực nghiệm.
- [ ] **AC-L04 — Báo cáo theo RQ:** mỗi RQ có bảng/đồ thị, lỗi đại diện và giới hạn; trình bày rõ tự cài phần nào, gọi thư viện/model phần nào. Không để công nghệ/UI lấn nội dung tìm hiểu.

## 13. Những điểm ưu tiên nghiệm thu ở bước tới

1. AC-R01/R02: checkpoint và phiên bản mã của run.
2. AC-G01: sửa readiness flag sau regression test tái hiện.
3. AC-D02/D04/D06/D07: duyệt nhãn, neo đủ ý, câu ngoài phạm vi và ngày review.
4. AC-L01/L02: tăng độ sâu lý thuyết song song cài đặt.
5. AC-P02/C01/M03 software contract đã có cho TXT/Markdown; còn validate trên corpus/page evidence được duyệt, so chunking/retrieval components và mở rộng PDF/OCR mapping.
6. Chỉ mở phép so chunking/embedding chính thức sau khi các điều kiện phụ thuộc đạt.

## 14. Mẫu biên bản nghiệm thu cho từng mốc

- Mốc / ngày / phạm vi:
- Mã phiên bản và artifact:
- AC đề nghị nghiệm thu:
- Lệnh kiểm tra và kết quả:
- Dữ liệu/split/cấu hình:
- Lỗi còn mở, mức ưu tiên:
- Người kiểm tra:
- Kết luận: đạt / đạt phần nền / chưa đạt:
- Điều được phép kết luận và giới hạn:
- Bước tiếp theo:

Không tick AC trong tài liệu này chỉ dựa vào kế hoạch sẽ làm; biên bản phải có bằng chứng đã thực hiện.
