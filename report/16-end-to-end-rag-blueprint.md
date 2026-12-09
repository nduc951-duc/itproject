# Báo cáo 16 — Blueprint end-to-end và cổng nghiệm thu RAG

**Ngày:** 17/11/2026  
**Mốc:** M24  
**Trạng thái:** tổng hợp design và gate map; chưa triển khai/run benchmark

## Mục tiêu

Tạo research harness chạy ở console để kiểm soát và so từng stage của RAG tiếng Việt, không làm UI sản phẩm và không hard-code một model/backend. Luồng tham chiếu:

`source/rights → revision → conversion/layout → blocks/assets → chunk/source refs → BM25 + embedding/exact → optional ANN → fusion/rerank/context → generation/citations/abstention → human/judge evaluation → immutable run/replay`.

Mỗi stage nhận input versioned, xuất artifact/hash, log config/timing/error, bảo toàn provenance. Khi có lỗi phải truy ngược được stage; partial run không được coi là completed.

## Thứ tự nghiên cứu/triển khai

1. Source rights, Vietnamese gold questions/evidence, answerability, group split.
2. PDF/text conversion và source map; so parser/OCR trên human-reviewed pages.
3. Structure-aware chunk strategies với cùng corpus/query/qrels.
4. BM25 vs dense exact; sau đó RRF/score fusion.
5. Vector store/ANN so exact reference với filter-aware ANN recall + relevance.
6. Fixed candidate reranker/context pool; đo ranking và source evidence completeness.
7. No-context/retrieved/oracle generation controls; answer correctness, completeness, faithfulness, citation and refusal metrics.
8. Robustness/cost ablations sau baseline.

Chỉ đổi một biến trong comparison; các thay đổi tương tác cần design riêng trước khi xem test. Đừng chạy OCR, chunking, encoder và generator cùng lúc rồi không thể biết gain/loss từ đâu.

## Manifest/artifact tối thiểu

Khóa code/worktree, source and corpus hashes, query/qrel version/split group, parser/chunker/model/tokenizer/store/retriever/fusion/reranker/generator/judge configs, dependency/environment, hardware, context budget/order, seeds, timestamps, artifact hashes, warnings/errors, eligible/excluded counts và completion marker. Lưu candidate/context/answer row logs để tái sinh report không gọi model lần hai. Secret không ghi vào artifact.

## Cổng hiện tại

| Cổng | Tình trạng |
|---|---|
| Source/license/media audit | chưa hoàn tất: RV-08/09/10 |
| Human-approved Vietnamese questions/qrels | 0/40, RV-01/09 |
| Gold PDF/scan/table/figure pages | mới audit 2 trang; chưa gold set, RV-08 |
| Group split | method đã định nghĩa M23; chưa áp dụng/duyệt data split |
| Metrics | M19–M22 contracts đã viết; chưa nghiệm thu với human labels |
| Model/backend/env/cost | chưa chọn bằng local eval, chưa cài vector store, RV-02 |
| Run completion/replay | còn open operational risk RV-02 |
| Official quality benchmark | gated; chưa chạy |

3/63 criteria pass (4.8%) theo explicit acceptance checklist; AC-P02 chỉ cho TXT/Markdown, AC-C01 và AC-M03. Reviewers xác nhận tài liệu/protocol trong các scope, không đóng empirical/data criteria. Không có local model score hoặc RAG accuracy report.

## Decision list cho bước kế tiếp

1. Chốt nguồn/corpus and rights; human reviewer rà 40 questions/gold evidence, split groups và translations/summaries.
2. Xác định loại PDF tiếng Việt và trang gold để audit (native, scan tự nhiên, mixed, table, figure).
3. Chọn hardware/cost budget trước model inference/large OCR.
4. Chốt metric rubric và minimum sample/uncertainty design trước dev/test run.
5. Sau gates, chạy phase baseline theo thứ tự và lưu runs bất biến.

UI không được sửa. Đây là thiết kế học tập/thực nghiệm; chưa phải implementation/benchmark.

## Tham chiếu

Xem [Bài 17 — end-to-end blueprint](../docs/hoc-cung-du-an/17-end-to-end-rag-blueprint.md), [TIEN_DO](../TIEN_DO.md), [risk ledger](../docs/RUI_RO.md), [acceptance checklist](../docs/TIEU_CHI_NGHIEM_THU.md).