# M25 — reviewer findings and fix

## Review round 1
Verdict PASS WITH OPEN ITEMS. 15/15 scoped hashes matched, HEAD `b2dfde7405add01fdf92478facd2522a72bed6f0`. Static-only review; no runtime/tests/benchmark/model/API/labels.

| Severity | Finding | AC/RV | Fix |
|---|---|---|---|
| Minor | Report 17 attributes `benchmark_ready=false` and review/protocol gate fields to the preview manifest, but these fields are in `summary.json`; manifest holds run config/provenance. Lesson attribution was already correct. | AC-G02, AC-R02/R05; RV-02/RV-07 | Changed report to attribute these gates to `summary.json`. |

Confirmed: CLI scope, 24/22/2 dev counts, k=5 and four scores; preview commit e4bb513, metric v1 and one-shot timing; no human-approved labels, synthetic 2-page PDF, acceptance 3/63. This review does not revalidate replay/archive/approval/media contents. Fix awaits final confirmation.
Final confirmation PASS: gate attribution corrected; no benchmark/acceptance status changed. 5/5 hashes matched; HEAD unchanged.