# M18 read-only review handoff

## Scope
Review the M18 implementation of parser-created source maps, chunk-to-BM25 passage adaptation, multi-range retrieval metrics, and opt-in CLI/runner mode against `docs/superpowers/plans/2026-11-17-chunk-bm25-source-map.md`, `docs/hoc-cung-du-an/11-source-map-schema.md`, and AC-C01/AC-P02/AC-M03.

## Snapshot
- Worktree/branch: `.worktrees/chunk-bm25-source-map` / `codex/chunk-source-map`
- Base and current HEAD: `a1d6d8dd77b7d76b4d55bb41bae1c12ea024b444` (implementation remains uncommitted; inspect working-tree diff and listed untracked files)
- Full suite immediately before freeze: `116 passed, 18 subtests passed` (`.venv` Python 3.14.5, pytest 9.2.0)
- `git diff --check`: no whitespace errors; Git reports expected CRLF-to-LF working-copy warnings.
- No project corpus preview, draft-label evaluation, test split, or benchmark was run.

## Review tasks
1. Verify source ranges precisely map decoded source for LF/CRLF, BOM, syntax/trim drops, multi-Block chunk joins, overlaps and malformed maps.
2. Verify metrics v1/v2 compatibility, strict gap behavior, deduplication, checksum/scheme validation, and AND/OR semantics.
3. Verify chunk CLI/runner integration, default paragraph contract, review/test gates, output non-overwrite, manifests and deterministic replay claims.
4. Inspect missing edge cases, inaccurate documentation, AC claims, and risk status. Do not mark research acceptance from software tests.
5. Report findings by severity with file/line, evidence, and linked AC/RV; include declined-to-judge behaviors and a clear verdict.

Read-only: do not edit files, index, HEAD, or branch. Do not run tests, label data, or create retrieval artifacts. Scope SHA-256 values are in `moc-18-review-scope.json`; verify before and after review.
