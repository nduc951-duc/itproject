#!/usr/bin/env python3
"""Build or reproduce the E5 structural-only chunk comparison."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from rag_study.e5_structural_report import (  # noqa: E402
    build_e5_structural_report,
    write_e5_structural_report,
)
from rag_study.e5_tokenizer import load_e5_tokenizer  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    default_asset = (
        REPO_ROOT / "data" / "processed" / "multilingual-e5-base-tokenizer.json"
    )
    default_output = Path(__file__).with_name("e5_chunk_structure_results.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True,
                        help="Explicit read-only study manifest path")
    parser.add_argument("--corpus-root", type=Path, required=True,
                        help="Explicit read-only root containing manifest-local source files")
    parser.add_argument("--tokenizer-asset", type=Path, default=default_asset,
                        help="Verified M31 tokenizer.json; the runner never downloads weights")
    parser.add_argument("--output", type=Path, default=default_output,
                        help="Frozen report path; existing files are protected from overwrite")
    parser.add_argument("--reproduce", action="store_true",
                        help="Write a .reproduced.json sidecar and compare against --output")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        tokenizer = load_e5_tokenizer(args.tokenizer_asset)
        report = build_e5_structural_report(
            args.manifest, args.corpus_root, tokenizer, runner_path=Path(__file__)
        )
        destination = write_e5_structural_report(
            report, args.output, reproduce=args.reproduce
        )
        print(json.dumps({
            "output": str(destination),
            "reproduced": args.reproduce,
            "rows": len(report["results"]),
            "analysis": report["analysis"],
            "retrieval_quality_evaluated": report["retrieval_quality_evaluated"],
            "gold_question_count": report["gold_question_count"],
        }, ensure_ascii=False, indent=2))
        return 0
    except (OSError, UnicodeError, ValueError, RuntimeError) as error:
        parser.exit(2, f"ERROR: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
