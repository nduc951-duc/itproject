# Bài 17 — Blueprint end-to-end cho một nghiên cứu RAG có thể tái lập

**Cập nhật:** 17/11/2026 — tổng hợp các bài M01–M23; đây là thiết kế workflow console, chưa triển khai module mới hay chạy benchmark.

## 1. Câu hỏi nghiên cứu

Mục tiêu không phải “xây một chatbot cụ thể” mà xây một console research harness để hiểu và so sánh từng quyết định của RAG trên corpus tiếng Việt đã kiểm duyệt. Mỗi stage phải có input/output contract và artifact để trả lời: lỗi do conversion, chunk boundary, embedding/index, retriever, reranker/context selector, generator, citation hay evaluator?

**Nguyên tắc thực nghiệm:** một lần chỉ đổi biến đã nêu; exact/reference baseline trước approximate; dev chọn, test khóa; không coi kết quả paper/model card là kết quả của repo.

## 2. Luồng hệ thống và contract

```text
Raw source + rights
    ↓ snapshot/hash
DocumentRevision
    ↓ parser/converter + page/block/source map
Structured Blocks + Assets
    ↓ chunk strategy + source ranges
Chunks/Passages
    ├── lexical index (BM25)
    └── embedding model → exact vector baseline → optional ANN store
             ↓ query rewrite/filter/search
       candidate lists → fusion (RRF/score) → reranker → context selector
             ↓ frozen context package
       generator → answer claims + citations/abstention
             ↓ human rubric + validated judge metrics
       evaluation report + immutable run manifest
```

| Stage | Contract phải giữ | Output/artifact tối thiểu | Lỗi được chẩn đoán |
|---|---|---|---|
| Source/legal | nguồn và media có provenance/right status | raw snapshot/hash, URI, license/attribution, retrieved time | nguồn sai, reuse không hợp lệ, revision drift |
| Conversion | text/blocks/assets map về source version/page/range/bbox | parser/config/version, raw+normalized, page result, confidence/warnings | extraction/order/table/OCR loss |
| Chunk | exact source references, overlap/structure, version | chunk IDs/text/hash/source ranges/block refs, unit/token counts | boundary/split/truncation/context loss |
| Embedding/index | common content slice, model/tokenizer/revision/instruction/metric | vector dimensions/hash/normalization, index config and build state | input mismatch, semantic miss, ANN miss |
| Retrieval | fixed query/filter/qrels/relevance unit | candidates, scores/ranks, filter, latency per query | candidate miss/ranking miss |
| Fusion/rerank/context | frozen candidate pool, formula/weights, dedupe, context budget/order | before/after lists, missing policy, pair count, exact context IDs/order/tokens | fusion/rerank miss, duplicate or noisy context |
| Generation | context exactly logged, fixed prompt/model/decode | raw answer/citations/refusal, prompt/config/version, token and latency | unsupported, incomplete, irrelevant, bad citation |
| Evaluation | frozen approved labels, rubric/denominator, validated judge | row-level metrics, eligible N/exclusions, annotator/judge audit | metric/label error vs system quality |
| Run/replay | code/data/config/model/environment frozen, atomic completion | run manifest, checksums, logs, error/partial status, archive/replay | non-reproducible or partial run |

Bất kỳ stage nào đổi output schema phải version contract. Không để generated summary/OCR caption bị nhầm với nguyên văn source. PDF bbox evidence chỉ dùng khi tọa độ và transforms được map về page gốc; TXT/Markdown source maps hiện có không tự mở rộng sang PDF.

## 3. Kiến trúc console, không phải UI product

CLI nên có subcommands độc lập để người học quan sát từng tầng: `inspect-source`, `convert`, `validate-document`, `chunk`, `validate-corpus`, `build-index`, `retrieve`, `rerank`, `answer`, `evaluate`, `replay-run`. Mỗi command đọc config có version, xuất JSONL/JSON artifacts và status; `run` chỉ orchestrate các command đã chạy độc lập.

Không hard-code một vendor/model vào core. Interface đủ nhỏ để cắm parser/chunker/embedder/vector store/retriever/reranker/generator/judge khác nhau, nhưng không thêm abstraction nếu chưa có hai implementation cần so. Output nên có `source_refs`, `model/config version`, timestamps và determinism limits; secret/API key chỉ qua environment, không vào artifact.

