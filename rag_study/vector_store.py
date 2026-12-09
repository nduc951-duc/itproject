"""Small persistent exact-cosine vector store backed by SQLite."""
from __future__ import annotations

import json
import math
from pathlib import Path
import sqlite3
from typing import Any


class StaleIndexError(ValueError):
    """The database contains an index for a different frozen chunk set/config."""


class VectorStore:
    """Persist chunk records and JSON vectors in a transactional SQLite database."""

    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self.db_path)
        try:
            self._connection.row_factory = sqlite3.Row
            self._connection.execute("PRAGMA foreign_keys = ON")
            self._connection.executescript("""
                CREATE TABLE IF NOT EXISTS index_metadata (
                    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                    fingerprint TEXT NOT NULL,
                    vector_dimension INTEGER NOT NULL,
                    metadata_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS indexed_chunks (
                    chunk_id TEXT PRIMARY KEY,
                    passage_id TEXT NOT NULL,
                    document_id TEXT NOT NULL,
                    text TEXT NOT NULL,
                    vector_json TEXT NOT NULL,
                    metadata_json TEXT NOT NULL
                );
            """)
            self._connection.commit()
        except Exception:
            self._connection.close()
            self._connection = None
            raise

    def __enter__(self) -> "VectorStore":
        return self

    def __exit__(self, *_args) -> None:
        self.close()

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    @classmethod
    def open_readonly(cls, db_path: str | Path) -> "VectorStore":
        """Open an existing, validated index without creating or modifying files."""
        path = Path(db_path)
        if not path.exists():
            raise FileNotFoundError(
                f"SQLite index does not exist: {path}; build it first with rag-index"
            )
        metadata = cls.inspect_existing(path)
        if metadata is None:
            raise FileNotFoundError(
                f"SQLite index does not exist: {path}; build it first with rag-index"
            )
        try:
            connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
        except sqlite3.DatabaseError:
            raise StaleIndexError(
                "existing database is not a readable managed vector index; pass --rebuild explicitly"
            ) from None
        connection.row_factory = sqlite3.Row
        store = cls.__new__(cls)
        store.db_path = path
        store._connection = connection
        return store

    @classmethod
    def inspect_existing(cls, db_path: str | Path) -> dict[str, Any] | None:
        """Read and validate an existing index without creating tables or writing bytes."""
        path = Path(db_path)
        if not path.exists():
            return None
        try:
            connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
            connection.row_factory = sqlite3.Row
        except sqlite3.DatabaseError:
            raise StaleIndexError(
                "existing database is not a readable managed vector index; pass --rebuild explicitly"
            ) from None
        try:
            tables = {
                row["name"] for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            required = {"index_metadata", "indexed_chunks"}
            if not required.issubset(tables):
                raise StaleIndexError(
                    "existing database has an incomplete or unmanaged index; pass --rebuild explicitly"
                )
            row = connection.execute(
                "SELECT fingerprint, vector_dimension, metadata_json "
                "FROM index_metadata WHERE singleton = 1"
            ).fetchone()
            if row is None:
                raise StaleIndexError(
                    "existing database has no valid index metadata; pass --rebuild explicitly"
                )
            metadata = json.loads(row["metadata_json"])
            if not isinstance(metadata, dict):
                raise ValueError("metadata root is not an object")
            chunk_rows = connection.execute(
                "SELECT chunk_id FROM indexed_chunks ORDER BY chunk_id"
            ).fetchall()
            chunk_ids = [item["chunk_id"] for item in chunk_rows]
            if (
                not isinstance(metadata.get("fingerprint"), str)
                or metadata.get("fingerprint") != row["fingerprint"]
                or metadata.get("vector_dimension") != row["vector_dimension"]
                or type(metadata.get("vector_dimension")) is not int
                or metadata["vector_dimension"] < 1
                or type(metadata.get("document_count")) is not int
                or metadata["document_count"] < 1
                or type(metadata.get("chunk_count")) is not int
                or metadata.get("chunk_count") != len(chunk_ids)
                or metadata.get("chunk_ids") != chunk_ids
                or len(chunk_ids) == 0
                or not isinstance(metadata.get("configuration"), dict)
                or not isinstance(metadata.get("model_tag"), str)
                or not metadata["model_tag"]
            ):
                raise ValueError("index metadata does not match stored chunks")
            return metadata
        except StaleIndexError:
            raise
        except (sqlite3.DatabaseError, json.JSONDecodeError, TypeError, ValueError, KeyError):
            raise StaleIndexError(
                "existing database has invalid or incomplete index metadata; pass --rebuild explicitly"
            ) from None
        finally:
            connection.close()

    def get_metadata(self) -> dict[str, Any] | None:
        row = self._connection.execute(
            "SELECT metadata_json FROM index_metadata WHERE singleton = 1"
        ).fetchone()
        return None if row is None else json.loads(row["metadata_json"])

    def chunk_count(self) -> int:
        row = self._connection.execute("SELECT COUNT(*) AS n FROM indexed_chunks").fetchone()
        return int(row["n"])

    def replace_index(
        self,
        metadata: dict[str, Any],
        records: list[dict[str, Any]],
        *,
        rebuild: bool = False,
    ) -> bool:
        """Install records atomically; return False when the exact index already exists."""
        dimension = metadata.get("vector_dimension") if isinstance(metadata, dict) else None
        fingerprint = metadata.get("fingerprint") if isinstance(metadata, dict) else None
        model_tag = metadata.get("model_tag") if isinstance(metadata, dict) else None
        if not isinstance(fingerprint, str) or not fingerprint:
            raise ValueError("index metadata requires a non-empty fingerprint")
        if not isinstance(model_tag, str) or not model_tag:
            raise ValueError("index metadata requires a non-empty model_tag")
        if type(dimension) is not int or dimension < 1:
            raise ValueError("index metadata requires a positive vector_dimension")
        if not isinstance(records, list) or not records:
            raise ValueError("an index requires at least one chunk record")

        serialized_records = []
        seen_chunk_ids: set[str] = set()
        for record in records:
            if not isinstance(record, dict):
                raise ValueError("chunk records must be objects")
            for field in ("chunk_id", "passage_id", "document_id", "text"):
                if not isinstance(record.get(field), str) or not record[field]:
                    raise ValueError(f"chunk record requires a non-empty {field}")
            chunk_id = record["chunk_id"]
            if chunk_id in seen_chunk_ids:
                raise ValueError(f"duplicate chunk ID: {chunk_id}")
            seen_chunk_ids.add(chunk_id)
            vector = self._validate_vector(record.get("vector"), dimension, "chunk vector")
            if not any(vector):
                raise ValueError(f"chunk vector for {chunk_id} is zero")
            record_metadata = record.get("metadata", {})
            if not isinstance(record_metadata, dict):
                raise ValueError("chunk metadata must be an object")
            try:
                vector_json = json.dumps(vector, separators=(",", ":"), allow_nan=False)
                metadata_json = json.dumps(
                    record_metadata, ensure_ascii=False, sort_keys=True,
                    separators=(",", ":"), allow_nan=False,
                )
            except (TypeError, ValueError) as error:
                raise ValueError("chunk records must contain JSON-serializable values") from error
            serialized_records.append((
                chunk_id, record["passage_id"], record["document_id"], record["text"],
                vector_json, metadata_json,
            ))
        try:
            metadata_json = json.dumps(
                metadata, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
            )
        except (TypeError, ValueError) as error:
            raise ValueError("index metadata must be JSON-serializable") from error

        connection = self._connection
        try:
            connection.execute("BEGIN IMMEDIATE")
            current = connection.execute(
                "SELECT fingerprint FROM index_metadata WHERE singleton = 1"
            ).fetchone()
            if current is not None and current["fingerprint"] != fingerprint and not rebuild:
                raise StaleIndexError(
                    "SQLite index fingerprint does not match this corpus/configuration; "
                    "pass rebuild=True to replace it explicitly"
                )
            if current is not None and current["fingerprint"] == fingerprint and not rebuild:
                connection.rollback()
                return False
            connection.execute("DELETE FROM indexed_chunks")
            connection.execute("DELETE FROM index_metadata")
            connection.executemany(
                "INSERT INTO indexed_chunks "
                "(chunk_id, passage_id, document_id, text, vector_json, metadata_json) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                serialized_records,
            )
            connection.execute(
                "INSERT INTO index_metadata "
                "(singleton, fingerprint, vector_dimension, metadata_json) VALUES (1, ?, ?, ?)",
                (fingerprint, dimension, metadata_json),
            )
            connection.commit()
            return True
        except Exception:
            if connection.in_transaction:
                connection.rollback()
            raise

    def text_inventory(self) -> list[dict[str, Any]]:
        rows = self._connection.execute(
            "SELECT chunk_id, passage_id, document_id, text, metadata_json "
            "FROM indexed_chunks ORDER BY chunk_id"
        )
        return [dict(chunk_id=row["chunk_id"], passage_id=row["passage_id"],
                     document_id=row["document_id"], text=row["text"],
                     metadata=json.loads(row["metadata_json"])) for row in rows]

    def search(self, query_vector: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        """Return deterministic exact cosine ranking, with chunk ID as the tie-break."""
        if type(top_k) is not int or top_k < 1:
            raise ValueError("top_k must be a positive integer")
        metadata = self.get_metadata()
        if metadata is None:
            raise ValueError("vector index is empty; build an index before searching")
        dimension = metadata.get("vector_dimension")
        query = self._validate_vector(query_vector, dimension, "query vector")
        query_unit = self._unit_vector(query, "query vector")

        rows = self._connection.execute(
            "SELECT chunk_id, passage_id, document_id, text, vector_json, metadata_json "
            "FROM indexed_chunks ORDER BY chunk_id"
        ).fetchall()
        results = []
        for row in rows:
            vector = json.loads(row["vector_json"])
            vector_unit = self._unit_vector(vector, f"stored vector for {row['chunk_id']}")
            score = math.fsum(left * right for left, right in zip(query_unit, vector_unit))
            results.append({
                "chunk_id": row["chunk_id"],
                "passage_id": row["passage_id"],
                "document_id": row["document_id"],
                "text": row["text"],
                "metadata": json.loads(row["metadata_json"]),
                "score": score,
            })
        results.sort(key=lambda result: (-result["score"], result["chunk_id"]))
        return results[:top_k]

    @staticmethod
    def _unit_vector(vector: list[float], label: str) -> list[float]:
        scale = max(abs(value) for value in vector)
        if scale == 0:
            raise ValueError(f"{label} must not be zero")
        scaled = [value / scale for value in vector]
        norm = math.sqrt(math.fsum(value * value for value in scaled))
        return [value / norm for value in scaled]

    @staticmethod
    def _validate_vector(vector: Any, dimension: int, label: str) -> list[float]:
        if not isinstance(vector, (list, tuple)) or len(vector) != dimension:
            raise ValueError(f"{label} dimension must match index dimension {dimension}")
        if any(type(value) not in (int, float) for value in vector):
            raise ValueError(f"{label} must contain finite numeric values")
        try:
            normalized = [float(value) for value in vector]
        except (OverflowError, ValueError) as error:
            raise ValueError(f"{label} must contain finite numeric values") from error
        if any(not math.isfinite(value) for value in normalized):
            raise ValueError(f"{label} must contain finite numeric values")
        return normalized
