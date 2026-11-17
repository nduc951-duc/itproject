# Chunk BM25 Source Map Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement task by task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Index chunk text with BM25 and evaluate its ranked results against immutable source-coordinate gold anchors, preserving the paragraph baseline.

**Architecture:** The parser records a piecewise map from normalized Block character spans to decoded source character spans. A chunk adapter projects each Block span into zero or more typed source ranges; chunk passages retain those ranges, BM25 ranks their text, and a versioned metric unions ranges from top-k hits. The existing paragraph runner remains the default and historical runs remain readable.

**Tech Stack:** Python standard library and current `rag_study` dataclasses/CLI; no new retrieval library is required for this adapter.

**Spec:** `docs/hoc-cung-du-an/11-source-map-schema.md`; acceptance criteria AC-C01, AC-P02, AC-M03; current data contract `docs/data-contract.md`.

## Global Constraints

- Source checksum is SHA-256 over original bytes; `decoded_text_codepoint_v1` offsets are Python code-point offsets after UTF-8-SIG decode, preserving source newline characters.
- Every range is half-open; no offset inferred from line numbers. `Document.source_char_length` and `len(block.text)` bound every map and projection.
- Source-map v1 accepts only LF/CRLF; reject lone CR, VT, FF, U+001C–U+001E, NEL, U+2028, and U+2029 before parsing.
- Synthetic Chunk join `\n\n` has no source range; parser-dropped syntax has no map.
- Metric unions ranges idempotently and never fills source gaps.
- Paragraph BM25 remains the default baseline; old runs and gold source anchors are not rewritten.
- Initial chunk evaluation accepts TXT corpus only; Markdown conversion is covered by parser mapping tests, but Markdown evaluation needs a later reviewed label path.
- Do not open test split, run paid APIs, claim benchmark readiness, or mark AC achieved without independent acceptance gates.
- UI is out of scope. This plan changes console/RAG internals only.

## Review Focus

1. CRLF normalized to LF must map one Block character to the two source code points; test the exact projected range.
2. Heading markers, code fences, trim and table/list content must map only retained text; tests assert exact source slices and omissions.
3. Multi-Block chunks must keep disjoint ranges and must not cover the generated `\n\n`; test a source gap between Blocks.
4. Overlapping/duplicate hit ranges must not inflate evidence coverage; test idempotent range union and strict gap failure.
5. Checksum/scheme mismatch and incomplete maps must fail closed; test explicit errors, not silent fallback.

---

### Task 1: Source coordinate and map primitives

**Files:**
- Modify: `rag_study/models.py`
- Create: `rag_study/source_mapping.py`
- Test: `tests/test_source_mapping.py`

**Interfaces:**
- `SourceRange(source_sha256: str, coordinate_scheme: str, char_start: int, char_end: int)`.
- `SourceMapSegment(block_char_start: int, block_char_end: int, source_char_start: int, source_char_end: int, kind: str)` where `kind` is `text` or `line_break`.
- `validate_source_map(segments, *, block_char_length, source_char_length, coordinate_scheme) -> None` validates every segment endpoint, ordering, coverage and kind lengths against both extents.
- `project_block_span(segments, start, end, *, block_char_length, source_char_length, source_sha256, coordinate_scheme) -> tuple[SourceRange, ...]` validates the map/extents and span before returning sorted/coalesced ranges.
- `coalesce_source_ranges(ranges) -> tuple[SourceRange, ...]` merges only same-source/same-scheme ranges that overlap or touch.

- [x] **Step 1: Write failing tests**
  - `test_projects_identity_text_as_same_half_open_range`: `[1,4)` maps `[11,14)`.
  - `test_projects_normalized_lf_to_source_crlf`: Block `[3,4)` maps source `[3,5)`.
  - `test_rejects_unmapped_block_gap_and_invalid_bounds`: projection fails when any requested Block character has no segment or bounds are invalid.
  - `test_rejects_source_segment_endpoint_beyond_decoded_extent`: a segment with `source_char_end > source_char_length` fails validation.
  - `test_coalesces_overlap_and_adjacency_without_crossing_source_gaps`: overlapping/adjacent ranges merge; a one-character gap remains.
