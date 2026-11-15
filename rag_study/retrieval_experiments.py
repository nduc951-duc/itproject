"""Reproducible BM25 experiment runner. Draft runs are development-only."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import platform
from pathlib import Path
import sys
from time import perf_counter

from .evaluation import validate_evaluation_file
from .retrieval import BM25Index, paragraph_passages
from .retrieval_metrics import METRIC_NAMES, evidence_metrics
from .provenance import capture_provenance


def load_txt_corpus(corpus_dir: str | Path):
    root = Path(corpus_dir)
    if not root.is_dir():
        raise ValueError("Corpus directory does not exist")
    files = sorted(path for path in root.rglob("*") if path.is_file())
    if not files or any(path.suffix.lower() != ".txt" for path in files):
        raise ValueError("This baseline requires a non-empty, TXT-only corpus directory")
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
) -> dict:
    if split not in ("dev", "test"):
        raise ValueError("split must be dev or test")
    if split == "test" and allow_draft:
        raise ValueError("Draft preview cannot evaluate the test split")
    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer")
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

    passages, corpus_manifest = load_txt_corpus(corpus_dir)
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
            metrics=evidence_metrics(row["evidence_sets"], hits, k),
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
                "measurement. Document-level source hits can miss the actual evidence. "
                "Reviewed status is declared metadata, not external identity verification.",
    )
    manifest = dict(
        experiment="bm25_original_paragraphs_v2",
        created_at_utc=datetime.now(timezone.utc).isoformat(),
        mode=mode, split=split, k=k, k1=k1, b=b,
        segmentation="non-empty original TXT paragraphs, including standalone title",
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
                               "the union of top-k ranges in matching source checksums",
            "all_evidence_success": "1 if any alternative evidence set is fully covered by top-k",
            "source_document_recall": "Best alternative fraction of source documents present in top-k",
            "source_document_rr": "Inverse first passage rank from any relevant source document; "
                                  "a source-match proxy, not answer-bearing passage MRR",
        },
    )
    provenance = capture_provenance()
    code_snapshot = provenance.pop("code_snapshot")
    manifest.update(provenance)
    manifest["metric_version"] = "source_range_coverage_v1"
    manifest["code_snapshot_directory"] = "code"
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
    # Only selected questions are copied into the run, not test rows in a dev preview.
    (output / "questions.jsonl").write_bytes(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in selected).encode("utf-8")
    )
    return summary