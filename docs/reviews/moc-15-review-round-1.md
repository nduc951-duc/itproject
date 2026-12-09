# M15 Reviewer — round 1

**Verdict: PASS WITH OPEN ITEMS; one LOW finding.**

- Counts, offsets, chunker windows and overlap arithmetic were independently verified: block units 2/19/11/17/8; character lengths 8/88/42/76/35; current algorithm outputs `[0,21)`, `[16,32)`, `[27,49)`, `[44,57)`; sentence-packed 19/11/25; structure children 19/11/17/8; 72 payload, 15 repeated, +26.3158%.
- **LOW — illustrative evidence must include all answer conditions.** Original question asked general eligibility and deadline but A only included the score threshold, omitting “Sinh viên năm nhất”; C began at “ngày”, omitting the “trước” deadline relation. Expand A to the full B02 sentence and C to include “trước”, or narrow the question. Related AC-D04/AC-L02, RV-01/RV-05. This is a draft teaching example, not an approved benchmark label.
- No code changes or test execution; M15 was clearly labeled synthetic/not benchmark. 10/10 input hashes, handoff, HEAD and scope digest matched; 15/15 corpus/manifest artifacts unchanged.