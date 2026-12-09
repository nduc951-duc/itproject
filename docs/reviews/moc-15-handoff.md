# Handoff review — M15: walkthrough chunking trên văn bản tiếng Việt tổng hợp

- Review `docs/hoc-cung-du-an/09-walkthrough-chunking.md` and `report/07-walkthrough-chunking-vi.md`.
- Verify synthetic text block whitespace counts (2,19,11,17,8), character lengths (8,88,42,76,35), source ranges A/B/C and paragraph-aware window outputs using current `rag_study/chunking.py` semantics (`max_units=25`, overlap=5).
- Check sentence-packed and structure-first output counts; total indexed units 72, 15 repeated units, +26.3%; distinguish illustrative arithmetic from retrieval metrics/benchmark and tokenizer tokens.
- Verify consistency with M14, progress/risk ledger, AC-C01..C06/AC-L01..L03. No code change; UI/corpus/manifest unchanged; no test suite/retrieval/benchmark run.
- Read-only review. Check HEAD and all input hashes before/after; no edits or test execution.