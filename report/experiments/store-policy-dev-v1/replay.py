"""Replay the store policy development comparison using the M35 worktree."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORKTREE = ROOT / ".worktrees/chunk-strategy-child"
sys.path.insert(0, str(WORKTREE))

from rag_study.chunk_passages import chunk_passages
from rag_study.e5_chunking import chunk_document_e5
from rag_study.e5_tokenizer import load_e5_tokenizer
from rag_study.evaluation import validate_evaluation_file
from rag_study.ingest import load_document
from rag_study.retrieval import BM25Index
from rag_study.retrieval_metrics import evidence_metrics


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    source = ROOT / "data/corpus-examples/cua-hang-gia-dinh-v2/chinh-sach-mua-hang.md"
    labels = ROOT / "data/evaluation/store-policy-v2-dev-v1.jsonl"
    errors = validate_evaluation_file(labels, source.parent)
    if errors:
        raise ValueError(errors)
    rows = [json.loads(line) for line in labels.read_text(encoding="utf-8").splitlines()]
    if any(row["split"] != "dev" for row in rows):
        raise ValueError("Expected only development data")
    asset = WORKTREE / "data/processed/multilingual-e5-base-tokenizer.json"
    tokenizer = load_e5_tokenizer(asset)
    document = load_document(source, language="vi")
    result = dict(mode="draft_dev_preview", source_sha256=digest(source),
                  labels_sha256=digest(labels), tokenizer_sha256=digest(asset),
                  script_sha256=digest(Path(__file__)), document=document.to_dict(),
                  bm25=dict(k1=1.2, b=0.75), runs=[])
    for strategy in ("fixed_window", "paragraph_aware_window", "structure_first_child",
                     "sentence_packed_heuristic"):
        for cap in (256, 512):
            for overlap in (0, round(cap * 0.15)):
                chunks = chunk_document_e5(document, tokenizer, cap, overlap, strategy=strategy)
                passages = chunk_passages(document, chunks)
                index = BM25Index(passages, k1=1.2, b=0.75)
                predictions = []
                for row in rows:
                    hits = index.search(row["question"], k=5)
                    predictions.append(dict(question_id=row["question_id"],
                                            ranked_ids=[hit.passage.passage_id for hit in hits],
                                            at_1=evidence_metrics(row["evidence_sets"], hits, 1),
                                            at_5=evidence_metrics(row["evidence_sets"], hits, 5)))
                result["runs"].append(dict(strategy=strategy, cap=cap, overlap=overlap,
                                           passages=[p.to_dict() for p in passages],
                                           predictions=predictions))
    with output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
