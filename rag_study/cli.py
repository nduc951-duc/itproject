from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path
from typing import Sequence

from .chunking import SENTENCE_PACKED_OVERLAP_POLICY, chunk_document
from .e5_chunking import chunk_document_e5
from .e5_tokenizer import TOKENIZER_REVISION, TOKENIZER_SHA256, load_e5_tokenizer
from .evaluation import validate_evaluation_file
from .ingest import load_document
from .retrieval import BM25Index
from .ollama_client import OllamaClient, OllamaModelError
from .rag_index import DEFAULT_MODEL_TAG, build_rag_index
from .rag_answer import answer_question
from .rag_retrieval import RAGRetriever
from .vector_store import VectorStore
from .retrieval_experiments import load_txt_corpus, run_bm25


def _configure_rag_ask_stdout() -> None:
    """Use UTF-8 for rag-ask output so Vietnamese works in Windows code pages."""
    stream = sys.stdout
    encoding = getattr(stream, "encoding", None)
    if not encoding or encoding.lower().replace("_", "-") in {"utf-8", "utf8"}:
        return
    reconfigure = getattr(stream, "reconfigure", None)
    if callable(reconfigure):
        reconfigure(encoding="utf-8", errors="backslashreplace")


def _write_json(path: str | None, value: object) -> None:
    rendered = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    if path:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
        print(f"Saved: {destination}")
    else:
        print(rendered, end="")


