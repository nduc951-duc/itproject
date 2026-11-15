import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


class RetrievalRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if importlib.util.find_spec("rag_study.retrieval_experiments") is None:
            raise AssertionError("Reproducible BM25 runner is not implemented")
        from rag_study.retrieval_experiments import run_bm25
        cls.run_bm25 = staticmethod(run_bm25)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.corpus = self.root / "corpus"
        self.corpus.mkdir()
        self.text = "Dữ liệu huấn luyện.\n"
        raw = self.text.encode("utf-8")
        (self.corpus / "source.txt").write_bytes(raw)
        self.questions = self.root / "questions.jsonl"
        self.row = dict(
            schema_version=2, question_id="q1", question="Dữ liệu huấn luyện?",
            question_type="direct", group_id="g1", split="dev", answerable=True,
            reference_answer="Dữ liệu huấn luyện.",
            review=dict(status="draft", reviewer=None, reviewed_at=None),
            evidence_sets=[[dict(source_sha256=hashlib.sha256(raw).hexdigest(),
                                 char_start=0, char_end=len(self.text)-1,
                                 quote=self.text.strip())]],
        )
        self.save()

    def save(self):
        self.questions.write_text(json.dumps(self.row, ensure_ascii=False), encoding="utf-8")

    def run_at(self, name="run", **kwargs):
        return self.run_bm25(self.questions, self.corpus, self.root / name, **kwargs)

    def test_default_rejects_drafts_before_creating_outputs(self):
        with self.assertRaisesRegex(ValueError, "review"):
            self.run_at()
        self.assertFalse((self.root / "run").exists())

    def test_explicit_dev_preview_saves_reproducible_artifacts(self):
        summary = self.run_at(allow_draft=True, k=1)
        self.assertEqual(summary["mode"], "draft_dev_preview")
        self.assertFalse(summary["benchmark_ready"])
        self.assertEqual(summary["metrics"]["evidence_recall"], 1)
        self.assertEqual(summary["questions_evaluated"], 1)
        self.assertTrue((self.root / "run/manifest.json").is_file())
        predictions = (self.root / "run/predictions.jsonl").read_text(encoding="utf-8")
        self.assertIn("source_sha256", predictions)
        self.assertIn("char_start", predictions)

    def test_preview_never_runs_test_split(self):
        self.row["split"] = "test"
        self.save()
        with self.assertRaisesRegex(ValueError, "test"):
            self.run_at(split="test", allow_draft=True)

    def test_formal_run_accepts_reviewed_synthetic_fixture(self):
        self.row["review"] = dict(status="approved", reviewer="synthetic-test-fixture",
                                  reviewed_at="2026-11-15")
        self.save()
        summary = self.run_at()
        self.assertEqual(summary["mode"], "reviewed_evaluation")
        self.assertTrue(summary["gates"]["review_gate_passed"])
        self.assertTrue(summary["gates"]["data_integrity_passed"])
        self.assertFalse(summary["benchmark_ready"])
        self.assertFalse(summary["gates"]["protocol_passed"])

    def test_reviewed_unanswerable_only_run_cannot_certify_retrieval_benchmark(self):
        self.row.update(answerable=False, reference_answer=None, evidence_sets=[])
        self.row["review"] = dict(status="approved", reviewer="synthetic-only",
                                  reviewed_at="2026-11-15")
        self.save()
        summary = self.run_at()
        self.assertFalse(summary["benchmark_ready"])
        self.assertFalse(summary["gates"]["retrieval_samples_present"])

    def test_run_has_versioned_code_snapshot_and_environment(self):
        self.run_at(allow_draft=True)
        run = self.root / "run"
        manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        self.assertRegex(manifest["code_sha256"], r"^[0-9a-f]{64}$")
        self.assertIn("git_commit", manifest)
        self.assertIn("git_dirty", manifest)
        self.assertIn("installed_versions", manifest)
        files = manifest["code_file_sha256"]
        self.assertIn("rag_study/retrieval.py", files)
        for name, checksum in files.items():
            snapshot = run / "code" / name
            self.assertEqual(hashlib.sha256(snapshot.read_bytes()).hexdigest(), checksum)

    def test_existing_run_is_not_overwritten(self):
        self.run_at(allow_draft=True)
        with self.assertRaises(ValueError):
            self.run_at(allow_draft=True)

    def test_empty_selected_split_is_rejected(self):
        self.row["split"] = "test"
        self.save()
        with self.assertRaises(ValueError):
            self.run_at(allow_draft=True)

    def test_unanswerable_metrics_are_not_scored_as_perfect(self):
        self.row.update(answerable=False, reference_answer=None, evidence_sets=[])
        self.save()
        summary = self.run_at(allow_draft=True)
        self.assertEqual(summary["answerable_count"], 0)
        self.assertIsNone(summary["metrics"]["evidence_recall"])

    def test_mixed_format_corpus_is_rejected(self):
        (self.corpus / "other.md").write_text("# Nội dung", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.run_at(allow_draft=True)

    def test_invalid_labels_are_rejected_even_in_preview(self):
        self.row["evidence_sets"][0][0]["char_start"] = 3
        self.save()
        with self.assertRaises(ValueError):
            self.run_at(allow_draft=True)


if __name__ == "__main__":
    unittest.main()