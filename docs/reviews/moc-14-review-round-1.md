# M14 Reviewer — round 1

**Verdict: PASS WITH OPEN ITEMS; 2 finding LOW, no BLOCKER/HIGH/MEDIUM.**

1. **LOW — DLR IoU values need the corresponding embedding models.** The 0.099/0.093/0.092 values are three chunker–embedder combinations, not an isolated splitter comparison: text-embedding-3-small + SentenceSplitter 512/200 → 0.099; mxbai-embed-large + TokenTextSplitter 1024/0 → 0.093; all-minilm + SentenceSplitter 512/200 → 0.092. Do not attribute the 0.006 difference solely to chunker. Related: AC-L01/L03, AC-C05, RV-07.
2. **LOW — Markdown separator joined to M13 heading.** `TIEN_DO.md` had `---## Mốc 13`; separate the separator, blank line, and heading. Related: AGENTS progress-update rule/readability.

Other checks: NAACL evidence F1@5 Table 2 values and Bhat Stella Recall@1 Table 2 values verified. Overlap arithmetic and late-chunking example match sources. Protocol gates remain open. HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`, 9/9 input hashes and canonical digest `9098b8a09aca862939c3c9c18fd14d521496769b95c63b343b91c51a9448d591` matched. 15/15 corpus v2/manifest artifacts unchanged; CSV 28 data rows / 6 columns. Reviewer made no edits and ran no tests, benchmark, OCR, ingestion, or retrieval.

Open: AC-C01/C02/C04/C05/C06 and AC-L01/L02/L03 unchecked; AC-C03 literature-only; RV-01/RV-03/RV-05/RV-07 and human gold review remain open. RV-08/RV-09/RV-10 not closed by M14.