import hashlib
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path

from rag_study.cli import build_parser, main


class EvaluateBM25CLITests(unittest.TestCase):
    def parse(self, arguments):
        parser = build_parser()
        try:
            return parser.parse_args(arguments)
        except SystemExit as error:
            self.fail(f"CLI does not accept the requested evaluate-bm25 arguments (exit {error.code})")

    def test_paragraph_segmentation_remains_default(self):
        args = self.parse(["evaluate-bm25", "q.jsonl", "--corpus", "data",
                           "--output-dir", "run"])
        self.assertEqual(args.segmentation, "paragraphs")
        self.assertIsNone(args.max_units)
        self.assertIsNone(args.overlap_units)

    def test_chunk_evaluate_command_runs_end_to_end(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus = root / "corpus"
            corpus.mkdir()
            source = "Alpha beta facts here.\n\nGamma delta other."
            raw = source.encode("utf-8")
            (corpus / "source.txt").write_bytes(raw)
            row = {
                "schema_version": 2, "question_id": "q-cli", "question": "facts?",
                "question_type": "direct", "group_id": "g-cli", "split": "dev",
                "answerable": True, "reference_answer": "facts here.",
                "review": {"status": "draft", "reviewer": None, "reviewed_at": None},
                "evidence_sets": [[{
                    "source_sha256": hashlib.sha256(raw).hexdigest(),
                    "char_start": 11, "char_end": 22, "quote": "facts here.",
                }]],
            }
            questions = root / "questions.jsonl"
            questions.write_text(json.dumps(row, ensure_ascii=False), encoding="utf-8")
            output = root / "run"
            captured = StringIO()
            with redirect_stdout(captured):
                code = main(["evaluate-bm25", str(questions), "--corpus", str(corpus),
                             "--output-dir", str(output), "--allow-draft",
                             "--segmentation", "chunks", "--max-units", "2"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(captured.getvalue())["segmentation"], "chunks")
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["experiment"], "bm25_chunks_v1")

    def test_paragraph_mode_rejects_chunk_only_parameters(self):
        captured = StringIO()
        with redirect_stderr(captured), self.assertRaises(SystemExit) as error:
            main(["evaluate-bm25", "q.jsonl", "--corpus", "data",
                  "--output-dir", "run", "--max-units", "80"])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("require --segmentation chunks", captured.getvalue())

    def test_chunk_segmentation_accepts_chunk_parameters(self):
        args = self.parse(["evaluate-bm25", "q.jsonl", "--corpus", "data",
                           "--output-dir", "run", "--segmentation", "chunks",
                           "--max-units", "80", "--overlap-units", "12"])
        self.assertEqual(args.segmentation, "chunks")
        self.assertEqual(args.max_units, 80)
        self.assertEqual(args.overlap_units, 12)


if __name__ == "__main__":
    unittest.main()
