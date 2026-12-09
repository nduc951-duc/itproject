# M13 Reviewer — round 1

**Verdict:** PASS WITH OPEN ITEMS; one LOW finding, no BLOCKER/HIGH/MEDIUM.

## Finding LOW — gold Recall@5 may be retriever-dependent; metric wording differs

- `report/05-doi-chieu-phuong-phap-bai-rag.md` originally summarized manual relevance annotation but omitted the detail in JORIT §3.3.5 that annotators read the full text of the **retrieved legal document** to identify relevant clauses.
- The paper does not clarify whether annotators also searched the entire corpus independently of the evaluated retriever. This creates a risk that the gold set is limited to retrieved documents; it is not enough to conclude definite leakage or that Recall@5 = 0.88 is wrong.
- Table 4 defines retrieval recall as the fraction of ground-truth chunks retrieved in top-5; §3.3.5 describes the number of relevant chunks in top-5 averaged over queries. The report should state that the relationship between the definitions is unclear.
- Related: AC-L01, RV-07, RV-09.

## Other checks

The remaining pipeline details and author-reported metrics are within the sources reviewed. CTU full text remains unavailable in the audit/reviewer tools; abstract-level claims are correctly bounded. Corpus v2 and manifest were unchanged.

**Scope verification:** HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`; 6/6 inputs and handoff hash matched; canonical digest `a005fbfce8b07bdeb05445255ee0b1ddd347a9c58a7e6e1e0c4067823be8526f`; 9/9 corpus v2 and manifest artifacts unchanged from M12 scope. CSV has 24 data rows and 6 columns. Reviewer made no edits and ran no tests, benchmark, OCR, ingestion, or retrieval.

**Open items:** AC-L01 partial; AC-D10/D11 unchecked. RV-07/RV-08/RV-09/RV-10 and human review remain open.