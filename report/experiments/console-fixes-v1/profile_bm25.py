"""Warm local SQLite/BM25 timings; run with a new output filename."""
import argparse
import hashlib
import json
import math
import platform
import sqlite3
import statistics
import sys
import tempfile
import time
from pathlib import Path
from types import ModuleType
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from rag_study.rag_retrieval import RAGRetriever
from rag_study.vector_store import VectorStore


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    dest = parser.parse_args().output
    archive_dir = HERE.parent / "store-retrieval-dev-v1"
    old = ModuleType("rag_study.baseline_retrieval")
    old.__package__ = "rag_study"
    with ZipFile(archive_dir / "replay-inputs.zip") as archive:
        code = archive.read(".worktrees/chunk-strategy-child/rag_study/rag_retrieval.py")
    expected = json.loads((archive_dir / "results.json").read_text(encoding="utf-8"))
    if hashlib.sha256(code).hexdigest() != expected["engine_hashes"]["rag_retrieval.py"]:
        raise ValueError("Unexpected baseline version")
    exec(compile(code, "frozen/rag_retrieval.py", "exec"), old.__dict__)
    result = dict(platform=platform.platform(), python=sys.version, sqlite=sqlite3.sqlite_version,
                  baseline_sha256=hashlib.sha256(code).hexdigest(), runs=[])
    with tempfile.TemporaryDirectory() as directory:
        for size in (80, 800):
            with VectorStore(Path(directory) / f"{size}.sqlite") as store:
                records = [dict(chunk_id=f"c{i}", passage_id=f"p{i}", document_id="demo",
                                text=f"item group{i%9} variant{i%17}", vector=[1.0]*64)
                           for i in range(size)]
                store.replace_index(dict(fingerprint=str(size), model_tag="fixture", vector_dimension=64), records)
                rankings = {}
                for mode, cls in (("before", old.RAGRetriever), ("after", RAGRetriever)):
                    rt = cls(None, store)
                    rt.retrieve("item", "bm25", 5)
                    times = []
                    rankings[mode] = []
                    for i in range(25):
                        start = time.perf_counter()
                        hits = rt.retrieve(f"group{i%9} variant{i%17}", "bm25", 5)
                        times.append(1000 * (time.perf_counter() - start))
                        rankings[mode].append([hit["chunk_id"] for hit in hits])
                    result["runs"].append(dict(size=size, mode=mode, milliseconds=times,
                                               median=statistics.median(times),
                                               p95=sorted(times)[math.ceil(.95*len(times))-1]))
                if rankings["before"] != rankings["after"]:
                    raise ValueError("Ranking changed")
    with dest.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2)


if __name__ == "__main__":
    main()
