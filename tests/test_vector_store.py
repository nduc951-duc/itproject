import math
import tempfile
import unittest
from pathlib import Path

from rag_study.vector_store import StaleIndexError, VectorStore


class VectorStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "index.sqlite3"

    def metadata(self, fingerprint="fp-a", dimension=2):
        return {
            "fingerprint": fingerprint,
            "model_tag": "bge-m3:latest",
            "vector_dimension": dimension,
        }

    def record(self, chunk_id, vector, text=None):
        return {
            "chunk_id": chunk_id,
            "passage_id": "passage-" + chunk_id,
            "document_id": "doc-1",
            "text": text or chunk_id,
            "vector": vector,
            "metadata": {"source_ranges": [{"char_start": 0, "char_end": 3}]},
        }

    def test_persists_index_and_returns_exact_cosine_ranking_after_reopen(self):
        records = [
            self.record("chunk-b", [0, 1]),
            self.record("chunk-a", [1, 0]),
            self.record("chunk-c", [0.5, 0.5]),
        ]
        with VectorStore(self.db) as store:
            store.replace_index(self.metadata(), records)

        with VectorStore(self.db) as reopened:
            self.assertEqual(reopened.get_metadata(), self.metadata())
            results = reopened.search([1, 0], top_k=2)

        self.assertEqual([row["chunk_id"] for row in results], ["chunk-a", "chunk-c"])
        self.assertEqual([row["score"] for row in results], [1.0, 0.7071067811865475])
        self.assertEqual(results[0]["text"], "chunk-a")
        self.assertEqual(results[0]["metadata"]["source_ranges"][0]["char_start"], 0)

    def test_open_readonly_searches_valid_index_without_changing_file(self):
        metadata = self.metadata() | {
            "document_count": 1,
            "chunk_count": 1,
            "chunk_ids": ["stable"],
            "configuration": {"model_tag": "bge-m3:latest"},
        }
        with VectorStore(self.db) as store:
            store.replace_index(metadata, [self.record("stable", [1, 0])])
        before = self.db.read_bytes()

        with VectorStore.open_readonly(self.db) as store:
            self.assertEqual([row["chunk_id"] for row in store.search([1, 0], 1)], ["stable"])

        self.assertEqual(self.db.read_bytes(), before)

    def test_rejects_vector_dimension_mismatch_without_replacing_existing_index(self):
        with VectorStore(self.db) as store:
            store.replace_index(self.metadata(), [self.record("stable", [1, 0])])

            with self.assertRaisesRegex(ValueError, "dimension"):
                store.replace_index(
                    self.metadata("fp-b"), [self.record("bad", [1, 0, 0])], rebuild=True
                )
            with self.assertRaisesRegex(ValueError, "dimension"):
                store.search([1, 0, 0], top_k=1)

            self.assertEqual(store.get_metadata(), self.metadata())
            self.assertEqual([row["chunk_id"] for row in store.search([1, 0], 1)], ["stable"])

    def test_stale_fingerprint_requires_explicit_rebuild(self):
        with VectorStore(self.db) as store:
            store.replace_index(self.metadata(), [self.record("old", [1, 0])])

            with self.assertRaises(StaleIndexError):
                store.replace_index(self.metadata("fp-b"), [self.record("new", [0, 1])])

            self.assertEqual(store.get_metadata(), self.metadata())
            store.replace_index(self.metadata("fp-b"), [self.record("new", [0, 1])], rebuild=True)
            self.assertEqual(store.get_metadata(), self.metadata("fp-b"))
            self.assertEqual([row["chunk_id"] for row in store.search([0, 1], 10)], ["new"])

    def test_cosine_supports_extreme_finite_magnitudes_and_stable_ties(self):
        records = [
            self.record("chunk-d", [0, 1e-300]),
            self.record("chunk-c", [0, 1e308]),
            self.record("chunk-b", [1e-300, 0]),
            self.record("chunk-a", [1e308, 0]),
        ]
        with VectorStore(self.db) as store:
            store.replace_index(self.metadata(dimension=2), records)

            results = store.search([1e-300, 0], top_k=4)

        self.assertEqual([row["chunk_id"] for row in results], [
            "chunk-a", "chunk-b", "chunk-c", "chunk-d",
        ])
        self.assertEqual([row["score"] for row in results], [1.0, 1.0, 0.0, 0.0])
        self.assertTrue(all(math.isfinite(row["score"]) for row in results))

    def test_duplicate_or_zero_vectors_are_rejected_atomically(self):
        with VectorStore(self.db) as store:
            store.replace_index(self.metadata(), [self.record("stable", [1, 0])])

            with self.assertRaisesRegex(ValueError, "duplicate"):
                store.replace_index(self.metadata("fp-b"), [
                    self.record("dup", [1, 0]), self.record("dup", [0, 1]),
                ], rebuild=True)
            with self.assertRaisesRegex(ValueError, "zero"):
                store.replace_index(self.metadata("fp-b"), [self.record("zero", [0, 0])], rebuild=True)

            self.assertEqual(store.get_metadata(), self.metadata())
            self.assertEqual([row["chunk_id"] for row in store.search([1, 0], 1)], ["stable"])


if __name__ == "__main__":
    unittest.main()
