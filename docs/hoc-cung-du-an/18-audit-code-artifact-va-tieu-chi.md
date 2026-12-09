# Bài 18 — Đối chiếu kế hoạch RAG với code và bằng chứng đang có

**Cập nhật:** 17/11/2026 — audit tĩnh trên repo hiện tại; không chạy tests, benchmark, model hoặc API ở mốc này.

## Mục tiêu

Tách bốn việc thường bị gộp thành “đã làm”: (1) có code, (2) có test/code-level evidence, (3) có data/label được duyệt, (4) có kết quả nghiên cứu. Một artifact ở lớp trước không tự chứng minh lớp sau.

## 1. Phần đang chạy trong repo

Static read của `rag_study/cli.py`, `ingest.py`, `chunking.py`, `retrieval.py`, `retrieval_experiments.py`, `retrieval_metrics.py`, `models.py`, `evaluation.py` cho thấy CLI hiện có:

| Command | Hành vi thực | Input hiện hỗ trợ | Giới hạn |
|---|---|---|---|
| `inspect` | parse và in Document JSON | TXT/Markdown UTF-8 | không PDF/DOCX/OCR |
| `convert` | lưu Document JSON | TXT/Markdown | converter v1/v2 riêng cho text/Markdown |
| `chunk` | paragraph-aware window và source span | Document TXT/MD | unit là whitespace-delimited, không model token; chưa có các chunking alternatives trong CLI |
| `validate-eval` | kiểm cấu trúc, source evidence, group split, review metadata | JSONL + corpus | structural validator không xác nhận con người đã duyệt thật |
| `search-bm25` | lexical search trên paragraphs TXT | TXT | custom educational BM25; không dense/vector store |
| `evaluate-bm25` | baseline retrieval paragraphs hoặc opt-in chunk passages; lưu run artifacts | TXT corpus + qrels | không generation/answer accuracy; draft preview không phải benchmark |

`Document`, `DocumentBlock`, `Chunk`, `SourceRange`, `SourceMapSegment` có trong `rag_study/models.py`. Hiện chưa có `DocumentRevision`/media Asset model riêng như blueprint M24 đề xuất; Document gắn hash, format/converter và source length. `rag_study/ingest.py` giới hạn `.md/.markdown/.txt`, xác thực mapping ở decoded text codepoints; PDF page/bbox chưa có.

BM25 formula/tokenizer được tự cài trong `retrieval.py`; tokenization giữ dấu, tách Unicode word runs theo âm tiết. `retrieval_metrics.py` có source-range coverage versions; `chunk_passages.py` nối Chunk→passage đã tích hợp M18. Đây là phần software research harness hiện có, không phải hybrid/semantic RAG.

## 2. Đối chiếu evidence artifact

| Artifact | Chứng minh được | Không chứng minh được |
|---|---|---|
| M18 integration commit `6fda7a0` + historical suite 118 passed/18 subtests | contract TXT/Markdown chunk-to-BM25, source range và unit tests/integration theo snapshot M18 | parser/OCR PDF, empirical relevance, qrels đúng, chất lượng RAG toàn phần |
| `report/experiments/bm25-dev-preview-02/manifest.json` | run archive có config, corpus hashes, source code snapshot, old commit `e4bb513…`, Python 3.14.5, no seed/stochastic BM25 | kết quả trên current M18 tree; clean install trên >=3.11; repeated timing benchmark |
| preview `summary.json` | 24 dev drafts (22 answerable, 2 no-answer), k=5; evidence_recall 0.8864, all_evidence_success 0.8636, source_document_recall 0.9318, source_document_rr 0.875 ở metric/run cụ thể; `benchmark_ready=false`, review/protocol gates false | answer correctness, passage MRR/nDCG, approved-label benchmark, generalization, hoặc điểm current code |
| `data/evaluation/pilot-v1-review.md` + `data/pilot/README.md` | 40 draft questions, 24 dev/16 test, 43 ranges, 10 short Wikipedia text extracts; draft categories/splits/provenance structure | 40 nhãn gold đúng/đủ; reviewer approval; corpus đại diện/đủ dài |
| `data/pilot/raw/msu-basic-vietnamese/` | two page extraction/audit candidate, checksum/attribution metadata, synthetic clean raster from PDF | natural scan OCR test, full-media rights audit, 20–30 gold pages, OCR CER/WER result |
| M19–M24 lesson/reports + agent review artifacts | research methods/protocols reviewed for scoped doc consistency and claims | experimental comparison/model choice/benchmark readiness |

Preview metrics phải được giữ như history của exact run. Run snapshot dùng commit cũ trước integration M18 và `source_range_coverage_v1`; không tái diễn giải thành score cho code hiện tại hoặc dùng làm model winner. Run có single timing/no warm-up/repetition và chính manifest ghi không phải latency benchmark.

