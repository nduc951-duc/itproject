# Báo cáo 17 — Audit checklist, code và artifacts

**Ngày:** 17/11/2026  
**Mốc:** M25  
**Phương pháp:** đọc tĩnh code, acceptance checklist, manifests, preview artifact, data review queue và risk ledger; không chạy tests/benchmark/model/API.

## Kết quả audit

| Lớp | Có bằng chứng | Kết luận |
|---|---|---|
| Console/software | inspect/convert/chunk/validate-eval/search-bm25/evaluate-bm25; Document/Block/Chunk; TXT/Markdown source maps; BM25 paragraph/chunk adapter; source range metrics | console foundation + BM25 retrieval software; không có dense/vector store/OCR/reranker/generator |
| Run evidence | preview-02 archive/manifest ghi config/hash/code archive/commit | run reproducible snapshot ở commit `e4bb513…`, trước M18 integrated tree; not current-code score |
| Preview quality numbers | 24 dev draft questions (22 answerable/2 no answer), k=5, evidence recall .8864, all-evidence success .8636, source-document recall .9318, source-document RR .875 | technical dev preview; `summary.json` ghi `benchmark_ready=false`, review/protocol gate false; `source_document_rr` không phải answer-bearing passage MRR |
| Data | 10 short Wikipedia extracts; 40 draft, 24 dev/16 test, 43 source ranges; review guide says 0 human-approved | không có gold benchmark, corpus nhỏ/introductory/nonrepresentative |
| PDF sample | 2 pages rasterized clean from PDF, audit subset and rights note | không phải natural scan/OCR result; page/media rights/gold not complete |
| Theory/reviews M19–M24 | lessons/reports and independent review/fix confirmations | validates scoped document quality; no empirical model/parser/retrieval/generation acceptance |
| Acceptance | 3/63 checked (4.8%) | checked software scope AC-P02 TXT/Markdown, AC-C01 and AC-M03; G2/research benchmark still unaccepted |

## Scope and risks

No UI changes. No fresh tests or runtime claims. Corpus rights/translation summaries, 40 qrels, PDF image/media scope, clean setup/recovery, dense/store/reranker/generator comparison and official benchmark remain open. Full mapping, source paths and reviewer caveats are in [Bài 18](../docs/hoc-cung-du-an/18-audit-code-artifact-va-tieu-chi.md).

## Next dependency order

1. Human reviews draft questions/evidence and rights/media audit.
2. Resolve corpus split/generalization and gold PDF page sets.
3. Establish clean supported Python setup and run-manifest/recovery acceptance separately.
4. Implement approved pipeline stages with code-level verification, then exact baselines.
5. Run retrieval/component comparisons; add generator only after qrels, model/license/budget and rubric are locked.

If human approvals are not available yet, continue implementation/theory with draft-only status; do not claim quality evaluation.