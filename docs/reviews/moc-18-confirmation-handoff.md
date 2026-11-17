# M18 confirmation review handoff

## Scope
Confirm the four round-1 findings and fixes. Review the final implementation against the M18 plan/schema, especially provenance binding at both adapter and metric boundaries, validation-before-sort behavior, and report accuracy. Preserve read-only constraints.

## Round-1 findings
See `moc-18-review-round-1.md`: 2 Important (passage/range checksum identity; Document ID/checksum identity) and 2 Minor (pre-sort malformed range validation; literal separator rendering). Dev added RED/GREEN regression coverage, fixed all four, and reran the full suite.

## Snapshot
- Worktree/branch: `.worktrees/chunk-bm25-source-map` / `codex/chunk-source-map`
- HEAD: `a1d6d8dd77b7d76b4d55bb41bae1c12ea024b444`; implementation remains uncommitted.
- Full suite after fixes: `118 passed, 18 subtests passed` (Python 3.14.5, pytest 9.2.0).
- Focused source-map/adapter/metrics tests: `18 passed`.
- `git diff --check`: no whitespace errors (Git emits CRLF→LF working-copy warnings).
- No project corpus preview, draft-label evaluation, test split, or benchmark.

## Review tasks
1. Verify each round-1 fix directly in implementation and regression tests; ensure legitimate foreign-source irrelevant hits remain supported only when passage/range identity agrees.
2. Check no newly introduced defect or overclaim in metric/adapter/docs/risk status.
3. Recompute all SHA-256 values before and after review and report exact count/mismatches.
4. Return confirmation verdict, any new findings by severity/file:line, declined-to-judge list, and whether the snapshot is ready for integration. Do not run tests or edit files.
