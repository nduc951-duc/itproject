import hashlib
import importlib.util
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from rag_study.e5_structural_report import (
    build_e5_structural_report,
    write_e5_structural_report,
)
from rag_study.e5_tokenizer import TOKENIZER_REVISION, TOKENIZER_SHA256


class FixtureTokenizer:
    truncation = None

    def encode(self, text, add_special_tokens=True):
        tokens = text.split()
        return SimpleNamespace(ids=list(range(len(tokens) + (2 if add_special_tokens else 0))))


class TabMergingTokenizer(FixtureTokenizer):
    def encode(self, text, add_special_tokens=True):
        count = len(text.split()) - text.count("unit216\tunit217")
        return SimpleNamespace(ids=list(range(count + (2 if add_special_tokens else 0))))


class E5StructuralReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.corpus = self.root / "corpus"
        self.corpus.mkdir()
        records = []
        for index in range(6):
            name = f"doc-{index}.md"
            source = self.corpus / name
            source.write_text(
                f"# Heading {index}\n\nAlpha beta gamma delta. Epsilon zeta eta theta.\n",
                encoding="utf-8",
            )
            records.append({
                "document_id": f"doc-{index}",
                "path": f"data/corpus/{name}",
                "corpus_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                "language": "en",
            })
        self.manifest = self.root / "rag-vietnamese-v2.json"
        self.manifest.write_text(json.dumps({
            "corpus_id": "rag-vietnamese-v2",
            "status": "study_corpus_not_eval",
            "counts": {"gold_questions": 0},
            "documents": records,
            "link_only_sources": [{"url": "https://example.invalid/"}],
        }), encoding="utf-8")
        self.tokenizer = FixtureTokenizer()

    def build(self):
        return build_e5_structural_report(self.manifest, self.corpus, self.tokenizer)

    def test_report_has_exact_16_setting_strategy_rows_and_structural_invariants(self):
        report = self.build()
        self.assertEqual(report["analysis"], "structural_only")
        self.assertEqual(report["gold_question_count"], 0)
        self.assertFalse(report["retrieval_quality_evaluated"])
        self.assertEqual(len(report["included_records"]), 6)
        self.assertEqual(report["excluded_link_only_source_count"], 1)
        self.assertEqual(len(report["results"]), 16)
        self.assertEqual(report["tokenizer"]["revision"], TOKENIZER_REVISION)
        self.assertEqual(report["tokenizer"]["sha256"], TOKENIZER_SHA256)
        self.assertEqual({row["max_tokens"] for row in report["results"]}, {256, 512})
        self.assertEqual({row["overlap_label"] for row in report["results"]}, {"0%", "15%"})
        self.assertEqual({row["strategy"] for row in report["results"]}, {
            "fixed_window_e5_v1", "paragraph_aware_e5_v1",
            "structure_first_child_e5_v1", "sentence_packed_heuristic_e5_v1",
        })
        self.assertEqual(report["method"]["overlap_tokens"], {"256": 38, "512": 77})
        for row in report["results"]:
            self.assertEqual(row["source_unit_coverage_ratio"], 1.0)
            self.assertEqual(row["missing_source_unit_count"], 0)
            self.assertEqual(row["invalid_source_span_count"], 0)
            self.assertEqual(row["provenance_verified_chunk_count"], row["chunk_count"])
            self.assertLessEqual(row["passage_token_max"], row["max_tokens"])

    def test_reproduction_writes_sidecar_compares_frozen_and_preserves_frozen_bytes(self):
        report = self.build()
        frozen = self.root / "frozen.json"
        write_e5_structural_report(report, frozen)
        frozen_bytes = frozen.read_bytes()
        reproduced = write_e5_structural_report(report, frozen, reproduce=True)
        self.assertEqual(reproduced, self.root / "frozen.reproduced.json")
        self.assertEqual(json.loads(reproduced.read_text(encoding="utf-8")), report)
        self.assertEqual(frozen.read_bytes(), frozen_bytes)
        with self.assertRaisesRegex(FileExistsError, "frozen report already exists"):
            write_e5_structural_report(report, frozen)

    def test_reproduction_retains_sidecar_and_reports_mismatch(self):
        frozen = self.root / "frozen.json"
        frozen.write_text('{"different": true}\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "differs from frozen"):
            write_e5_structural_report(self.build(), frozen, reproduce=True)
        self.assertTrue((self.root / "frozen.reproduced.json").is_file())

    def test_standalone_runner_reports_missing_optional_tokenizer_cleanly(self):
        runner_path = (Path(__file__).resolve().parents[1]
                       / "report" / "experiments" / "e5-chunk-structure-v1"
                       / "run_e5_chunk_structure.py")
        spec = importlib.util.spec_from_file_location("e5_report_runner_test", runner_path)
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        captured = StringIO()
        with patch.object(runner, "load_e5_tokenizer",
                          side_effect=RuntimeError('Install the optional tokenizer dependency')):
            with redirect_stderr(captured), self.assertRaises(SystemExit) as error:
                runner.main(["--manifest", "manifest.json", "--corpus-root", "corpus"])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("Install the optional tokenizer dependency", captured.getvalue())
        self.assertNotIn("Traceback", captured.getvalue())

    def test_rejects_nonzero_gold_count_and_wrong_manifest_document_count(self):
        data = json.loads(self.manifest.read_text(encoding="utf-8"))
        data["counts"]["gold_questions"] = 1
        self.manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "zero gold questions"):
            self.build()
        data["counts"]["gold_questions"] = 0
        data["documents"] = data["documents"][:-1]
        self.manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "exactly six manifest-local"):
            self.build()

    def test_rejects_manifest_hash_mismatch(self):
        source = self.corpus / "doc-0.md"
        source.write_text("changed content", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self.build()

    def test_pairwise_overlap_counts_jointly_encoded_source_text_with_original_separator(self):
        manifest_data = json.loads(self.manifest.read_text(encoding="utf-8"))
        units = [f"unit{index:03}" for index in range(260)]
        body = " ".join(units[:216]) + " unit216\tunit217 " + " ".join(units[218:])
        for index, record in enumerate(manifest_data["documents"]):
            source = self.corpus / f"doc-{index}.md"
            source.write_text(f"# Heading {index}\n\n{body}\n", encoding="utf-8")
            record["corpus_sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
        self.manifest.write_text(json.dumps(manifest_data), encoding="utf-8")

        report = build_e5_structural_report(
            self.manifest, self.corpus, TabMergingTokenizer()
        )
        row = next(row for row in report["results"]
                   if row["strategy"] == "fixed_window_e5_v1"
                   and row["max_tokens"] == 256 and row["overlap_label"] == "15%")
        self.assertEqual(row["pairwise_overlap_source_unit_count"], 6 * 39)
        self.assertEqual(row["pairwise_overlap_content_token_count"], 6 * 38)


if __name__ == "__main__":
    unittest.main()
