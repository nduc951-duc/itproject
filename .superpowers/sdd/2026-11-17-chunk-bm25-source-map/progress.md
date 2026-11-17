# SDD ledger — plan: docs/superpowers/plans/2026-11-17-chunk-bm25-source-map.md

BASE: `a1d6d8d` (`chore: ignore local worktrees`), branch `codex/chunk-source-map`.

## Setup
- Worktree: `.worktrees/chunk-bm25-source-map`; M17 schema/plan and status copied from original checkout before implementation.
- Python 3.14.5 and pytest 9.2.0 in ignored project `.venv`; no tracked dependency changed.
- Baseline: **83 passed, 9 subtests passed**.

## Task status
- [x] Task 1 map primitives: RED 5, GREEN 5; full 88 passed + 9 subtests.
- [x] Task 2 parser maps and separator rejection: RED 14 failures/1 passed subtest group; GREEN + BOM regression; full 100 passed + 18 subtests.
- [x] Task 3 chunk adapter: RED 5, GREEN 5; deterministic IDs, exact reconstructed text and disjoint ranges; full 100 passed + 18 subtests.
- [x] Task 4 metrics: RED 6, GREEN 6; v1 paragraph compatibility; full 106 passed + 18 subtests.
- [x] Task 5 runner/manifest/CLI: 5 runner + 4 CLI tests, including chunk-size change, immutable gold, test-split gate and deterministic replay.
- [x] Type contract: `TextPassage` annotation regression observed RED (`NameError`) then GREEN.
- [x] Reviewer round-1 fixes: tests observed RED for checksum mismatch, Document ID relabel and malformed map sort; metric empty-range case also RED. Focused GREEN **18 passed**.
- [x] Full suite after review fixes: **118 passed, 18 subtests passed**; `git diff --check` clean apart from CRLF→LF warnings.
- [x] Reviewer confirmation PASS WITH OPEN ITEMS; 29/29 hashes matched, zero new findings. Integrated commit `6fda7a0`; integrated full suite 118 passed + 18 subtests.

## Reviewer round 1
- Verdict REQUEST CHANGES, no Critical; 2 Important + 2 Minor. Reviewer verified 26/26 SHA-256 before/after and made no edits/tests.
- Fixed both provenance bindings, validate-before-sort, and report separator literal. Findings/log: `docs/reviews/moc-18-review-round-1.md`.
- Confirmation scope `docs/reviews/moc-18-confirmation-scope.json`: reviewer PASS WITH OPEN ITEMS, 29/29 hashes matched. Record: `docs/reviews/moc-18-confirmation-review.md`.

## Decisions and limits
- Pytest installed only to ignored `.venv`; `.worktrees/` ignore rule is isolated setup commit `a1d6d8d`.
- Only synthetic temporary data used. No project corpus preview, draft-label evaluation, test split or benchmark.
- AC-C01, AC-M03, and scoped TXT/Markdown AC-P02 are checked after integrated checkpoint; PDF/OCR mapping remains unsupported; broader research/data gates remain open.
