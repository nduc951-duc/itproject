# M23 — reviewer findings và xử lý

## Vòng 1
Verdict: PASS WITH OPEN ITEMS; 5/5 hashes khớp, HEAD `b2dfde7405add01fdf92478facd2522a72bed6f0`. Không sửa/test/OCR/benchmark/model/label inspection.

| Severity | Finding | AC/RV | Xử lý |
|---|---|---|---|
| Minor | TATR Scientific recall >.9 thiếu IoU threshold; Jaccard threshold .75 thuộc rule-based, TATR đo bằng bbox IoU. | AC-L01/L03, AC-P04; RV-07 | Bài/report nêu recall .9038 ở IoU .60, .8850 ở .70; ghi rõ metric/threshold khác nhau. |
| Minor | Page-level dev/test split có leakage giữa cùng document/revisions/templates/synthetic variants. | AC-P04/P05, AC-D05, AC-E05; RV-07/RV-08/RV-09 | Protocol group-level theo document/family/template theo target unseen-document; giữ revisions/variants cùng group, test đóng; within-document diagnostic tách riêng. |

No local parser/OCR benchmark or quality claim. Acceptance remains 3/63; RV-08/RV-09/RV-10 remain open.

## Dev fixes
Hai clarification đã cập nhật lesson/report; chờ confirmation độc lập.
## Confirmation follow-up
TATR numbers/thresholds confirmed. Reviewer found document-family grouping only in report, not lesson; progress initially overclaimed. Dev added target-generalization, document/family/template grouping, revision/variant co-grouping, test freeze and separate within-document diagnostic to lesson §7. Status corrected; awaiting final confirmation.
## Final confirmation
PASS: lesson/report agree on group-level split/generalization policy and TATR IoU thresholds. 5/5 hashes match; HEAD unchanged. Findings closed for documentation; no local OCR result or acceptance criteria closed.