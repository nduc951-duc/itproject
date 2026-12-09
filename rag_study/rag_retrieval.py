"""Dense, BM25, and reciprocal-rank-fusion retrieval over one chunk inventory."""
from __future__ import annotations

import math
from typing import Any

from .retrieval import BM25Index


RRF_K = 60
_VALID_MODES = {"dense", "bm25", "hybrid"}


class _ChunkPassage:
    """Minimal BM25 passage adapter linked to a stored chunk ID."""

    __slots__ = ("passage_id", "text")

    def __init__(self, chunk_id: str, text: str):
        self.passage_id = chunk_id
        self.text = text


class RAGRetriever:
    """Retrieve indexed chunks with dense cosine, BM25, or RRF hybrid ranking.

    ``embedder`` must implement ``embed(model, texts)`` and ``vector_store`` must
    provide the ``VectorStore`` read/search interface. The lexical index is
    built lazily from stored text and reused while the fingerprint matches.
    """

    def __init__(self, embedder: Any, vector_store: Any, model_tag: str | None = None):
        self.embedder = embedder
        self.vector_store = vector_store
        self._lexical_index = None
        self._lexical_fingerprint = None
        self._lexical_records = {}
        metadata = vector_store.get_metadata()
        stored_model_tag = (metadata or {}).get("model_tag")
        if not isinstance(stored_model_tag, str) or not stored_model_tag.strip():
            raise ValueError("vector index metadata must contain a non-empty model_tag")
        if model_tag is None:
            self.model_tag = stored_model_tag
        else:
            if not isinstance(model_tag, str) or not model_tag.strip():
                raise ValueError("model_tag must be a non-empty string")
            if model_tag != stored_model_tag:
                raise ValueError(
                    f"model_tag {model_tag!r} does not match vector index model_tag "
                    f"{stored_model_tag!r}"
                )
            self.model_tag = model_tag

    def retrieve(self, question: str, mode: str = "hybrid", top_k: int = 5) -> list[dict[str, Any]]:
        """Return ranked chunks with stable chunk IDs and complete source metadata."""
        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be a non-empty string")
        if mode not in _VALID_MODES:
            raise ValueError("mode must be one of: dense, bm25, hybrid")
        if type(top_k) is not int or top_k < 1:
            raise ValueError("top_k must be a positive integer")

        dense_hits: list[dict[str, Any]] = []
        bm25_hits: list[dict[str, Any]] = []
        if mode in ("dense", "hybrid"):
            expected = self.vector_store.get_metadata().get("model_digest")
            if not expected or self.embedder.model_digest(self.model_tag) != expected:
                raise ValueError("Embedding digest differs or is missing; rebuild the index.")
            vectors = self.embedder.embed(self.model_tag, [question])
            if self.embedder.model_digest(self.model_tag) != expected:
                raise ValueError("Embedding digest changed during retrieval; rebuild the index.")
            if not isinstance(vectors, list) or len(vectors) != 1:
                raise ValueError("query embedding response must contain exactly one vector")
            dense_hits = self._dedupe(self.vector_store.search(vectors[0], top_k=top_k))
        if mode in ("bm25", "hybrid"):
            bm25_hits = self._bm25_search(question, top_k)

        if mode == "dense":
            return [self._format(hit, mode, rank, None, hit.get("score"))
                    for rank, hit in enumerate(dense_hits, 1)]
        if mode == "bm25":
            return [self._format(hit, mode, None, rank, hit.get("score"))
                    for rank, hit in enumerate(bm25_hits, 1)]
        return self._rrf(dense_hits, bm25_hits, top_k)

    def _bm25_search(self, question: str, top_k: int) -> list[dict[str, Any]]:
        metadata = self.vector_store.get_metadata()
        if metadata is None:
            return []
        if self._lexical_index is None or self._lexical_fingerprint != metadata["fingerprint"]:
            inventory = self.vector_store.text_inventory()
            if not inventory:
                return []
            self._lexical_records = {item["chunk_id"]: item for item in inventory}
            self._lexical_index = BM25Index([_ChunkPassage(item["chunk_id"], item["text"])
                                             for item in inventory])
            self._lexical_fingerprint = metadata["fingerprint"]
        hits = self._lexical_index.search(question, k=top_k)
        return [self._lexical_records[hit.passage.passage_id] | {"score": hit.score} for hit in hits]

    def _rrf(
        self, dense_hits: list[dict[str, Any]], bm25_hits: list[dict[str, Any]], top_k: int
    ) -> list[dict[str, Any]]:
        dense_by_id = {hit["chunk_id"]: hit for hit in dense_hits}
        bm25_by_id = {hit["chunk_id"]: hit for hit in bm25_hits}
        dense_rank = {hit["chunk_id"]: rank for rank, hit in enumerate(dense_hits, 1)}
        bm25_rank = {hit["chunk_id"]: rank for rank, hit in enumerate(bm25_hits, 1)}
        all_ids = set(dense_by_id) | set(bm25_by_id)
        ranked = []
        for chunk_id in all_ids:
            dr = dense_rank.get(chunk_id)
            br = bm25_rank.get(chunk_id)
            score = math.fsum(
                1.0 / (RRF_K + rank) for rank in (dr, br) if rank is not None
            )
            source = dense_by_id.get(chunk_id) or bm25_by_id[chunk_id]
            ranked.append((score, chunk_id, source, dr, br))
        ranked.sort(key=lambda item: (-item[0], item[1]))
        results = []
        for score, chunk_id, hit, dr, br in ranked[:top_k]:
            result = self._format(hit, "hybrid", dr, br, score)
            result["dense_score"] = (
                dense_by_id[chunk_id].get("score") if chunk_id in dense_by_id else None
            )
            result["bm25_score"] = (
                bm25_by_id[chunk_id].get("score") if chunk_id in bm25_by_id else None
            )
            results.append(result)
        return results

    @staticmethod
    def _dedupe(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
        unique = []
        seen: set[str] = set()
        for hit in hits:
            chunk_id = hit.get("chunk_id")
            if not isinstance(chunk_id, str) or not chunk_id:
                raise ValueError("retrieval candidates require a non-empty chunk_id")
            if chunk_id not in seen:
                seen.add(chunk_id)
                unique.append(hit)
        return unique

    @staticmethod
    def _format(
        hit: dict[str, Any], mode: str, dense_rank: int | None,
        bm25_rank: int | None, score: Any,
    ) -> dict[str, Any]:
        metadata = hit.get("metadata", {})
        if not isinstance(metadata, dict):
            metadata = {}
        return {
            **metadata,
            "chunk_id": hit["chunk_id"],
            "passage_id": hit.get("passage_id"),
            "document_id": hit.get("document_id"),
            "text": hit.get("text", ""),
            "metadata": metadata,
            "score": score,
            "retrieval_mode": mode,
            "dense_score": hit.get("score") if dense_rank is not None else None,
            "bm25_score": hit.get("score") if bm25_rank is not None else None,
            "dense_rank": dense_rank,
            "bm25_rank": bm25_rank,
        }
