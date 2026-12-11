"""Replay the historical store-policy run from its frozen code and SQLite snapshot."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rag_study.ollama_client import OllamaClient


def checked_write(target, content, expected):
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {target.name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)


def main():
    relative = Path("report/experiments/store-retrieval-dev-v1")
    original = ROOT / relative
    run = json.loads((original / "results.json").read_text(encoding="utf-8"))
    client = OllamaClient()
    model = run["model"]
    if client.model_digest(model["name"]) != model["digest"]:
        raise ValueError("The installed embedding model differs from the historical digest")
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp)
        engine = Path(".worktrees/chunk-strategy-child")
        files = {engine / "rag_study" / name: sha for name, sha in run["engine_hashes"].items()}
        files[engine / "data/processed/store-policy-v2.sqlite"] = run["db_sha256"]
        with ZipFile(original / "replay-inputs.zip") as archive:
            for path, digest in files.items():
                checked_write(stage / path, archive.read(path.as_posix()), digest)
        source = Path("data/corpus-examples/cua-hang-gia-dinh-v2/chinh-sach-mua-hang.md")
        labels = Path("data/evaluation/store-policy-v2-dev-v1.jsonl")
        checked_write(stage / source, (ROOT / source).read_bytes(), run["index"]["source_documents"][0]["source_sha256"])
        checked_write(stage / labels, (ROOT / labels).read_bytes(), run["labels_sha256"])
        runner = stage / relative / "replay.py"
        checked_write(runner, (original / "replay.py").read_bytes(), run["runner_sha256"])
        result = stage / "new.json"
        subprocess.run([sys.executable, "-I", str(runner), str(result)], cwd=stage, check=True)
        fresh = json.loads(result.read_text(encoding="utf-8"))
        if fresh["model"]["digest"] != model["digest"] or client.model_digest(model["name"]) != model["digest"]:
            raise ValueError("Embedding digest changed during replay")
        def rankings(data):
            return [(r["question_id"], r["mode"], [h["chunk_id"] for h in r["hits"]],
                     r["complete_evidence_at_k"]) for r in data["results"]]
        if rankings(fresh) != rankings(run):
            raise ValueError("Rankings or evidence coverage differ from the frozen run")
        print(f"Verified {len(run['results'])} ranked lists and coverage at k=1..5")


def current_dev(retrieval_256_only=False):
    """Evaluate only the current draft dev partition and print a replayable JSON record."""
    from math import ceil
    from statistics import mean
    from time import perf_counter
    import platform
    from rag_study.ingest import load_document
    from rag_study.e5_tokenizer import load_e5_tokenizer, TOKENIZER_SHA256
    from rag_study.e5_chunking import chunk_document_e5
    from rag_study.chunk_passages import chunk_passages
    from rag_study.retrieval import BM25Index, SearchHit
    from rag_study.retrieval_metrics import evidence_metrics
    from rag_study.rag_index import build_rag_index
    from rag_study.rag_retrieval import RAGRetriever
    from rag_study.vector_store import VectorStore
    from rag_study.source_evidence import validate_source_question
    from rag_study.e5_structural_report import _shared_source_text
    from importlib.metadata import version

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def pct(values, p):
        return sorted(values)[max(0, ceil(len(values)*p)-1)]

    corpus = ROOT / "data/corpus-examples/cua-hang-gia-dinh-v2"
    source = corpus / "chinh-sach-mua-hang.md"
    labels = ROOT / "data/evaluation/store-policy-v2-dev-v1.jsonl"
    manifest = corpus / "manifest.json"
    rows = [r for line in labels.read_text("utf8").splitlines()
            if (r := json.loads(line))["split"] == "dev"]
    assert [r["question_id"] for r in rows] == [f"store-dev-{i:02}" for i in range(1,25)]
    assert sum(r["answerable"] for r in rows) == 19
    sources = {digest(source): source.read_bytes().decode("utf8")}
    for row in rows:
        errors = validate_source_question(row, sources)
        if errors:
            raise ValueError(errors)
    asset = ROOT / "data/processed/multilingual-e5-base-tokenizer.json"
    tok = load_e5_tokenizer(asset)
    doc = load_document(source, language="vi")
    class TimedClient(OllamaClient):
        def embed(self, model, texts):
            start = perf_counter()
            vectors = super().embed(model, texts)
            self.last_embed_ms = 1000 * (perf_counter() - start)
            return vectors

    client = TimedClient(timeout=240)
    result = dict(mode="draft_dev_only", source=digest(source), manifest=digest(manifest),
                  labels=digest(labels), runner=digest(Path(__file__)), tokenizer=TOKENIZER_SHA256,
                  python=sys.version, os=platform.platform(), cpu=platform.processor(),
                  ollama=client.health_check(), engine={f.name:digest(f) for f in sorted((ROOT/"rag_study").glob("*.py"))},
                  models={m:client.model_digest(m) for m in ("bge-m3:latest","qwen2.5:3b")},
                  metric_version="source_range_coverage_v2",tokenizers_version=version("tokenizers"),
                  chunks=[],retrievers={},generation=[])
    def score(row,hits):
        return [evidence_metrics(row["evidence_sets"],hits,k)["evidence_recall"] for k in (1,2,5)]

    def metrics(predictions):
        answerable=[p["recall"] for p in predictions if p["recall"][0] is not None]
        return dict(full=[sum(r[i]==1 for r in answerable) for i in range(3)],
                    mean_recall=[mean(r[i] for r in answerable) for i in range(3)])

    def run_chunks(strategy, cap, overlap):
        start=perf_counter()
        chunks=chunk_document_e5(doc,tok,cap,overlap,strategy=strategy)
        passages=chunk_passages(doc,chunks)
        index=BM25Index(passages)
        build_ms=1000*(perf_counter()-start)
        repeated = sum(len(tok.encode(shared,add_special_tokens=False).ids)
                       for left,right in zip(chunks,chunks[1:])
                       if (shared := _shared_source_text(left,right,doc)))
        counts=[c.unit_count for c in chunks]
        assert max(counts)<=cap
        predictions=[]
        for row in rows:
            hits=index.search(row["question"],k=5)
            predictions.append(dict(id=row["question_id"],hits=[h.passage.chunk_id for h in hits],recall=score(row,hits)))
        return dict(strategy=strategy,cap=cap,overlap=overlap,n=len(counts),tokens=sum(counts),
                    p50=pct(counts,.5),p95=pct(counts,.95),maximum=max(counts),build_ms=build_ms,
                    inventory={p.chunk_id:[[r.char_start,r.char_end] for r in p.source_ranges] for p in passages},
                    repeated_content_tokens=repeated,predictions=predictions,**metrics(predictions))

    def ranking(c):
        return (-c["full"][0],-c["full"][1],c["tokens"],c["overlap"],c["strategy"],c["cap"])
    for strategy in ("fixed_window","paragraph_aware_window","structure_first_child","sentence_packed_heuristic"):
        result["chunks"].append(run_chunks(strategy,256,0))
    for first in sorted(result["chunks"],key=ranking)[:2]:
        for cap,overlap in [(256,38),(512,0),(512,77)]:
            result["chunks"].append(run_chunks(first["strategy"],cap,overlap))
    if retrieval_256_only:
        winner=next(c for c in result["chunks"] if c["strategy"]=="fixed_window" and c["cap"]==256 and c["overlap"]==0)
    else:
        winner=min(result["chunks"],key=ranking)
    args={k:winner[k] for k in ("strategy","cap","overlap")}
    result["selected"]=args
    passages=chunk_passages(doc,chunk_document_e5(doc,tok,args["cap"],args["overlap"],strategy=args["strategy"]))
    passage_map={p.chunk_id:p for p in passages}
    with tempfile.TemporaryDirectory() as td:
        db=Path(td)/"study.sqlite"
        start=perf_counter()
        build_rag_index(manifest,corpus,db,embedder=client,tokenizer=tok,strategy=args["strategy"],
                        max_tokens=args["cap"],overlap_tokens=args["overlap"],
                        expected_model_digest=result["models"]["bge-m3:latest"])
        result["index_ms"]=1000*(perf_counter()-start)
        result["index_bytes"]=db.stat().st_size
        retriever=RAGRetriever(client,VectorStore(db))
        for mode in ("bm25","dense","hybrid"):
            retriever.retrieve(rows[0]["question"],mode,5)
            samples=[]; predictions=[]; embeddings=[]
            for repeat in range(3):
                for row in rows:
                    start=perf_counter()
                    hits=retriever.retrieve(row["question"],mode,5)
                    samples.append(1000*(perf_counter()-start))
                    if mode != "bm25":
                        embeddings.append(client.last_embed_ms)
                    if repeat==0:
                        ranked=[SearchHit(passage_map[h["chunk_id"]],h["score"]) for h in hits]
                        predictions.append(dict(id=row["question_id"],hits=[h["chunk_id"] for h in hits],
                                                scores=[h["score"] for h in hits],recall=score(row,ranked)))
            result["retrievers"][mode]=dict(predictions=predictions,p50_ms=pct(samples,.5),
                                            p95_ms=pct(samples,.95),samples_ms=samples,
                                            query_embed_ms=embeddings,**metrics(predictions))
        start=perf_counter()
        client.embed("bge-m3:latest",[rows[0]["question"]])
        result["single_warm_embed_ms"]=1000*(perf_counter()-start)
        retriever.vector_store.close()
    methods=result["retrievers"]
    if retrieval_256_only:
        result["mode"]="draft_dev_retrieval_256_only"
        result["base_commit"]=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
        print(json.dumps(result,ensure_ascii=False))
        return
    best=min(methods,key=lambda m:(-methods[m]["full"][1],-methods[m]["full"][0],methods[m]["p50_ms"]))
    result["generation_retrieval"]=best
    options=dict(temperature=0,seed=17,num_predict=180,num_ctx=4096)
    instruction="Trả lời ngắn bằng tiếng Việt theo chính sách cửa hàng. Với mỗi kết luận, dẫn mã đoạn [S1], [S2] nếu có căn cứ. Khi thiếu căn cứ, nêu rõ điều chưa biết. Không tự đặt quy định."
    result.update(chat_options=options,instruction=instruction)
    model="qwen2.5:3b"
    client.chat(model,[dict(role="user",content="Chào bạn")],dict(options,num_predict=5))
    for i,n in enumerate((8,9,11,15,20,23)):
        row=rows[n-1]
        ids=methods[best]["predictions"][n-1]["hits"][:2]
        contexts=dict(empty=[],retrieved=[passage_map[k].text for k in ids],
                      oracle=[a["quote"] for a in row["evidence_sets"][0]] if row["answerable"] else [])
        modes=list(contexts)
        for mode in modes[i%3:]+modes[:i%3]:
            context="\n".join(f"[S{j}] {t}" for j,t in enumerate(contexts[mode],1))
            prompt=f"Tài liệu:\n{context}\n\nCâu hỏi: {row['question']}"
            start=perf_counter()
            answer=client.chat(model,[dict(role="system",content=instruction),dict(role="user",content=prompt)],options)
            result["generation"].append(dict(id=row["question_id"],mode=mode,answer=answer,
                                             ms=1000*(perf_counter()-start),context=contexts[mode]))
    print(json.dumps(result,ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["--current-dev"]:
        current_dev()
    elif sys.argv[1:] == ["--current-dev","--retrieval-256"]:
        current_dev(retrieval_256_only=True)
    else:
        main()
