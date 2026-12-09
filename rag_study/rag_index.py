"""Build a provenance-preserving SQLite index over manifest-local E5 chunks."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .chunk_passages import chunk_passages
from .e5_chunking import chunk_document_e5
from .e5_tokenizer import TOKENIZER_REVISION, TOKENIZER_SHA256, load_e5_tokenizer
from .e5_structural_report import _load_manifest_documents
from .ollama_client import OllamaClient
from .vector_store import StaleIndexError, VectorStore


DEFAULT_MODEL_TAG = "bge-m3:latest"
DEFAULT_STRATEGY = "sentence_packed_heuristic_e5_v1"
DEFAULT_MAX_TOKENS = 256
DEFAULT_OVERLAP_TOKENS = 0
DEFAULT_TOKENIZER_ASSET = (
    Path(__file__).resolve().parents[1] / "data" / "processed" / "multilingual-e5-base-tokenizer.json"
)


def _canonical_sha256(value: Any) -> str:
    rendered = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    return hashlib.sha256(rendered.encode("utf-8")).hexdigest()


def _source_records(loaded_documents) -> list[dict[str, str]]:
    return sorted((
        {
            "manifest_document_id": record["document_id"],
            "path": record["path"],
            "document_id": document.document_id,
            "source_sha256": observed_sha256,
        }
        for record, _source, document, observed_sha256 in loaded_documents
    ), key=lambda item: (item["manifest_document_id"], item["path"]))


def build_rag_index(
    manifest_path: str | Path,
    corpus_root: str | Path,
    db_path: str | Path,
    *,
    embedder: Any | None = None,
    tokenizer: Any | None = None,
    model_tag: str = DEFAULT_MODEL_TAG,
    expected_model_digest: str | None = None,
    ollama_url: str = "http://127.0.0.1:11434",
    timeout: float = 120,
    tokenizer_asset: str | Path | None = None,
    strategy: str = DEFAULT_STRATEGY,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    overlap_tokens: int = DEFAULT_OVERLAP_TOKENS,
    rebuild: bool = False,
) -> dict[str, Any]:
    """Build or reuse an immutable local index for the exact corpus/chunk config.

    ``embedder`` only needs an ``embed(model, texts)`` method, making the Ollama
    boundary replaceable with a fake in tests. The default chunker uses the
    pinned E5 tokenizer; embeddings are produced by the requested Ollama model.
    """
    if not isinstance(model_tag, str) or not model_tag.strip():
        raise ValueError("model_tag must be a non-empty Ollama model tag")
    manifest_path = Path(manifest_path)
    if tokenizer is None:
        tokenizer = load_e5_tokenizer(tokenizer_asset or DEFAULT_TOKENIZER_ASSET)
    if embedder is None:
        embedder = OllamaClient(base_url=ollama_url, timeout=timeout)

    resolved_manifest, _resolved_corpus, manifest, loaded_documents = _load_manifest_documents(
        manifest_path, Path(corpus_root), study_report=False
    )
    manifest_sha256 = hashlib.sha256(resolved_manifest.read_bytes()).hexdigest()
    source_documents = _source_records(loaded_documents)
    manifest_fingerprint = _canonical_sha256({
        "corpus_id": manifest["corpus_id"],
        "documents": source_documents,
    })
    tokenizer_config = {
        "profile": "intfloat/multilingual-e5-base",
        "revision": TOKENIZER_REVISION,
        "sha256": TOKENIZER_SHA256,
    }
    chunking_config = {
        "strategy": strategy,
        "max_tokens": max_tokens,
        "overlap_tokens": overlap_tokens,
    }
    model_digest = embedder.model_digest(model_tag)
    if expected_model_digest is not None and model_digest != expected_model_digest:
        raise StaleIndexError("Embedding digest changed before indexing; retry.")
    configuration = {
        "model_digest": model_digest,
        "corpus_id": manifest["corpus_id"],
        "manifest_fingerprint": manifest_fingerprint,
        "source_documents": source_documents,
        "chunking": chunking_config,
        "tokenizer": tokenizer_config,
        "model_tag": model_tag,
    }

    db_path = Path(db_path)
    prepared = []
    for record, _source, document, _observed_sha256 in loaded_documents:
        chunks = chunk_document_e5(
            document, tokenizer, max_tokens, overlap_tokens, strategy=strategy
        )
        passages = chunk_passages(document, chunks)
        chunks_by_id = {chunk.chunk_id: chunk for chunk in chunks}
        for passage in passages:
            chunk = chunks_by_id[passage.chunk_id]
            passage_metadata = passage.to_dict()
            passage_metadata.update({
                "chunk_index": chunk.chunk_index,
                "block_ids": list(chunk.block_ids),
                "heading_paths": [list(path) for path in chunk.heading_paths],
                "source_spans": [span.to_dict() for span in chunk.source_spans],
                "unit_count": chunk.unit_count,
                "manifest_document_id": record["document_id"],
                "manifest_path": record["path"],
            })
            prepared.append({
                "chunk_id": chunk.chunk_id,
                "passage_id": passage.passage_id,
                "document_id": passage.document_id,
                "text": passage.text,
                "metadata": passage_metadata,
            })
    prepared.sort(key=lambda item: item["chunk_id"])
    if not prepared:
        raise ValueError("Manifest contains no chunks to index")
    chunk_ids = sorted(record["chunk_id"] for record in prepared)

    if db_path.exists() and not rebuild:
        existing = VectorStore.inspect_existing(db_path)
        if existing is not None:
            if existing.get("configuration") != configuration:
                raise StaleIndexError(
                    "SQLite index configuration does not match the requested corpus/model/chunk settings; "
                    "pass --rebuild to replace it explicitly"
                )
            expected_fingerprint = _canonical_sha256({
                "configuration": configuration,
                "vector_dimension": existing.get("vector_dimension"),
                "chunk_ids": chunk_ids,
            })
            if (existing.get("chunk_ids") != chunk_ids
                    or existing.get("chunk_count") != len(chunk_ids)
                    or existing.get("fingerprint") != expected_fingerprint):
                raise StaleIndexError(
                    "SQLite index chunk inventory changed under the same configuration; "
                    "pass --rebuild to replace it explicitly"
                )
            return {
                "index_path": str(db_path),
                "fingerprint": existing["fingerprint"],
                "document_count": existing["document_count"],
                "chunk_count": existing["chunk_count"],
                "model_tag": existing["model_tag"],
                "vector_dimension": existing["vector_dimension"],
                "reused": True,
            }

    vectors = embedder.embed(model_tag, [record["text"] for record in prepared])
    if embedder.model_digest(model_tag) != model_digest:
        raise StaleIndexError("Embedding model digest changed while indexing; retry.")
    if not isinstance(vectors, list) or len(vectors) != len(prepared):
        raise ValueError("embedding response count does not match indexed chunks")
    first_vector = vectors[0]
    if not isinstance(first_vector, (list, tuple)) or not first_vector:
        raise ValueError("embedding vectors must be non-empty numeric arrays")
    vector_dimension = len(first_vector)
    for record, vector in zip(prepared, vectors):
        if not isinstance(vector, (list, tuple)) or len(vector) != vector_dimension:
            raise ValueError("embedding vector dimension mismatch within response batch")
        record["vector"] = vector

    fingerprint = _canonical_sha256({
        "configuration": configuration,
        "vector_dimension": vector_dimension,
        "chunk_ids": sorted(chunk_ids),
    })
    metadata = {
        "model_digest": model_digest,
        "index_version": "sqlite_exact_cosine_v1",
        "fingerprint": fingerprint,
        "manifest_sha256": manifest_sha256,
        "manifest_fingerprint": manifest_fingerprint,
        "corpus_id": manifest["corpus_id"],
        "source_documents": source_documents,
        "document_count": len(loaded_documents),
        "chunk_count": len(prepared),
        "chunk_ids": sorted(chunk_ids),
        "chunking": chunking_config,
        "tokenizer": tokenizer_config,
        "model_tag": model_tag,
        "vector_dimension": vector_dimension,
        "configuration": configuration,
        "similarity": "exact_cosine",
    }
    with VectorStore(db_path) as store:
        installed = store.replace_index(metadata, prepared, rebuild=rebuild)
    return {
        "index_path": str(db_path),
        "fingerprint": fingerprint,
        "document_count": len(loaded_documents),
        "chunk_count": len(prepared),
        "model_tag": model_tag,
        "vector_dimension": vector_dimension,
        "reused": not installed,
    }
