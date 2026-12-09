"""Structural accounting for the pinned E5 token-budget chunker.

This module deliberately measures source coverage and chunk/token structure only.
It does not run retrieval, inspect labels, or estimate retrieval quality.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import platform
import re

from .e5_chunking import chunk_document_e5
from .e5_tokenizer import TOKENIZER_REVISION, TOKENIZER_SHA256
from .ingest import load_document

_WORD = re.compile(r"\S+")
_STRATEGIES = (
    "fixed_window_e5_v1",
    "paragraph_aware_e5_v1",
    "structure_first_child_e5_v1",
    "sentence_packed_heuristic_e5_v1",
)
_CAPS = (256, 512)


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _nearest_rank(values: list[int], percentile: float) -> int | None:
    if not values:
        return None
    return sorted(values)[max(0, math.ceil(percentile * len(values)) - 1)]


def _overlap_15(cap: int) -> int:
    return (cap * 15 + 50) // 100


def _manifest_local_path(record_path: str, corpus_root: Path) -> Path:
    relative = Path(record_path)
    if relative.is_absolute():
        raise ValueError(f"Manifest record path must be relative: {record_path}")
    if relative.parts[:2] == ("data", "corpus"):
        relative = Path(*relative.parts[2:])
    candidate = (corpus_root / relative).resolve(strict=True)
    if corpus_root not in candidate.parents:
        raise ValueError(f"Manifest path escapes corpus root: {record_path}")
    return candidate


def _load_manifest_documents(manifest_path: Path, corpus_root: Path, *, study_report: bool = True):
    manifest_path = Path(manifest_path).resolve(strict=True)
    corpus_root = Path(corpus_root).resolve(strict=True)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest.get("corpus_id"), str) or not manifest["corpus_id"].strip():
        raise ValueError("Expected a non-empty corpus_id")
    if study_report and manifest["corpus_id"] != "rag-vietnamese-v2":
        raise ValueError("Expected the rag-vietnamese-v2 study manifest")
    if manifest.get("status") != "study_corpus_not_eval":
        raise ValueError("Expected a study_corpus_not_eval manifest")
    if manifest.get("counts", {}).get("gold_questions") != 0:
        raise ValueError("E5 structural report requires zero gold questions")

    documents = []
    for record in manifest.get("documents", []):
        suffix = Path(record.get("path", "")).suffix.lower()
        if suffix not in {".md", ".markdown", ".txt"}:
            continue
        source = _manifest_local_path(record["path"], corpus_root)
        expected = record.get("corpus_sha256")
        observed = _digest(source)
        if expected != observed:
            raise ValueError(f"SHA-256 mismatch for manifest source {record['path']}")
        document = load_document(source, language=record.get("language"))
        documents.append((record, source, document, observed))
    if not documents:
        raise ValueError("No local text documents found in manifest")
    if study_report and len(documents) != 6:
        raise ValueError(f"Expected exactly six manifest-local documents, found {len(documents)}")
    return manifest_path, corpus_root, manifest, documents


def _code_fingerprints(repo_root: Path, runner_path: Path | None) -> dict[str, str]:
    files = {
        "rag_study/e5_chunking.py": repo_root / "rag_study" / "e5_chunking.py",
        "rag_study/e5_tokenizer.py": repo_root / "rag_study" / "e5_tokenizer.py",
        "rag_study/e5_structural_report.py": repo_root / "rag_study" / "e5_structural_report.py",
        "rag_study/ingest.py": repo_root / "rag_study" / "ingest.py",
        "rag_study/models.py": repo_root / "rag_study" / "models.py",
    }
    if runner_path is not None:
        runner_path = Path(runner_path).resolve(strict=True)
        files["analysis_runner.py"] = runner_path
    return {name: _digest(path) for name, path in files.items()}


def _validated_chunk_units(document, chunk, source_units, tokenizer, max_tokens):
    if chunk.document_id != document.document_id:
        raise ValueError("Chunk document identity does not match manifest document")
    blocks = {block.block_id: block for block in document.blocks}
    parts = []
    span_block_ids = []
    for span in chunk.source_spans:
        block = blocks.get(span.block_id)
        if block is None or not 0 <= span.block_char_start < span.block_char_end <= len(block.text):
            raise ValueError("Chunk contains an invalid source span")
        parts.append(block.text[span.block_char_start:span.block_char_end])
        span_block_ids.append(span.block_id)
    if not parts or "\n\n".join(parts) != chunk.text:
        raise ValueError("Chunk text cannot be reconstructed from its source spans")
    if tuple(dict.fromkeys(span_block_ids)) != chunk.block_ids:
        raise ValueError("Chunk block IDs do not match its source spans")
    expected_paths = tuple(dict.fromkeys(
        blocks[block_id].heading_path for block_id in span_block_ids
        if blocks[block_id].heading_path
    ))
    if expected_paths != chunk.heading_paths:
        raise ValueError("Chunk heading paths do not match its source blocks")
    measured = len(tokenizer.encode("passage: " + chunk.text, add_special_tokens=True).ids)
    if measured != chunk.unit_count or measured > max_tokens:
        raise ValueError("Chunk passage-token count violates the E5 budget")
    covered = {
        identity for identity, source_text in source_units.items()
        if any(identity[1] == span.block_id
               and span.block_char_start <= identity[2]
               and identity[3] <= span.block_char_end for span in chunk.source_spans)
    }
    return covered, len(chunk.source_spans), len(set(chunk.block_ids)) > 1


def _shared_source_text(previous_chunk, chunk, document) -> str:
    """Render the exact shared source ranges, preserving original separators."""
    previous = {span.block_id: span for span in previous_chunk.source_spans}
    current = {span.block_id: span for span in chunk.source_spans}
    blocks = {block.block_id: block for block in document.blocks}
    parts = []
    for block in document.blocks:
        left = previous.get(block.block_id)
        right = current.get(block.block_id)
        if left is None or right is None:
            continue
        first = max(left.block_char_start, right.block_char_start)
        last = min(left.block_char_end, right.block_char_end)
        if first < last:
            parts.append(blocks[block.block_id].text[first:last])
    return "\n\n".join(parts)


def build_e5_structural_report(
    manifest_path: str | Path,
    corpus_root: str | Path,
    tokenizer,
    *,
    runner_path: str | Path | None = None,
) -> dict:
    """Build the fixed 16-row structural comparison from six manifest sources."""
    manifest_path, _, manifest, documents = _load_manifest_documents(
        Path(manifest_path), Path(corpus_root)
    )
    source_text: dict[tuple[str, str, int, int], str] = {}
    document_units = {}
    for record, _, document, _ in documents:
        units = {}
        for block in document.blocks:
            for match in _WORD.finditer(block.text):
                identity = (record["document_id"], block.block_id, match.start(), match.end())
                units[identity] = match.group(0)
        source_text.update(units)
        document_units[record["document_id"]] = units
    source_identities = set(source_text)
    if not source_identities:
        raise ValueError("Manifest-local documents contain no whitespace source units")

    settings = (
        (256, 0, "0%"), (512, 0, "0%"),
        (256, _overlap_15(256), "15%"), (512, _overlap_15(512), "15%"),
    )
    rows = []
    for max_tokens, overlap_tokens, overlap_label in settings:
        for strategy in _STRATEGIES:
            frequencies: Counter = Counter()
            passage_token_counts = []
            chunk_count = 0
            source_span_count = 0
            spanning_chunks = 0
            pairwise_overlap_units = 0
            pairwise_overlap_tokens = 0
            for record, _, document, _ in documents:
                doc_id = record["document_id"]
                previous: set = set()
                previous_chunk = None
                for chunk in chunk_document_e5(
                    document, tokenizer, max_tokens, overlap_tokens, strategy=strategy
                ):
                    covered, span_count, spans_blocks = _validated_chunk_units(
                        document, chunk, document_units[doc_id], tokenizer, max_tokens
                    )
                    chunk_count += 1
                    source_span_count += span_count
                    spanning_chunks += spans_blocks
                    passage_token_counts.append(chunk.unit_count)
                    for identity in covered:
                        frequencies[identity] += 1
                    common = previous.intersection(covered)
                    pairwise_overlap_units += len(common)
                    if common:
                        overlap_text = _shared_source_text(previous_chunk, chunk, document)
                        if not overlap_text:
                            raise ValueError("Repeated source units have no intersecting source text")
                        pairwise_overlap_tokens += len(
                            tokenizer.encode(overlap_text, add_special_tokens=False).ids
                        )
                    previous = covered
                    previous_chunk = chunk
            repeated = sum(frequencies[unit] > 1 for unit in source_identities)
            missing = sum(frequencies[unit] == 0 for unit in source_identities)
            covered_count = len(source_identities) - missing
            rows.append({
                "strategy": strategy,
                "max_tokens": max_tokens,
                "overlap_label": overlap_label,
                "overlap_tokens": overlap_tokens,
                "chunk_count": chunk_count,
                "passage_token_p50_nearest_rank": _nearest_rank(passage_token_counts, .50),
                "passage_token_p95_nearest_rank": _nearest_rank(passage_token_counts, .95),
                "passage_token_max": max(passage_token_counts, default=0),
                "total_indexed_passage_tokens": sum(passage_token_counts),
                "source_unit_count": len(source_identities),
                "covered_source_unit_count": covered_count,
                "source_unit_coverage_ratio": covered_count / len(source_identities),
                "missing_source_unit_count": missing,
                "repeated_source_unit_count": repeated,
                "repeated_source_unit_ratio": repeated / len(source_identities),
                "pairwise_overlap_source_unit_count": pairwise_overlap_units,
                "pairwise_overlap_content_token_count": pairwise_overlap_tokens,
                "source_span_count": source_span_count,
                "provenance_verified_chunk_count": chunk_count,
                "invalid_source_span_count": 0,
                "chunks_spanning_more_than_one_block": spanning_chunks,
            })

    repo_root = Path(__file__).resolve().parents[1]
    return {
        "report_version": "e5_chunk_structure_v1",
        "analysis": "structural_only",
        "retrieval_quality_evaluated": False,
        "corpus_id": manifest["corpus_id"],
        "manifest_filename": manifest_path.name,
        "manifest_sha256": _digest(manifest_path),
        "included_records": [
            {"document_id": record["document_id"], "path": record["path"],
             "sha256": checksum, "source_format": source.suffix.lower(),
             "translation_status": record.get("translation_status"),
             "document_kind": record.get("document_kind")}
            for record, source, _, checksum in documents
        ],
        "excluded_link_only_source_count": len(manifest.get("link_only_sources", [])),
        "gold_question_count": 0,
        "tokenizer": {
            "profile": "intfloat/multilingual-e5-base",
            "revision": TOKENIZER_REVISION,
            "sha256": TOKENIZER_SHA256,
            "asset_filename": "multilingual-e5-base-tokenizer.json",
        },
        "method": {
            "unit": "full E5 passage encoding of 'passage: ' plus chunk text, including special tokens",
            "source_unit_identity": "(manifest document_id, parser block_id, decoded block character start, decoded block character end)",
            "source_unit_coverage": "source units covered by at least one validated source span / all source units",
            "repeated_source_unit_count": "unique source-unit identities covered by more than one chunk",
            "pairwise_overlap": "shared source units in adjacent chunks; content tokens are counted without prefix/special tokens",
            "overlap_policy": "requested E5 content-token suffix; realized overlap may be lower at whitespace/sentence boundaries and is reduced if needed to fit a new source unit",
            "percentiles": "nearest rank: sorted[ceil(p*n)-1]",
            "overlap_15_percent_rounding": "nearest integer, half values rounded upward",
            "overlap_tokens": {str(cap): _overlap_15(cap) for cap in _CAPS},
            "settings": "four strategies x E5 passage caps 256/512 x requested overlaps 0/15 percent; 16 rows",
            "sentence_packed_heuristic_e5_v1": "simple punctuation heuristic .?!… followed by whitespace or end of block; sentence packing on paragraph/heading blocks, exact token-budget whitespace fallback elsewhere and for long sentences",
        },
        "fingerprints": {
            "python_version": platform.python_version(),
            "code_sha256": _code_fingerprints(repo_root, Path(runner_path) if runner_path else None),
            "data_sha256": {
                record["document_id"]: checksum for record, _, _, checksum in documents
            },
        },
        "results": rows,
    }


def write_e5_structural_report(
    report: dict,
    frozen_path: str | Path,
    *,
    reproduce: bool = False,
) -> Path:
    """Write once, or write a `.reproduced.json` sidecar and compare it."""
    frozen = Path(frozen_path)
    destination = frozen.with_name(frozen.stem + ".reproduced" + frozen.suffix) if reproduce else frozen
    if reproduce:
        if not frozen.is_file():
            raise FileNotFoundError(f"Frozen report not found: {frozen}")
    elif frozen.exists():
        raise FileExistsError(f"frozen report already exists: {frozen}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    destination.write_text(rendered, encoding="utf-8")
    if reproduce:
        expected = json.loads(frozen.read_text(encoding="utf-8"))
        if report != expected:
            raise ValueError(f"Reproduction differs from frozen report; inspect {destination}")
    return destination
