from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .chunking import chunk_document
from .evaluation import validate_evaluation_file
from .ingest import load_document
from .retrieval import BM25Index
from .retrieval_experiments import load_txt_corpus, run_bm25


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
    chunk_parser.add_argument("--max-units", type=int, default=120)
    chunk_parser.add_argument("--overlap-units", type=int, default=0)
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
    run_parser.add_argument("--max-units", type=int, default=None)
    run_parser.add_argument("--overlap-units", type=int, default=None)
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
        if args.command == "evaluate-bm25":
            if args.segmentation == "paragraphs" and (args.max_units is not None or args.overlap_units is not None):
                raise ValueError("--max-units/--overlap-units require --segmentation chunks")
            summary = run_bm25(args.questions, args.corpus, args.output_dir,
                               split=args.split, allow_draft=args.allow_draft,
                               k=args.k, k1=args.k1, b=args.b,
                               segmentation=args.segmentation,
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
            chunks = chunk_document(
                document,
                max_units=args.max_units,
                overlap_units=args.overlap_units,
            )
            result = {
                "document_id": document.document_id,
                "source_name": document.source_name,
                "strategy": "paragraph_aware_window_v2",
                "unit_definition": "whitespace-delimited text unit, not a model tokenizer token",
                "parameters": {
                    "max_units": args.max_units,
                    "overlap_units": args.overlap_units,
                },
                "chunks": [chunk.to_dict() for chunk in chunks],
            }
            _write_json(args.output, result)
            return 0
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(2, f"ERROR: {error}\n")

    return 0