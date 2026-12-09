# Mốc 17 — Reviewer vòng 1

**Verdict: NEEDS CHANGES before implementation.** Snapshot reviewed: HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`; 15/15 SHA-256 matched before/after. No code was changed, tests run, labels approved, or benchmark executed.

1. **MEDIUM — Newline forms beyond LF/CRLF undefined.** Parser uses `splitlines(keepends=True)` while stripping only CR/LF; lone CR and Unicode separators can create unmappable/extra Block characters. AC-P02/AC-C06; RV-03/RV-05. Fix schema and Task 2 with explicit reject-or-map policy.
2. **MEDIUM — Source bounds not enforceable by projection contract.** Projection lacked source/block extents, so a structurally valid mapping could point past decoded source. AC-P02/AC-P01; RV-03. Add extents to Document and validation/projection APIs plus an out-of-source test.

Reviewer also requested explicitly binding existing schema-v2 anchors to the implicit decoded-text coordinate scheme only after exact source/checksum validation.

Source: [handoff](moc-17-handoff.md), [frozen scope](moc-17-review-scope.json). Awaiting Dev corrections and confirmation review.