def _add_source_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("source", help="Source Markdown or UTF-8 TXT document")
    parser.add_argument("--language", default=None, help="Optional language tag, e.g. vi")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rag-study",
        description="Console experiments for studying RAG document preparation.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    inspect_parser = subparsers.add_parser("inspect", help="convert and inspect a source document")
    _add_source_arguments(inspect_parser)

    convert_parser = subparsers.add_parser("convert", help="write a normalized Document JSON file")
    _add_source_arguments(convert_parser)
    convert_parser.add_argument("--output", required=True, help="Output JSON path")

    chunk_parser = subparsers.add_parser("chunk", help="create baseline paragraph-aware chunks")
    _add_source_arguments(chunk_parser)
    chunk_parser.add_argument(
        "--strategy",
        choices=("paragraph_aware_window_v2", "structure_first_child_v1", "fixed_window_v1",
                 "sentence_packed_heuristic_v1"),
        default="paragraph_aware_window_v2",
    )
    chunk_parser.add_argument("--max-units", type=int, default=120)
    chunk_parser.add_argument("--overlap-units", type=int, default=0)
    chunk_parser.add_argument("--tokenizer-profile", choices=("whitespace", "e5"), default="whitespace")
    chunk_parser.add_argument(
        "--e5-strategy",
        choices=("fixed_window_e5_v1", "paragraph_aware_e5_v1",
                 "structure_first_child_e5_v1", "sentence_packed_heuristic_e5_v1"),
        default="paragraph_aware_e5_v1",
    )
    chunk_parser.add_argument("--max-tokens", type=int, default=None)
    chunk_parser.add_argument("--overlap-tokens", type=int, default=None)
    chunk_parser.add_argument("--tokenizer-asset", type=Path, default=None,
                              help="Verified pinned tokenizer.json (no model weights are loaded)")
    chunk_parser.add_argument("--output", help="Optional output JSON path")

    eval_parser = subparsers.add_parser("validate-eval", help="validate JSONL ground-truth questions")
    eval_parser.add_argument("evaluation_file", help="Evaluation questions in JSONL format")
    eval_parser.add_argument("--corpus", help="Optional corpus directory for evidence validation")
    eval_parser.add_argument("--require-reviewed", action="store_true",
                             help="Reject draft questions or missing review metadata")

    search_parser = subparsers.add_parser("search-bm25", help="search original TXT paragraphs")
    search_parser.add_argument("query")
    search_parser.add_argument("--corpus", required=True)
    search_parser.add_argument("--k", type=int, default=5)
    search_parser.add_argument("--output")

    run_parser = subparsers.add_parser("evaluate-bm25", help="run a reproducible source-aware BM25 evaluation")
    run_parser.add_argument("questions")
    run_parser.add_argument("--corpus", required=True)
    run_parser.add_argument("--output-dir", required=True)
    run_parser.add_argument("--split", choices=("dev", "test"), default="dev")
    run_parser.add_argument("--allow-draft", action="store_true")
    run_parser.add_argument("--k", type=int, default=5)
    run_parser.add_argument("--k1", type=float, default=1.2)
    run_parser.add_argument("--b", type=float, default=.75)
    run_parser.add_argument("--segmentation", choices=("paragraphs", "chunks"), default="paragraphs")
    run_parser.add_argument(
        "--chunk-strategy",
        choices=("paragraph_aware_window_v2", "structure_first_child_v1", "fixed_window_v1",
                 "sentence_packed_heuristic_v1"),
        default="paragraph_aware_window_v2",
    )
    run_parser.add_argument("--max-units", type=int, default=None)
    run_parser.add_argument("--overlap-units", type=int, default=None)

    index_parser = subparsers.add_parser("rag-index", help="build a local dense RAG index")
    index_parser.add_argument("--manifest", required=True, help="Explicit study manifest JSON path")
    index_parser.add_argument("--corpus-root", required=True, help="Root for manifest-local source paths")
    index_parser.add_argument("--db", required=True, help="SQLite index output path")
    index_parser.add_argument("--rebuild", action="store_true",
                              help="Explicitly replace a stale or existing index")
    index_parser.add_argument("--model", default=DEFAULT_MODEL_TAG, help="Ollama embedding model tag")
    index_parser.add_argument("--ollama-url", default="http://127.0.0.1:11434",
                              help="Local Ollama base URL")
    index_parser.add_argument("--timeout", type=float, default=120,
                              help="Ollama request timeout in seconds")
    index_parser.add_argument("--tokenizer-asset", type=Path, default=None,
                              help="Verified local E5 tokenizer.json; no weights are loaded")

    ask_parser = subparsers.add_parser("rag-ask", help="retrieve evidence and answer with source citations")
    ask_parser.add_argument("--db", required=True, help="Existing SQLite RAG index")
    ask_parser.add_argument("--question", required=True, help="Question to answer")
    ask_parser.add_argument("--top-k", type=int, default=5, help="Maximum retrieved chunks")
    ask_parser.add_argument("--retrieval", choices=("hybrid", "dense", "bm25"), default="hybrid")
    ask_parser.add_argument("--chat-model", default="qwen3:4b", help="Ollama chat model tag")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "validate-eval":
            errors = validate_evaluation_file(args.evaluation_file, args.corpus,
                                              require_reviewed=args.require_reviewed)
            if errors:
                print("\n".join(f"ERROR: {error}" for error in errors))
                return 1
            print(f"Evaluation file is structurally valid: {args.evaluation_file}")
            if not args.require_reviewed:
                print("Structural validation only; human review is not certified.")
            return 0

        if args.command == "search-bm25":
            passages, _ = load_txt_corpus(args.corpus)
            hits = BM25Index(passages).search(args.query, k=args.k)
            _write_json(args.output, {"query": args.query, "k": args.k,
                                      "hits": [hit.to_dict() for hit in hits]})
            return 0
        if args.command == "rag-ask":
            if not isinstance(args.question, str) or not args.question.strip():
                raise ValueError("--question must be a non-empty string")
            if type(args.top_k) is not int or args.top_k < 1:
                raise ValueError("--top-k must be a positive integer")
            if not isinstance(args.chat_model, str) or not args.chat_model.strip():
                raise ValueError("--chat-model must be a non-empty model tag")
            with VectorStore.open_readonly(args.db) as store:
                client = OllamaClient()
                installed_models = client.list_models()
                if args.chat_model not in installed_models:
                    raise OllamaModelError(
                        f"Ollama model {args.chat_model!r} is not installed; check `ollama list` "
                        f"or install the tag with `ollama pull {args.chat_model}`."
                    )
                retriever = RAGRetriever(client, store)
                result = answer_question(
                    retriever, client, args.question,
                    mode=args.retrieval, top_k=args.top_k, chat_model=args.chat_model,
                )
            _configure_rag_ask_stdout()
            print(f"Question: {result['question']}\n")
            print(f"Answer: {result['answer']}\n")
            validation = result["citation_validation"]
            status = validation["status"].upper().replace("_", " ")
            if validation["invalid_markers"]:
                status += "; invalid markers: " + ", ".join(validation["invalid_markers"])
            print(f"Citation ID membership: {status} (membership checks only; cited claim support is not automatically checked)")
            sources = result["source_map"]
            if sources:
                print("Sources:")
                for source in sources:
                    section = f" | section={source['section']}" if source["section"] else ""
                    ranges = json.dumps(source["source_ranges"], ensure_ascii=False, sort_keys=True)
                    print(
                        f"[{source['source_id']}] {source['title']}{section} | "
                        f"ranges={ranges} | rank={source['rank']} | score={source['score']}"
                    )
            return 0
        if args.command == "rag-index":
            tokenizer_asset = args.tokenizer_asset or (
                Path(__file__).resolve().parents[1]
                / "data" / "processed" / "multilingual-e5-base-tokenizer.json"
            )
            tokenizer = load_e5_tokenizer(tokenizer_asset)
            embedder = OllamaClient(base_url=args.ollama_url, timeout=args.timeout)
            summary = build_rag_index(
                args.manifest, args.corpus_root, args.db,
                embedder=embedder, tokenizer=tokenizer, model_tag=args.model,
                rebuild=args.rebuild,
            )
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return 0
        if args.command == "evaluate-bm25":
            if args.segmentation == "paragraphs" and (args.max_units is not None or args.overlap_units is not None):
                raise ValueError("--max-units/--overlap-units require --segmentation chunks")
            if args.segmentation == "paragraphs" and args.chunk_strategy != "paragraph_aware_window_v2":
                raise ValueError("--chunk-strategy requires --segmentation chunks")
            summary = run_bm25(args.questions, args.corpus, args.output_dir,
                               split=args.split, allow_draft=args.allow_draft,
                               k=args.k, k1=args.k1, b=args.b,
                               segmentation=args.segmentation,
                               chunk_strategy=args.chunk_strategy,
                               max_units=120 if args.max_units is None else args.max_units,
                               overlap_units=0 if args.overlap_units is None else args.overlap_units)
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return 0
        document = load_document(args.source, language=args.language)
        if args.command == "inspect":
            print(json.dumps(document.to_dict(), ensure_ascii=False, indent=2))
            return 0
        if args.command == "convert":
            _write_json(args.output, document.to_dict())
            return 0
        if args.command == "chunk":
            if args.tokenizer_profile == "e5":
                if args.max_tokens is None:
                    raise ValueError("--max-tokens is required with --tokenizer-profile e5")
                if (args.strategy != "paragraph_aware_window_v2"
                        or args.max_units != 120 or args.overlap_units != 0):
                    raise ValueError("Use --e5-strategy/--max-tokens/--overlap-tokens with E5 profile")
                asset_path = args.tokenizer_asset or (
                    Path(__file__).resolve().parents[1]
                    / "data" / "processed" / "multilingual-e5-base-tokenizer.json"
                )
                tokenizer = load_e5_tokenizer(asset_path)
                overlap_tokens = 0 if args.overlap_tokens is None else args.overlap_tokens
                chunks = chunk_document_e5(
                    document, tokenizer, args.max_tokens, overlap_tokens,
                    strategy=args.e5_strategy,
                )
                result = {
                    "document_id": document.document_id,
                    "source_name": document.source_name,
                    "tokenizer_profile": "multilingual-e5-base",
                    "strategy": args.e5_strategy,
                    "unit_definition": "full E5 passage encoding of passage prefix, chunk text, and special tokens",
                    "tokenizer": {"revision": TOKENIZER_REVISION, "sha256": TOKENIZER_SHA256},
                    "parameters": {"max_tokens": args.max_tokens,
                                   "overlap_tokens": overlap_tokens},
                    "chunks": [chunk.to_dict() for chunk in chunks],
                }
                if args.e5_strategy == "sentence_packed_heuristic_e5_v1":
                    result["overlap_policy"] = (
                        "Whole-sentence suffix reuse applies to paragraph/heading chunks; "
                        "fallback uses measured content-token overlap when a new source unit fits."
                    )
                _write_json(args.output, result)
                return 0
            if (args.max_tokens is not None or args.overlap_tokens is not None
                    or args.tokenizer_asset is not None
                    or args.e5_strategy != "paragraph_aware_e5_v1"):
                raise ValueError("E5 token options require --tokenizer-profile e5")
            chunks = chunk_document(
                document,
                max_units=args.max_units,
                overlap_units=args.overlap_units,
                strategy=args.strategy,
            )
            result = {
                "document_id": document.document_id,
                "source_name": document.source_name,
                "strategy": args.strategy,
                "unit_definition": "whitespace-delimited text unit, not a model tokenizer token",
                "parameters": {
                    "max_units": args.max_units,
                    "overlap_units": args.overlap_units,
                },
                "chunks": [chunk.to_dict() for chunk in chunks],
            }
            if args.strategy == "sentence_packed_heuristic_v1":
                result["overlap_policy"] = SENTENCE_PACKED_OVERLAP_POLICY
            _write_json(args.output, result)
            return 0
    except sqlite3.DatabaseError:
        parser.exit(
            2,
            "ERROR: SQLite index operation failed; verify --db is a valid writable SQLite file "
            "and close other processes using it.\n",
        )
    except (OSError, UnicodeError, ValueError, RuntimeError) as error:
        parser.exit(2, f"ERROR: {error}\n")

    return 0