- [x] **Step 2: Run only these tests and confirm the expected missing-contract failures.**
- [x] **Step 3: Implement the immutable range/segment models and projection/validation helpers.**
- [x] **Step 4: Re-run the focused tests and relevant existing model tests.**

### Task 2: Parser emits source maps

**Files:**
- Modify: `rag_study/models.py`, `rag_study/ingest.py`
- Test: `tests/test_ingest.py`

**Interfaces:**
- `DocumentBlock.source_map: tuple[SourceMapSegment, ...]` defaults empty only for legacy/manual objects; chunk adapter must reject empty maps.
- `Document.coordinate_scheme: str = "decoded_text_codepoint_v1"` and `Document.source_char_length: int | None = None` are serialized in `to_dict`; append after required dataclass fields. Loaded documents set the exact decoded length; adapter rejects `None`.
- Internal parser helper accepts decoded source plus source line offsets and returns blocks whose map points into that exact decoded source.

- [x] **Step 1: Write failing tests**
  - `test_plain_text_multiline_maps_lf_and_crlf_exactly`: map `one\r\ntwo` normalized to `one\ntwo`, including the two-code-point CRLF source segment.
  - `test_heading_maps_title_but_not_hash_prefix`: title range excludes `# `.
  - `test_code_fence_markers_are_unmapped_and_body_is_mapped`: code content maps to interior source only.
  - `test_trimmed_whitespace_is_not_mapped`: source map starts/ends at retained Block text.
  - `test_table_and_list_content_have_monotonic_maps`: retained rows/items map to exact source positions.
  - `test_rejects_unsupported_splitlines_separators`: parameterized lone CR, VT, FF, U+001C–U+001E, NEL, U+2028 and U+2029 are rejected with a clear error before block parsing.
- [x] **Step 2: Run focused tests and confirm failures expose missing source-map fields/behavior.**
- [x] **Step 3: Implement maps while parsing; do not reconstruct them from line numbers afterward.**
- [x] **Step 4: Re-run focused ingest and source-mapping tests; confirm existing document JSON/CLI behavior remains compatible or version it explicitly.**

### Task 3: Chunk passage adapter

**Files:**
- Create: `rag_study/chunk_passages.py`
- Modify: `rag_study/retrieval.py` only for shared hit typing if needed
- Test: `tests/test_chunk_passages.py`

**Interfaces:**
- `ChunkPassage` has `passage_id`, `chunk_id`, `source_name`, `source_sha256`, `coordinate_scheme`, `text`, `source_ranges`, `strategy`, and `parameters`.
- `chunk_passages(document, chunks) -> list[ChunkPassage]` verifies document identity/checksum, resolves every `SourceSpan` by `block_id`, projects ranges, and rejects inconsistent/empty maps.
- Passage IDs are deterministic from source checksum, chunk ID, strategy and parameters; no random/time component.

- [x] **Step 1: Write failing tests**
  - `test_chunk_crossing_blocks_keeps_separate_source_ranges`: result has one range per mapped Block and does not cover between-block source text.
  - `test_generated_double_newline_has_no_source_range`: `\n\n` in chunk text does not widen any projected range.
  - `test_overlap_chunks_retain_duplicate_ranges_without_changing_gold`: duplicate ranges remain attributable to hits; downstream union is idempotent.
  - `test_rejects_document_checksum_or_chunk_block_mismatch`: adapter fails closed.
- [x] **Step 2: Run focused tests to verify the missing adapter contract.**
- [x] **Step 3: Implement deterministic adaptation from Chunk spans through parser maps.**
- [x] **Step 4: Re-run focused adapter and model tests.**