Run states: `planned → running → completed` hoặc `failed/partial`; chỉ `completed` đủ checksum/artifacts mới được report evaluator đọc. Retry phải idempotent theo `run_id + stage + input_hash`. Sau crash, partial không tự đổi thành completed. Điều này nối với risk RV-02.

## 4. Thứ tự phát triển và so sánh để không lẫn nguyên nhân

### Phase 0 — corpus/evaluation gate

Đóng rights/source audit; document groups; human-review câu hỏi, answerability, facts/evidence; split dev/test theo group; quy định policy synthetic/translated summaries. Nếu chưa đạt, chỉ phát triển converter/CLI và chạy fixture synthetic, không chấm quality.

### Phase 1 — parsing/chunking

Gold pages/text; compare native extraction/OCR/layout parser; sau khi block/source map pass, so paragraph, sentence, structure-aware chunk. Cùng source revision/query/qrels. Báo chunk count, token distribution, source-range precision/coverage, table/caption integrity và downstream retrieval. Không đổi parser và chunker đồng thời ở cùng comparison.

### Phase 2 — lexical vs dense retrieval

Dùng one fixed chunk corpus. BM25 baseline với analyzer/parameters log; exact dense với model common-input protocol M19. So exact top-k trên cùng approved qrels. Thêm sparse+dense fusion RRF; sau đó normalized/identity score fusion như dev-tuned ablation. Chưa bật ANN cho tới khi relevance baseline có ổn định.

### Phase 3 — store/ANN

Exact retrieval làm reference. So FAISS+sidecar với Postgres/pgvector hoặc backend khác trên cùng vectors, filters và workload; ANN Recall@k (unit/filter/tie/empty rules M20), retrieval relevance, latency/memory/build/update/filter. Không đổi embedding cùng lúc.

### Phase 4 — reranker/context selection

Giữ first-stage candidate union/pool cố định; compare no rerank vs cross-encoder (và late interaction nếu tài nguyên) trên cùng top-R. Report Recall ceiling theo relevance unit, MRR/nDCG, evidence completeness riêng, context IDs/order/tokens, per-stage latency. Candidate Recall không suy ra nDCG/evidence coverage ceiling nếu khác đơn vị.

### Phase 5 — generation/evaluation

Chỉ sau approved qrels/answerability; fixed query groups; compare no-context, retrieved-context, oracle-context paired. Human rubric correctness/completeness/faithfulness/citation/abstention; judge calibrated. Dùng dev tune prompts/thresholds; test một lần khi protocol khóa. Output refusal rỗng không được xem là “điểm hoàn hảo” vì denominators null; report answer/refusal coverage.

### Phase 6 — ablation/robustness/cost

Sau baseline mới thử OCR noise, missing diacritics, table/image, context order/size, unanswerable, long/multi-evidence và filter selectivity. Ablation set phải tách khỏi natural test. Báo p50/p95, throughput, memory, token/API cost, failure rate và paired uncertainty; không tự đặt quality threshold sau khi nhìn test.

## 5. Run manifest và artifact layout

Gợi ý một `run.json` tối thiểu:

```text
run_id, status, created_utc, code_commit, working_tree_hash,
corpus_manifest_hash, source_revision_hashes, query/qrel manifest + version,
split/group IDs, parser/model/tokenizer revision, chunker/config,
embedding/index/retrieval/fusion/reranker/context config,
generator/prompt/decode, judge/rubric, environment/dependency lock,
random seeds/determinism notes, hardware, stage timestamps, artifact hashes,
eligible/excluded counts, warnings/errors, completion marker
```

Layout dạng `runs/<run_id>/{manifest.json,source-audit.jsonl,blocks.jsonl,chunks.jsonl,candidates.jsonl,contexts.jsonl,answers.jsonl,metrics.json,logs/}`. Store raw artifacts immutable theo hash; report có thể tái sinh từ artifacts mà không gọi lại model. Secrets không lưu. Đây là đề xuất; chưa được xem như file layout đã implement.

## 6. Gate trước khi được phép báo một benchmark

