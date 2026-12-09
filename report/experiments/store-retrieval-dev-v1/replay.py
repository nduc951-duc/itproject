"""Compare the three console retrieval modes on the frozen policy dev fixture."""
import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path
from types import SimpleNamespace
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[3]
ENGINE = ROOT / ".worktrees/chunk-strategy-child"
sys.path.insert(0, str(ENGINE))

from rag_study.evaluation import validate_evaluation_file
from rag_study.models import SourceRange
from rag_study.ollama_client import OllamaClient
from rag_study.rag_retrieval import RAGRetriever, RRF_K
from rag_study.retrieval import SearchHit
from rag_study.retrieval_metrics import evidence_metrics
from rag_study.vector_store import VectorStore


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    if output.exists():
        raise FileExistsError(output)
    labels = ROOT / "data/evaluation/store-policy-v2-dev-v1.jsonl"
    source = ROOT / "data/corpus-examples/cua-hang-gia-dinh-v2/chinh-sach-mua-hang.md"
    db = ENGINE / "data/processed/store-policy-v2.sqlite"
    errors = validate_evaluation_file(labels, source.parent)
    if errors:
        raise ValueError(errors)
    rows = [json.loads(line) for line in labels.read_text(encoding="utf-8").splitlines()]
    if any(row["split"] != "dev" for row in rows):
        raise ValueError("Development queries only")
    client = OllamaClient()
    with urlopen(client.base_url + "/api/tags", timeout=10) as response:
        models = json.load(response)["models"]
    with VectorStore.open_readonly(db) as store:
        retriever = RAGRetriever(client, store)
        metadata = store.get_metadata()
        if [s["source_sha256"] for s in metadata["source_documents"]] != [sha(source)]:
            raise ValueError("Indexed document differs from the evaluation source")
        run = dict(status="draft_dev_preview", index=metadata, db_sha256=sha(db),
                   labels_sha256=sha(labels), runner_sha256=sha(Path(__file__)),
                   model=next(m for m in models if m["name"] == retriever.model_tag),
                   metric="source_range_coverage_v2", python=sys.version,
                   platform=platform.platform(), ollama=client.health_check(), rrf_k=RRF_K,
                   engine_hashes={p.name: sha(p) for p in sorted((ENGINE/"rag_study").glob("*.py"))},
                   results=[])
        for row in rows:
            for mode in ("bm25", "dense", "hybrid"):
                hits = retriever.retrieve(row["question"], mode=mode, top_k=5)
                scored = []
                for hit in hits:
                    ranges = [SourceRange(**item) for item in hit["source_ranges"]]
                    passage = SimpleNamespace(source_sha256=hit["source_sha256"], source_ranges=ranges)
                    scored.append(SearchHit(passage, hit["score"]))
                coverage = [evidence_metrics(row["evidence_sets"], scored, k)["all_evidence_success"]
                            for k in range(1, 6)]
                run["results"].append(dict(question_id=row["question_id"], mode=mode,
                                           complete_evidence_at_k=coverage, hits=hits))
    with output.open("x", encoding="utf-8") as stream:
        json.dump(run, stream, ensure_ascii=False, indent=2, allow_nan=False)


if __name__ == "__main__":
    main()