### Task 4: Versioned multi-range metrics

**Files:**
- Modify: `rag_study/retrieval_metrics.py`
- Test: `tests/test_retrieval_metrics.py`

**Interfaces:**
- Retrieval hits expose a normalized sequence of `SourceRange`; paragraph hit compatibility supplies its existing single `[char_start,char_end)` range.
- `evidence_metrics(evidence_sets, hits, k, *, metric_version="source_range_coverage_v2")` preserves current AND/OR, macro and source-document proxy definitions while reading one-or-many ranges per hit.
- v1 run artifacts remain interpreted by their existing manifest; do not mutate saved outputs. Existing schema-v2 anchors acquire the implicit coordinate scheme only after source checksum and exact decoded-slice validation.

- [x] **Step 1: Write failing tests**
  - `test_disjoint_ranges_cover_only_when_union_has_no_gap`.
  - `test_duplicate_and_overlapping_chunk_ranges_do_not_inflate_recall`.
  - `test_rejects_checksum_and_coordinate_scheme_mismatch`.
  - `test_paragraph_single_range_metrics_match_v1_fixture`.
  - `test_alternative_evidence_sets_keep_or_and_anchor_groups_keep_and`.
- [x] **Step 2: Run focused metric tests and confirm expected failures.**
- [x] **Step 3: Implement explicit multi-range extraction, validation and coverage without gap filling.**
- [x] **Step 4: Re-run focused metric tests and historical paragraph fixtures.**

### Task 5: Chunk BM25 evaluation mode and manifest

**Files:**
- Modify: `rag_study/retrieval_experiments.py`, `rag_study/cli.py`
- Test: `tests/test_retrieval_experiments.py`, `tests/test_cli.py`

**Interfaces:**
- Add `--segmentation {paragraphs,chunks}` to `evaluate-bm25`, default `paragraphs`; add chunk parameters `--max-units` and `--overlap-units` only when chunk mode is selected.
- `run_bm25(..., segmentation="paragraphs", max_units=120, overlap_units=0)` preserves existing default behavior; chunk mode loads supported TXT source docs, parses/chunks/adapts each, then uses the same BM25 scoring and question split gates.
- Chunk run manifest uses experiment `bm25_chunks_v1`, `metric_version=source_range_coverage_v2`, source-map/coordinate versions, chunk strategy/params, tokenizer and candidate count. Paragraph mode keeps its existing experiment identifier and metric version.
- Output directory non-overwrite, review gate and no-test-split-on-draft behavior remain unchanged.

- [x] **Step 1: Write failing tests**
  - CLI parser accepts chunk segmentation and parameters; paragraph mode defaults exactly as before.
  - Dev draft chunk preview runs through chunk passages and records source-map/chunk/metric versions.
  - Changing `max_units` changes indexed chunk passages while gold anchors/checksum remain unchanged.
  - Checksum mismatch or invalid labels prevents run output creation.
  - Existing paragraph fixture produces unchanged rankings/metrics/manifest contract.
- [x] **Step 2: Run focused runner/CLI tests and verify they fail for the missing mode.**
- [x] **Step 3: Implement chunk-mode loading/indexing/output and keep paragraph mode as compatibility path.**
- [x] **Step 4: Run focused and full software suites; inspect generated dev artifact and replay determinism.**

## Execution gates

- Before code: reviewer accepts this schema/plan; then perform each task test-first in sequence.
- Before any retrieval preview: check AC-C01/AC-P02/AC-M03 dependencies, risk ledger, draft-only gate and artifact destination. No benchmark claim from a dev preview.
- After each task: update `TIEN_DO.md`; at the complete adapter milestone, write a frozen checksum handoff and request read-only reviewer.
- AC-C01 can only be marked achieved after integration evidence shows chunk settings alter indexed passages and metrics still read immutable source anchors. AC-P02 requires proven source mapping. AC-M03 requires approved separator/range policy and examples.