## 3. Checklist theo trạng thái bằng chứng

| Nhóm | Hiện trạng | Việc còn thiếu lớn nhất |
|---|---|---|
| G0/console | baseline CLI và contract software có; historical tests qua ở commit tương ứng | clean setup và validate CLI sau thay đổi mới nếu sau này cần nghiệm thu |
| Source/provenance | TXT/MD byte hash/source map và source ranges | xác minh quyền từng source/media, phiên bản corpora, translated/summary review |
| Human qrels | schema, validator, review queue | 40/40 answer/source/rationale review, second review/adjudication, unanswerable toàn-corpus audit |
| Converter | TXT/MD only | PDF/OCR/DOCX/table/image assets + bbox/page, failure/partial policy |
| Chunking | một paragraph-aware window integrated | implement/compare recursive sentence/structure/semantic; token counts và budget fairness |
| Embedding/index | design papers, no local model/index | hardware/license/model selection, exact dense, vector store, ANN-vs-exact |
| Retrieval | local BM25 code; one old draft dev preview | approved qrels run; dense/hybrid/rerank fixed candidates; error table by query |
| Generation | evaluation protocol only | generator/prompt/model, citations/abstention output and human-calibrated rubric |
| Run/replay | preview manifest/code archive and replay evidence exist; RV-02 partial | clean setup >=3.11, current integrated run snapshots, atomic completion/recovery, artifact durability |
| Acceptance | 3/63 checked = 4.8% | no checkbox added by M19–M25 docs/reviews; empirical and source/data criteria remain open |

`docs/TIEU_CHI_NGHIEM_THU.md` currently reports G2 unaccepted. AC-C01/M03 and AC-P02 are checked only for supported software/TXT/Markdown scope. PDF/OCR mapping, labels, fair comparisons, and empirical validation are explicitly not accepted.

## 4. Thứ tự còn làm, chỉ rõ gate

### Có thể tiếp tục làm không cần nhãn

1. Clean-install/replay implementation review và status audit, khi người dùng yêu cầu chạy kiểm tra; ghi riêng software evidence.
2. Viết annotation decision sheet/rubric, giữ toàn bộ draft; không đổi status sang approved.
3. Implement console conversion/pipeline interfaces, only after design review, with tests on synthetic fixtures (test execution requires explicit task scope).
4. Build PDF/OCR gold-page workflow and rights inventory using authorized source files; no OCR score until corrected transcript exists.

### Bị chặn bởi quyết định/duyệt người

1. Một người có chuyên môn đọc 40 câu draft với nguồn; sửa đáp án, answerability/evidence sets, status, tên/ngày review. Reviewer agent không được tự gán approved.
2. Xác định corpus domain/nguồn giấy phép/rights media; rà bản dịch AI/summary; loại hoặc giữ demo-only với giới hạn.
3. Tạo gold pages có transcript/layout/table/image annotations và chọn target generalization/split group.
4. Chốt hardware/cost and candidate models only after source/label gates.
5. Khóa test protocol/metrics, sau đó chạy local experiments theo phase và lưu run manifest.

Các việc sau không chạy tự động vì actor phải là người duyệt hoặc cần lựa chọn phạm vi/thời gian/budget thật; việc kỹ thuật độc lập khác vẫn có thể được tiếp tục trước gate.

## 5. Nguyên tắc báo cáo

- Code implemented: dẫn code path/version, không nói “RAG hoàn chỉnh”.
- Test passed: dẫn commit/run cụ thể, không đồng nhất với research validity.
- Dev preview: ghi draft, split, metric definition, run hash và không kết luận model.
- Research acceptance: chỉ ghi sau human-reviewed labels, frozen protocol, reproducible result, reviewer evidence và đúng AC scope.
- Unknown/not examined: ghi “chưa kiểm tra”; không suy từ file tồn tại thành chức năng hoạt động.

## Tự kiểm tra

1. Có CLI `evaluate-bm25` nghĩa là end-to-end RAG đã chạy chưa? Không, command không sinh answer.
2. 0.886 evidence recall của preview có thể báo như benchmark không? Không, run tự ghi review/protocol false và dùng draft dev.
3. M18 test pass chứng minh PDF OCR được không? Không; contract chỉ TXT/Markdown.
4. Có thể agent reviewer đổi câu draft thành approved không? Không; chỉ con người có thẩm quyền duyệt nhãn.
5. Cần làm gì để tăng 4.8%? Đóng từng AC bằng bằng chứng; không đổi checkbox vì có thêm tài liệu/review.

## Trạng thái mốc

Audit tĩnh hoàn tất; không chạy tests/benchmark. Các con số trên là đọc từ artifact đã lưu, không tạo kết quả mới. Acceptance vẫn 3/63 = 4.8%; RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 mở.