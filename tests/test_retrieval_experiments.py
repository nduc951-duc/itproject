import hashlib
import inspect
import json
import tempfile
import unittest
from pathlib import Path

from rag_study.retrieval_experiments import run_bm25


class ChunkBM25RunnerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.corpus = self.root / "corpus"
        self.corpus.mkdir()
        self.text = "Alpha beta facts here.\n\nGamma delta other."
        self.raw = self.text.encode("utf-8")
        (self.corpus / "source.txt").write_bytes(self.raw)
        self.questions = self.root / "questions.jsonl"
        self.row = {
            "schema_version": 2, "question_id": "q-chunk", "question": "facts?",
            "question_type": "direct", "group_id": "g-chunk", "split": "dev",
            "answerable": True, "reference_answer": "facts here.",
            "review": {"status": "draft", "reviewer": None, "reviewed_at": None},
            "evidence_sets": [[{
                "source_sha256": hashlib.sha256(self.raw).hexdigest(),
                "char_start": 11, "char_end": 22, "quote": "facts here.",
            }]],
        }
        self.save_questions()

    def save_questions(self):
        self.questions.write_text(json.dumps(self.row, ensure_ascii=False), encoding="utf-8")

    def run_chunks(self, name, **kwargs):
        self.assertIn("segmentation", inspect.signature(run_bm25).parameters,
                      "run_bm25 chunk segmentation is not implemented")
        try:
            return run_bm25(self.questions, self.corpus, self.root / name,
                            segmentation="chunks", allow_draft=True, k=1, **kwargs)
        except TypeError as error:
            self.fail(f"chunk runner API is incomplete: {error}")

    def test_dev_chunk_preview_uses_chunk_passages_and_versions_manifest(self):
        summary = self.run_chunks("chunk-run", max_units=2, overlap_units=0)
        manifest = json.loads((self.root / "chunk-run/manifest.json").read_text(encoding="utf-8"))
        prediction = json.loads((self.root / "chunk-run/predictions.jsonl").read_text(encoding="utf-8").strip())
        self.assertEqual(summary["mode"], "draft_dev_preview")
        self.assertFalse(summary["benchmark_ready"])
        self.assertEqual(summary["metrics"]["evidence_recall"], 1.0)
        self.assertEqual(manifest["experiment"], "bm25_chunks_v1")
        self.assertEqual(manifest["metric_version"], "source_range_coverage_v2")
        self.assertEqual(manifest["source_map_version"], "block_source_map_v1")
        self.assertEqual(manifest["coordinate_scheme"], "decoded_text_codepoint_v1")
        self.assertEqual(manifest["chunking"]["max_units"], 2)
        self.assertIn("source_ranges", prediction["hits"][0]["passage"])
        self.assertIn("rag_study/chunk_passages.py", manifest["code_file_sha256"])
        self.assertIn("rag_study/source_mapping.py", manifest["code_file_sha256"])

    def test_chunk_size_changes_index_but_not_source_gold(self):
        small = self.run_chunks("small", max_units=1, overlap_units=0)
        large = self.run_chunks("large", max_units=3, overlap_units=0)
        small_manifest = json.loads((self.root / "small/manifest.json").read_text(encoding="utf-8"))
        large_manifest = json.loads((self.root / "large/manifest.json").read_text(encoding="utf-8"))
        self.assertNotEqual(small_manifest["passage_count"], large_manifest["passage_count"])
        small_q = json.loads((self.root / "small/questions.jsonl").read_text(encoding="utf-8"))
        large_q = json.loads((self.root / "large/questions.jsonl").read_text(encoding="utf-8"))
        self.assertEqual(small_q["evidence_sets"], large_q["evidence_sets"])
        self.assertEqual(small["metrics"]["evidence_recall"], large["metrics"]["evidence_recall"])

    def test_chunk_replay_preserves_rankings_and_metrics(self):
        self.run_chunks("replay-a", max_units=2, overlap_units=1)
        self.run_chunks("replay-b", max_units=2, overlap_units=1)
        rows = []
        for name in ("replay-a", "replay-b"):
            row = json.loads((self.root / name / "predictions.jsonl").read_text(
                encoding="utf-8").strip())
            rows.append(row)
        self.assertEqual(rows[0]["metrics"], rows[1]["metrics"])
        self.assertEqual(rows[0]["hits"], rows[1]["hits"])

    def test_invalid_source_checksum_stops_before_output_creation(self):
        self.row["evidence_sets"][0][0]["source_sha256"] = "0" * 64
        self.save_questions()
        output = self.root / "invalid-run"
        with self.assertRaisesRegex(ValueError, "Invalid labels|checksum"):
            self.run_chunks("invalid-run", max_units=2, overlap_units=0)
        self.assertFalse(output.exists())

    def test_test_split_draft_is_still_rejected_for_chunk_mode(self):
        self.row["split"] = "test"
        self.save_questions()
        with self.assertRaisesRegex(ValueError, "test"):
            self.run_chunks("test-run", split="test", max_units=2, overlap_units=0)
        self.assertFalse((self.root / "test-run").exists())


if __name__ == "__main__":
    unittest.main()