| Gate | Bằng chứng bắt buộc | Trạng thái hiện tại |
|---|---|---|
| Rights/source | license/attribution từng source và media; revision/hash | chưa hoàn tất (RV-08/RV-09/RV-10) |
| Gold corpus | Vietnamese native/scan/mixed/table/figure pages; page/bbox/cell evidence đã human review | chỉ audit 2 trang, chưa có gold pages (RV-08) |
| Evaluation labels | 40 questions, answerability, facts/evidence ranges, disagreement/adjudication | 0 câu human-approved (RV-01/RV-09) |
| Group splits | no source/document/template/revision/synthetic leakage | protocol M23 có; cần áp dụng/duyệt cho dataset thực |
| Metric contracts | qrels/evidence AND-OR; empty/tie/denominator; claim/citation/refusal semantics | design M19/M20/M22; chưa nghiệm thu nghiên cứu |
| Model/store/runtime | license/revision, hardware/env clean setup, cost budget | chưa chốt/đo đủ (RV-02) |
| Reproducibility | full run manifest, atomic complete/recovery, replay on clean setup | partial; RV-02 còn mở |
| Reviewer/analyst | independent review scope + human label approval; test protocol locked | chưa có human approval/benchmark permission |

Cổng không được bỏ qua vì “chỉ là local”. Nếu thiếu gold labels, có thể trình bày software unit/integration results hoặc parser audit preview nhưng phải ghi rõ loại bằng chứng.

## 7. Hiện trạng và việc còn thiếu

- M19/M20/M21/M22/M23 lesson/report đã qua review/fix confirmation (M21/M22/M23 có wording findings đã đóng; M19/M20 fixes confirmation PASS). Đây là review về thiết kế/tài liệu, không phải empirical acceptance.
- Acceptance checklist vẫn **3/63 = 4.8%** (software AC-P02 cho TXT/Markdown, AC-C01, AC-M03; xem checklist hiện hành để xác nhận code mapping). Chưa tick benchmark/research criteria.
- Chưa có human-approved questions/qrels; chưa có model chosen via local evaluation; chưa có parser/OCR comparison; chưa cài vector store; chưa chạy generation.
- Tiếp theo về kỹ thuật là review M24 design, rồi audit/reconcile checklist ↔ code ↔ artifacts; danh sách các decision mà người nghiên cứu cần tự duyệt gồm license/source scope, gold page/task scope, label rubric, compute/model budget, group split, metrics/thresholds.
- Sau khi human data gate qua mới chạy benchmark theo phase; không tự sửa checklist hay chuyển draft labels thành approved.

## Tự kiểm tra

1. Có thể so OCR engine và embedding cùng một run rồi quy kết parser tốt hơn không? Không; phải giữ tầng khác cố định hoặc factorial design đã định.
2. Recall của ANN có phải relevance Recall không? Không; một cái đo giữ exact neighbors, một cái đo evidence relevance.
3. Oracle-context score cao có chứng minh pipeline RAG tốt không? Không; chỉ chẩn đoán generator khi có evidence.
4. Review agent PASS có duyệt dataset/quality không? Không; reviewer không thay human label review.
5. Có report metric khi 0 labels approved không? Không; chỉ protocol/software/audit preview và trạng thái chưa đủ gate.

## Nguồn tham chiếu nội bộ

- [Bài 07 — PDF/OCR và bảng/hình](07-chuyen-doi-pdf-ocr-bang-hinh.md), [Bài 11 — source map schema](11-source-map-schema.md), [Bài 16 — PDF conversion cho RAG](16-pdf-ocr-bang-hinh-conversion.md).
- [Bài 08/09/10/15 — chunking, evidence ranges, evaluation](08-chunking.md), [Bài 15 — generation/faithfulness](15-danh-gia-generation-va-faithfulness.md).
- [Bài 12 — Vietnamese embedding](12-embedding-tieng-viet.md), [Bài 13 — vector store](13-vector-index-store.md), [Bài 14 — retrieval/fusion/reranker](14-bm25-hybrid-reranker.md).
- [Acceptance criteria](../TIEU_CHI_NGHIEM_THU.md), [risk ledger](../RUI_RO.md), [progress](../../TIEN_DO.md).

## Trạng thái mốc

Blueprint và gate map đã viết; chưa triển khai commands/modules, không sửa UI, không chạy tests/benchmark. AC remains 3/63. RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 remain open as documented.