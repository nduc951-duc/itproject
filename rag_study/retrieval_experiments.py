"""Reproducible BM25 experiment runner. Draft runs are development-only."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import platform
from pathlib import Path
import sys
from time import perf_counter

from .chunk_passages import chunk_passages
from .chunking import SENTENCE_PACKED_OVERLAP_POLICY, chunk_document
from .evaluation import validate_evaluation_file
from .ingest import load_document
from .retrieval import BM25Index, paragraph_passages
from .retrieval_metrics import METRIC_NAMES, evidence_metrics
from .provenance import capture_provenance


def _corpus_files(corpus_dir: str | Path) -> tuple[Path, list[Path]]:
    root = Path(corpus_dir)
    if not root.is_dir():
        raise ValueError("Corpus directory does not exist")
    files = sorted(path for path in root.rglob("*") if path.is_file())
    if not files or any(path.suffix.lower() != ".txt" for path in files):
        raise ValueError("BM25 experiment requires a non-empty, TXT-only corpus directory")
    return root, files


def load_txt_corpus(corpus_dir: str | Path):
    """Load the original-paragraph baseline; its output contract remains unchanged."""
    root, files = _corpus_files(corpus_dir)
    by_id = {}
    corpus_manifest = []
    for path in files:
        raw = path.read_bytes()
        corpus_manifest.append(dict(
            path=path.relative_to(root).as_posix(),
            source_sha256=hashlib.sha256(raw).hexdigest(), utf8_bytes=len(raw),
        ))
        for passage in paragraph_passages(path):
            by_id.setdefault(passage.passage_id, passage)
    if not by_id:
        raise ValueError("Corpus has no non-empty text passages")
    return list(by_id.values()), corpus_manifest


def load_chunk_corpus(
    corpus_dir: str | Path, *, max_units: int = 120, overlap_units: int = 0,
    strategy: str = "paragraph_aware_window_v2",
):
    """Load TXT documents, chunk them, and retain source-coordinate ranges."""
    if type(max_units) is not int or max_units < 1:
        raise ValueError("max_units must be a positive integer")
    if type(overlap_units) is not int or not 0 <= overlap_units < max_units:
        raise ValueError("overlap_units must be between zero and max_units - 1")
    root, files = _corpus_files(corpus_dir)
    passages_by_id = {}
    corpus_manifest = []
    for path in files:
        raw = path.read_bytes()
        document = load_document(path)
        chunks = chunk_document(document, max_units=max_units, overlap_units=overlap_units,
                                strategy=strategy)
        passages = chunk_passages(document, chunks)
        corpus_manifest.append(dict(
            path=path.relative_to(root).as_posix(),
            source_sha256=hashlib.sha256(raw).hexdigest(),
            utf8_bytes=len(raw),
            chunk_count=len(chunks),
        ))
        for passage in passages:
            passages_by_id.setdefault(passage.passage_id, passage)
    if not passages_by_id:
        raise ValueError("Corpus has no non-empty chunk passages")
    return list(passages_by_id.values()), corpus_manifest


def run_bm25(
    questions_path: str | Path,
    corpus_dir: str | Path,
    output_dir: str | Path,
    *,
    split: str = "dev",
    allow_draft: bool = False,
    k: int = 5,
    k1: float = 1.2,
    b: float = .75,
    segmentation: str = "paragraphs",
    max_units: int = 120,
    overlap_units: int = 0,
    chunk_strategy: str = "paragraph_aware_window_v2",
) -> dict:
    if split not in ("dev", "test"):
        raise ValueError("split must be dev or test")
    if split == "test" and allow_draft:
        raise ValueError("Draft preview cannot evaluate the test split")
    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer")
    if segmentation not in ("paragraphs", "chunks"):
        raise ValueError("segmentation must be paragraphs or chunks")
    if segmentation == "paragraphs" and chunk_strategy != "paragraph_aware_window_v2":
        raise ValueError("chunk_strategy is only valid with chunk segmentation")
    if output_dir is None:
        raise ValueError("output_dir is required")
    questions_path, output = Path(questions_path), Path(output_dir)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Output run already exists; choose a new output directory")
    errors = validate_evaluation_file(questions_path, corpus_dir)
    if errors:
        raise ValueError("Invalid labels:\n" + "\n".join(errors))
    raw_questions = questions_path.read_bytes()
    rows = [json.loads(line) for line in raw_questions.decode("utf-8-sig").splitlines()
            if line.strip()]
    if any(row.get("schema_version") != 2 for row in rows):
        raise ValueError("BM25 experiments require schema v2 source anchors")
    selected = [row for row in rows if row["split"] == split]
    if not selected:
        raise ValueError(f"No questions in selected split: {split}")
    if not allow_draft and any(row["review"]["status"] != "approved" for row in selected):
        raise ValueError("Human review required; use --allow-draft for dev preview only")

    if segmentation == "paragraphs":
        passages, corpus_manifest = load_txt_corpus(corpus_dir)
        metric_version = "source_range_coverage_v1"
    else:
        passages, corpus_manifest = load_chunk_corpus(
            corpus_dir, max_units=max_units, overlap_units=overlap_units,
            strategy=chunk_strategy,
        )
        metric_version = "source_range_coverage_v2"

    index_start = perf_counter()
    index = BM25Index(passages, k1=k1, b=b)
    indexing_seconds = perf_counter() - index_start

    predictions = []
    for row in selected:
        start = perf_counter()
        hits = index.search(row["question"], k=k)
        query_seconds = perf_counter() - start
        predictions.append(dict(
            question_id=row["question_id"], question=row["question"],
            question_type=row["question_type"], split=split,
            answerable=row["answerable"], review_status=row["review"]["status"],
            metrics=evidence_metrics(
                row["evidence_sets"], hits, k,
                metric_version=metric_version,
                coordinate_scheme="decoded_text_codepoint_v1",
            ),
            query_seconds=query_seconds,
            hits=[hit.to_dict() for hit in hits],
        ))

    answerable = [prediction for prediction in predictions if prediction["answerable"]]
    means = {
        name: sum(prediction["metrics"][name] for prediction in answerable) / len(answerable)
        if answerable else None for name in METRIC_NAMES
    }
    mode = "draft_dev_preview" if allow_draft else "reviewed_evaluation"
    gates = dict(
        data_integrity_passed=True,
        review_gate_passed=all(row["review"]["status"] == "approved" for row in selected),
        retrieval_samples_present=bool(answerable),
        protocol_passed=False,
    )
    summary = dict(
        mode=mode, benchmark_ready=False, split=split, k=k,
        segmentation=segmentation,
        gates=gates,
        acceptance_status="draft_preview" if allow_draft else "not_assessed",
        acceptance_note="The runner validates data and declared review metadata only. "
                        "Research-protocol acceptance must be assessed separately; "
                        "neither CLI mode nor a non-empty sample certifies a benchmark.",
        questions_evaluated=len(predictions), answerable_count=len(answerable),
        unanswerable_count=len(predictions)-len(answerable), metrics=means,
        aggregation="Macro mean over answerable questions only; null for no answerable questions",
        no_hits_count=sum(not prediction["hits"] for prediction in predictions),
        warning="Draft scores are technical preview only. No generation or answer-accuracy "
                "measurement. Retrieved source ranges still do not measure answer correctness. "
                "Reviewed status is declared metadata, not external identity verification.",
    )
    if segmentation == "chunks":
        summary["chunking"] = dict(
            strategy=chunk_strategy,
            unit_definition="whitespace-delimited unit, not a model tokenizer token",
            max_units=max_units, overlap_units=overlap_units,
        )
        if chunk_strategy == "sentence_packed_heuristic_v1":
            summary["chunking"]["overlap_policy"] = SENTENCE_PACKED_OVERLAP_POLICY

    manifest = dict(
        experiment=("bm25_original_paragraphs_v2" if segmentation == "paragraphs"
                    else "bm25_chunks_v1"),
        created_at_utc=datetime.now(timezone.utc).isoformat(),
        mode=mode, split=split, k=k, k1=k1, b=b,
        segmentation=("non-empty original TXT paragraphs, including standalone title"
                      if segmentation == "paragraphs" else f"{chunk_strategy} chunks"),
        normalization="NFC + casefold + Unicode word runs; syllables, no stopwords, accents retained",
        idf="log(1+(N-df+0.5)/(df+0.5))", query_term_weight="binary",
        score="sum(idf * tf*(k1+1)/(tf+k1*(1-b+b*dl/avgdl)))",
        tie_break="score descending then passage_id ascending; zero-score hits omitted",
        questions_source_sha256=hashlib.sha256(raw_questions).hexdigest(),
        evaluated_question_ids=[row["question_id"] for row in selected],
        corpus=corpus_manifest, passage_count=len(passages),
        source_count=len({p.source_sha256 for p in passages}),
        python=sys.version, platform=platform.platform(),
        index_seconds=indexing_seconds,
        timing_note="Single local diagnostic run; no warm-up/repetition; not a latency benchmark",
        metric_definitions={
            "evidence_recall": "Best alternative fraction of unique anchors fully covered by "
                               "the union of top-k source ranges with matching source checksum",
            "all_evidence_success": "1 if any alternative evidence set is fully covered by top-k",
            "source_document_recall": "Best alternative fraction of source documents present in top-k",
            "source_document_rr": "Inverse first hit rank from any relevant source document; "
                                  "a source-match proxy, not answer-bearing passage MRR",
        },
        metric_version=metric_version,
        code_snapshot_directory="code",
    )
    if segmentation == "chunks":
        manifest["chunking"] = dict(
            strategy=chunk_strategy,
            unit_definition="whitespace-delimited unit, not a model tokenizer token",
            max_units=max_units, overlap_units=overlap_units,
        )
        if chunk_strategy == "sentence_packed_heuristic_v1":
            manifest["chunking"]["overlap_policy"] = SENTENCE_PACKED_OVERLAP_POLICY
        manifest["coordinate_scheme"] = "decoded_text_codepoint_v1"
        manifest["source_map_version"] = "block_source_map_v1"

    provenance = capture_provenance()
    code_snapshot = provenance.pop("code_snapshot")
    manifest.update(provenance)
    output.mkdir(parents=True, exist_ok=True)
    for name, source in code_snapshot.items():
        destination = output / "code" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source.encode("utf-8"))
    for name, value in (("manifest.json", manifest), ("summary.json", summary)):
        (output / name).write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    (output / "predictions.jsonl").write_bytes(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in predictions).encode("utf-8")
    )
    (output / "questions.jsonl").write_bytes(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in selected).encode("utf-8")
    )
    return summary
