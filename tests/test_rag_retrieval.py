from __future__ import annotations

import unittest

from rag_study.rag_retrieval import RAGRetriever


class FakeEmbedder:
    digest = "a" * 64

    def model_digest(self, model):
        return self.digest

    def __init__(self, vector=(0.0, 1.0)):
        self.vector = list(vector)
        self.calls = []

    def embed(self, model, texts):
        self.calls.append((model, tuple(texts)))
        return [self.vector for _ in texts]


class FakeStore:
    def __init__(self, records, dense_order=(), duplicate_dense=False):
        self.records = {record["chunk_id"]: record for record in records}
        self.dense_order = list(dense_order)
        self.duplicate_dense = duplicate_dense
        self.search_calls = []
        self.inventory_reads = 0
        self.model_tag = "bge-m3:test"

    def get_metadata(self):
        return {"vector_dimension": 2, "model_tag": self.model_tag,
                "model_digest": "a" * 64, "fingerprint": "fixture"} if self.records else None

    def text_inventory(self):
        self.inventory_reads += 1
        return list(self.records.values())

    def chunk_count(self):
        return len(self.records)

    def search(self, query_vector, top_k=5):
        self.search_calls.append((list(query_vector), top_k))
        if query_vector == [1.0, 0.0]:
            ordered = [self.records[key] for key in sorted(self.records)]
            return ordered[:top_k]
        ordered = [self.records[key] for key in self.dense_order]
        if self.duplicate_dense and ordered:
            ordered.insert(1, ordered[0])
        return ordered[:top_k]


def record(chunk_id, text, source="doc.md"):
    return {
        "chunk_id": chunk_id,
        "passage_id": "p-" + chunk_id,
        "document_id": "d-" + chunk_id,
        "text": text,
        "metadata": {
            "source_name": source,
            "source_ranges": [{"start": len(chunk_id), "end": len(chunk_id) + len(text)}],
            "heading_paths": [["Heading"]],
        },
        "score": 1.0,
    }


class RagRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            record("chunk-a", "alpha beta"),
            record("chunk-b", "beta gamma"),
            record("chunk-c", "gamma delta"),
        ]

    def retriever(self, *, dense_order=("chunk-c", "chunk-a"), duplicate_dense=False):
        embedder = FakeEmbedder()
        store = FakeStore(self.records, dense_order, duplicate_dense)
        return RAGRetriever(embedder, store, model_tag="bge-m3:test"), embedder

    def test_explicit_model_tag_mismatch_is_rejected_before_embedding_or_search(self):
        embedder = FakeEmbedder()
        store = FakeStore(self.records, ("chunk-c",))

        with self.assertRaisesRegex(ValueError, "model_tag.*does not match"):
            RAGRetriever(embedder, store, model_tag="other-model:latest")

        self.assertEqual(embedder.calls, [])
        self.assertEqual(store.search_calls, [])

    def test_omitted_model_tag_uses_the_index_stored_tag(self):
        embedder = FakeEmbedder()
        store = FakeStore(self.records, ("chunk-c",))
        store.model_tag = "bge-m3:stored"
        retriever = RAGRetriever(embedder, store)

        retriever.retrieve("question", mode="dense", top_k=1)

        self.assertEqual(embedder.calls, [("bge-m3:stored", ("question",))])

    def test_dense_returns_cosine_ranked_chunks_and_provenance(self):
        retriever, embedder = self.retriever()
        hits = retriever.retrieve("question", mode="dense", top_k=2)

        self.assertEqual([hit["chunk_id"] for hit in hits], ["chunk-c", "chunk-a"])
        self.assertEqual(embedder.calls, [("bge-m3:test", ("question",))])
        self.assertEqual(hits[0]["source_ranges"], self.records[2]["metadata"]["source_ranges"])
        self.assertEqual(hits[0]["heading_paths"], [["Heading"]])
        self.assertEqual(hits[0]["score"], 1.0)
        self.assertEqual(hits[0]["retrieval_mode"], "dense")

    def test_bm25_uses_existing_index_and_preserves_source_metadata(self):
        retriever, embedder = self.retriever()
        hits = retriever.retrieve("alpha", mode="bm25", top_k=5)

        self.assertEqual([hit["chunk_id"] for hit in hits], ["chunk-a"])
        self.assertEqual(embedder.calls, [])
        self.assertEqual(hits[0]["source_name"], "doc.md")
        self.assertEqual(hits[0]["source_ranges"], self.records[0]["metadata"]["source_ranges"])
        self.assertGreater(hits[0]["score"], 0)

    def test_bm25_reuses_inventory_without_cosine_scan(self):
        retriever, _ = self.retriever()
        retriever.retrieve("alpha", mode="bm25")
        retriever.retrieve("beta", mode="bm25")
        self.assertEqual(retriever.vector_store.search_calls, [])
        self.assertEqual(retriever.vector_store.inventory_reads, 1)

    def test_digest_change_blocks_dense_before_embedding(self):
        retriever, client = self.retriever()
        client.digest = "b" * 64
        with self.assertRaisesRegex(ValueError, "digest"):
            retriever.retrieve("alpha", mode="dense")
        self.assertEqual(client.calls, [])

    def test_model_switch_during_query_skips_vector_search(self):
        class ChangingModel(FakeEmbedder):
            def embed(self, model, texts):
                self.digest = "b" * 64
                return super().embed(model, texts)

        store = FakeStore(self.records, ("chunk-a",))
        retriever = RAGRetriever(ChangingModel(), store)
        with self.assertRaisesRegex(ValueError, "digest changed"):
            retriever.retrieve("alpha", mode="dense")
        self.assertEqual(store.search_calls, [])

    def test_hybrid_rrf_fuses_union_with_k_60_and_deduplicates_shared_candidate(self):
        retriever, _embedder = self.retriever()
        hits = retriever.retrieve("beta", mode="hybrid", top_k=3)

        self.assertEqual([hit["chunk_id"] for hit in hits], ["chunk-a", "chunk-c", "chunk-b"])
        # BM25 ranks a,b; dense ranks c,a. Shared a receives both contributions.
        self.assertAlmostEqual(hits[0]["score"], 1 / 61 + 1 / 62)
        self.assertAlmostEqual(hits[1]["score"], 1 / 61)
        self.assertAlmostEqual(hits[2]["score"], 1 / 62)
        self.assertEqual(hits[0]["dense_rank"], 2)
        self.assertEqual(hits[0]["bm25_rank"], 1)
        self.assertEqual(hits[0]["text"], self.records[0]["text"])
        bm25_score = retriever.retrieve("beta", mode="bm25", top_k=3)[0]["score"]
        self.assertEqual(hits[0]["bm25_score"], bm25_score)
        self.assertEqual(hits[0]["dense_score"], 1.0)

    def test_rrf_equal_scores_use_chunk_id_tie_break(self):
        records = [record("chunk-a", "alpha"), record("chunk-z", "omega")]
        embedder = FakeEmbedder()
        retriever = RAGRetriever(
            embedder, FakeStore(records, ("chunk-z",)), model_tag="bge-m3:test"
        )

        hits = retriever.retrieve("alpha", mode="hybrid", top_k=2)

        self.assertEqual([hit["chunk_id"] for hit in hits], ["chunk-a", "chunk-z"])
        self.assertEqual(hits[0]["score"], hits[1]["score"])

    def test_duplicate_dense_candidates_are_emitted_once(self):
        retriever, _embedder = self.retriever(duplicate_dense=True)
        hits = retriever.retrieve("question", mode="dense", top_k=5)

        self.assertEqual(len(hits), 2)
        self.assertEqual([hit["chunk_id"] for hit in hits], ["chunk-c", "chunk-a"])

    def test_hybrid_keeps_candidates_missing_from_other_ranked_list(self):
        retriever, _embedder = self.retriever(dense_order=("chunk-c",))
        hits = retriever.retrieve("alpha", mode="hybrid", top_k=5)

        self.assertEqual({hit["chunk_id"] for hit in hits}, {"chunk-a", "chunk-c"})
        self.assertIsNone(next(hit for hit in hits if hit["chunk_id"] == "chunk-a")["dense_rank"])
        self.assertIsNone(next(hit for hit in hits if hit["chunk_id"] == "chunk-c")["bm25_rank"])

    def test_top_k_boundaries_and_invalid_modes(self):
        retriever, _embedder = self.retriever()
        self.assertEqual(len(retriever.retrieve("beta", mode="hybrid", top_k=99)), 3)
        for top_k in (0, -1, True, 1.5):
            with self.subTest(top_k=top_k), self.assertRaises(ValueError):
                retriever.retrieve("beta", mode="bm25", top_k=top_k)
        with self.assertRaisesRegex(ValueError, "mode"):
            retriever.retrieve("beta", mode="unknown", top_k=1)
        with self.assertRaisesRegex(ValueError, "question"):
            retriever.retrieve(" ", mode="dense", top_k=1)


if __name__ == "__main__":
    unittest.main()
