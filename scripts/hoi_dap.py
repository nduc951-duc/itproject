"""Console hỏi đáp trên chính sách mẫu hoặc một tài liệu Markdown/TXT."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rag_study.ollama_client import OllamaClient, OllamaClientError
from rag_study.rag_answer import answer_question
from rag_study.rag_index import build_rag_index
from rag_study.rag_retrieval import RAGRetriever
from rag_study.vector_store import VectorStore


def prepare_index(source, client):
    digest = client.model_digest("bge-m3:latest")
    cache = ROOT / "data/processed/console" / digest
    cache.mkdir(parents=True, exist_ok=True)
    if source is None:
        corpus = ROOT / "data/corpus-examples/cua-hang-gia-dinh-v2"
        policy_digest = hashlib.sha256((corpus / "manifest.json").read_bytes()).hexdigest()
        database = cache / f"store-policy-v2-{policy_digest}.sqlite"
        build_rag_index(corpus / "manifest.json", corpus, database, embedder=client,
                        expected_model_digest=digest)
        return database, "chinh-sach-mua-hang.md"

    if not source.exists():
        raise ValueError(f"Không tìm thấy tài liệu: {source}")
    source = source.resolve(strict=True)
    if not source.is_file() or source.suffix.lower() not in (".md", ".markdown", ".txt"):
        raise ValueError("Hãy chọn một file Markdown hoặc TXT.")
    checksum = hashlib.sha256(source.read_bytes()).hexdigest()
    cache_key = hashlib.sha256((source.name + checksum).encode()).hexdigest()
    database = cache / f"console-{cache_key}.sqlite"
    record = dict(document_id="input", path=source.name, language="vi", corpus_sha256=checksum)
    manifest = dict(corpus_id="console-file", status="study_corpus_not_eval",
                    counts={"gold_questions": 0}, documents=[record])
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        build_rag_index(path, source.parent, database, embedder=client, expected_model_digest=digest)
    return database, source.name


def choose_chat_model(models, requested):
    if requested:
        return requested
    if "qwen3-vl:8b-instruct" in models:
        return "qwen3-vl:8b-instruct"
    return "qwen3:4b"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path, nargs="?")
    parser.add_argument("--chat-model", help="Tên model sinh đã cài trong Ollama")
    args = parser.parse_args()
    client = OllamaClient()
    models = client.list_models()
    chat_model = choose_chat_model(models, args.chat_model)
    missing = {"bge-m3:latest", chat_model} - set(models)
    if missing:
        raise ValueError("Ollama thiếu model: " + ", ".join(sorted(missing)))
    database, title = prepare_index(args.document, client)
    print(f"Tài liệu: {title}\nModel trả lời: {chat_model}\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.", flush=True)
    with VectorStore.open_readonly(database) as store:
        retriever = RAGRetriever(client, store)
        sources = {}
        while True:
            try:
                question = input("\nBạn hỏi: ").strip()
            except EOFError:
                break
            if question.lower() in ("/thoat", "/thoát"):
                break
            if not question:
                continue
            command, *parts = question.split()
            if command.lower() in ("/nguon", "/nguồn"):
                label = parts[0].strip("[]").upper() if len(parts) == 1 else ""
                source = sources.get(label)
                if source is None:
                    print("Nguồn của lượt gần nhất:", ", ".join(sources) or "chưa có")
                else:
                    print(f"[{label}] {source['title']} — {source['section']}")
                    print(f"Chunk {source['chunk_id']} | hạng {source['rank']}")
                    for span in source["source_ranges"]:
                        print(f"Ký tự [{span['char_start']}, {span['char_end']})")
                    print(source["text"])
                continue
            sources = {}
            print("Đang tra tài liệu và chờ Ollama…", flush=True)
            try:
                result = answer_question(retriever, client, question, chat_model=chat_model,
                                         on_text=lambda text: print(text, end="", flush=True))
            except OllamaClientError as error:
                print(f"\nLượt trả lời chưa hoàn tất: {error}", file=sys.stderr)
                continue
            if result["source_map"]:
                print()
            else:
                print(result["answer"])
            sources = {source["source_id"]: source for source in result["source_map"]}
            citation = result["citation_validation"]
            if citation["status"] == "no_citations":
                print("Phản hồi không kèm trích dẫn.")
            for source in result["source_map"]:
                if source["source_id"] in citation["cited_source_ids"]:
                    print(f"[{source['source_id']}] {source['title']} — {source['section']}")
            if citation["invalid_markers"]:
                print("Trích dẫn không khớp đoạn truy xuất:", ", ".join(citation["invalid_markers"]))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
    except (OSError, ValueError, RuntimeError, sqlite3.Error) as error:
        sys.exit(f"Không thể mở phiên hỏi đáp: {error}")
