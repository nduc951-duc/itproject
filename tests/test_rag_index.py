import contextlib
from dataclasses import replace
import hashlib
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from rag_study.e5_tokenizer import TOKENIZER_REVISION, TOKENIZER_SHA256
from rag_study.ollama_client import OllamaModelError, OllamaUnavailableError
from rag_study.rag_index import build_rag_index
import rag_study.rag_index as rag_index_module
from rag_study.vector_store import StaleIndexError, VectorStore


class Encoded:
    def __init__(self, ids):
        self.ids = ids


class FakeTokenizer:
    truncation = None

    def encode(self, text, add_special_tokens=True):
        count = len(text.split()) + int(add_special_tokens)
        return Encoded(list(range(count)))


class FakeEmbedder:
    digest = "a" * 64

    def model_digest(self, model):
        return self.digest

    def __init__(self):
        self.calls = []

    def embed(self, model, texts):
        self.calls.append((model, tuple(texts)))
        return [[float(len(text)), float(sum(map(ord, text)))] for text in texts]


class RagIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.corpus = self.root / "corpus"
        self.corpus.mkdir()
        records = []
        self.raw_by_manifest_id = {}
        for index in range(6):
            name = f"doc-{index}.md"
            raw = f"# Guide {index}\n\nFirst fact for document {index}. A second useful fact.\n".encode("utf-8")
            (self.corpus / name).write_bytes(raw)
            records.append({
                "document_id": f"source-{index}",
                "path": f"data/corpus/{name}",
                "corpus_sha256": hashlib.sha256(raw).hexdigest(),
                "language": "vi",
            })
            self.raw_by_manifest_id[f"source-{index}"] = raw
        self.manifest = self.root / "manifest.json"
        self.manifest.write_text(json.dumps({
            "corpus_id": "rag-vietnamese-v2",
            "status": "study_corpus_not_eval",
            "counts": {"gold_questions": 0},
            "documents": records,
        }), encoding="utf-8")

    def build(self, db_name="index.sqlite3", *, embedder=None, model_tag="bge-m3:latest", rebuild=False):
        return build_rag_index(
            self.manifest, self.corpus, self.root / db_name,
            tokenizer=FakeTokenizer(),
            embedder=embedder or FakeEmbedder(),
            model_tag=model_tag,
            rebuild=rebuild,
        )

    def test_same_tag_new_digest_cannot_reuse_index(self):
        client = FakeEmbedder()
        self.build(embedder=client)
        client.digest = "b" * 64
        with self.assertRaises(StaleIndexError):
            self.build(embedder=client)
        self.assertEqual(len(client.calls), 1)

    def test_model_switch_during_build_leaves_no_database(self):
        class ChangingModel(FakeEmbedder):
            def embed(self, model, texts):
                self.digest = "c" * 64
                return super().embed(model, texts)

        with self.assertRaisesRegex(StaleIndexError, "digest changed"):
            self.build(embedder=ChangingModel())
        self.assertFalse((self.root / "index.sqlite3").exists())

    def test_index_accepts_single_document_in_named_study_corpus(self):
        manifest = json.loads(self.manifest.read_text(encoding="utf-8"))
        manifest["corpus_id"] = "store-policy-v2"
        manifest["documents"] = manifest["documents"][:1]
        self.manifest.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(self.build()["document_count"], 1)

    def test_build_persists_all_six_documents_with_source_and_heading_metadata(self):
        embedder = FakeEmbedder()
        summary = self.build(embedder=embedder)

        self.assertEqual(summary["document_count"], 6)
        self.assertGreaterEqual(summary["chunk_count"], 6)
        self.assertEqual(summary["model_tag"], "bge-m3:latest")
        self.assertEqual(summary["vector_dimension"], 2)
        self.assertFalse(summary["reused"])
        self.assertEqual(len(embedder.calls), 1)
        self.assertEqual(embedder.calls[0][0], "bge-m3:latest")

        with VectorStore(self.root / "index.sqlite3") as store:
            metadata = store.get_metadata()
            self.assertEqual(metadata["chunking"], {
                "strategy": "sentence_packed_heuristic_e5_v1",
                "max_tokens": 256,
                "overlap_tokens": 0,
            })
            self.assertEqual(metadata["tokenizer"], {
                "profile": "intfloat/multilingual-e5-base",
                "revision": TOKENIZER_REVISION, "sha256": TOKENIZER_SHA256,
            })
            result = store.search([1, 1], top_k=1)[0]
            self.assertTrue(result["metadata"]["source_ranges"])
            self.assertTrue(result["metadata"]["heading_paths"])
            self.assertTrue(result["metadata"]["source_sha256"])

    def test_identical_inputs_have_stable_chunk_ids_and_fingerprint(self):
        first = self.build("first.sqlite3")
        second = self.build("second.sqlite3")

        self.assertEqual(first["fingerprint"], second["fingerprint"])
        with VectorStore(self.root / "first.sqlite3") as left, VectorStore(self.root / "second.sqlite3") as right:
            self.assertEqual(left.get_metadata()["chunk_ids"], right.get_metadata()["chunk_ids"])
            self.assertEqual(left.search([1, 0], 20), right.search([1, 0], 20))

    def test_same_index_reuses_persisted_vectors_without_reembedding(self):
        embedder = FakeEmbedder()
        first = self.build(embedder=embedder)
        second = self.build(embedder=embedder)

        self.assertFalse(first["reused"])
        self.assertTrue(second["reused"])
        self.assertEqual(len(embedder.calls), 1)
        self.assertEqual(first["fingerprint"], second["fingerprint"])

    def test_same_config_reuse_rejects_changed_chunk_inventory(self):
        embedder = FakeEmbedder()
        first = self.build(embedder=embedder)
        real_chunker = rag_index_module.chunk_document_e5

        def changed_chunker(document, *args, **kwargs):
            chunks = real_chunker(document, *args, **kwargs)
            if chunks:
                chunks[0] = replace(chunks[0], chunk_id=chunks[0].chunk_id + "-changed")
            return chunks

        with patch.object(rag_index_module, "chunk_document_e5", side_effect=changed_chunker):
            with self.assertRaisesRegex(StaleIndexError, "chunk inventory"):
                self.build(embedder=embedder)

        self.assertEqual(len(embedder.calls), 1)
        self.assertEqual(first["fingerprint"], self.build(embedder=embedder)["fingerprint"])

    def test_unmanaged_sqlite_chunks_are_rejected_without_modifying_file(self):
        db = self.root / "unmanaged.sqlite3"
        connection = sqlite3.connect(db)
        connection.execute("""
            CREATE TABLE indexed_chunks (
                chunk_id TEXT PRIMARY KEY,
                passage_id TEXT NOT NULL,
                document_id TEXT NOT NULL,
                text TEXT NOT NULL,
                vector_json TEXT NOT NULL,
                metadata_json TEXT NOT NULL
            )
        """)
        connection.execute(
            "INSERT INTO indexed_chunks VALUES (?, ?, ?, ?, ?, ?)",
            ("sentinel", "p-sentinel", "d-sentinel", "preserve me", "[1.0]", "{}"),
        )
        connection.commit()
        connection.close()
        before = db.read_bytes()

        with self.assertRaisesRegex(StaleIndexError, "incomplete|unmanaged"):
            self.build("unmanaged.sqlite3")

        self.assertEqual(db.read_bytes(), before)
        check = sqlite3.connect(db)
        try:
            self.assertEqual(check.execute("SELECT text FROM indexed_chunks").fetchone()[0], "preserve me")
            self.assertEqual(check.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='index_metadata'"
            ).fetchone()[0], 0)
        finally:
            check.close()

    def test_missing_document_count_metadata_is_rejected_without_modifying_file(self):
        self.build()
        db = self.root / "index.sqlite3"
        connection = sqlite3.connect(db)
        metadata = json.loads(connection.execute(
            "SELECT metadata_json FROM index_metadata WHERE singleton = 1"
        ).fetchone()[0])
        del metadata["document_count"]
        connection.execute(
            "UPDATE index_metadata SET metadata_json = ? WHERE singleton = 1",
            (json.dumps(metadata),),
        )
        connection.commit()
        connection.close()
        before = db.read_bytes()

        with self.assertRaisesRegex(StaleIndexError, "invalid or incomplete"):
            self.build()

        self.assertEqual(db.read_bytes(), before)

    def test_stale_model_configuration_requires_explicit_rebuild(self):
        first = self.build()
        with self.assertRaises(StaleIndexError):
            self.build(model_tag="other-embedder:latest")

        current = self.build(model_tag="other-embedder:latest", rebuild=True)
        self.assertNotEqual(first["fingerprint"], current["fingerprint"])
        self.assertEqual(current["model_tag"], "other-embedder:latest")

    def test_inconsistent_embedding_dimensions_do_not_create_partial_index(self):
        class BadEmbedder(FakeEmbedder):
            def embed(self, _model, texts):
                return [[1.0, 0.0] if index != 1 else [1.0, 0.0, 0.0]
                        for index, _ in enumerate(texts)]

        with self.assertRaisesRegex(ValueError, "dimension"):
            self.build(embedder=BadEmbedder())

        db = self.root / "index.sqlite3"
        self.assertFalse(db.exists())

    def test_cli_build_command_accepts_explicit_inputs_and_rebuild(self):
        from rag_study import cli

        fake = FakeEmbedder()
        output = io.StringIO()
        with patch.object(cli, "load_e5_tokenizer", return_value=FakeTokenizer()), \
                patch.object(cli, "OllamaClient", return_value=fake), \
                contextlib.redirect_stdout(output):
            code = cli.main([
                "rag-index", "--manifest", str(self.manifest),
                "--corpus-root", str(self.corpus), "--db", str(self.root / "cli.sqlite3"),
                "--rebuild",
            ])

        self.assertEqual(code, 0)
        self.assertIn('"chunk_count"', output.getvalue())
        self.assertEqual(len(fake.calls), 1)

    def test_cli_reports_sqlite_errors_cleanly_and_preserves_non_database_file(self):
        from rag_study import cli

        db = self.root / "not-sqlite.db"
        sentinel = b"keep this existing non-SQLite file unchanged"
        db.write_bytes(sentinel)
        stderr = io.StringIO()
        with patch.object(cli, "load_e5_tokenizer", return_value=FakeTokenizer()), \
                patch.object(cli, "OllamaClient", return_value=FakeEmbedder()), \
                contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as caught:
                cli.main([
                    "rag-index", "--manifest", str(self.manifest),
                    "--corpus-root", str(self.corpus), "--db", str(db), "--rebuild",
                ])

        self.assertEqual(caught.exception.code, 2)
        self.assertIn("SQLite", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())
        self.assertEqual(db.read_bytes(), sentinel)

    def test_cli_reports_daemon_and_model_errors_without_traceback(self):
        from rag_study import cli

        class FailingEmbedder(FakeEmbedder):
            def __init__(self, error):
                self.error = error

            def embed(self, *_args):
                raise self.error

        for error in (
            OllamaUnavailableError("Cannot reach local Ollama; start ollama serve."),
            OllamaModelError("Model missing; check ollama list."),
        ):
            with self.subTest(error=type(error).__name__):
                stderr = io.StringIO()
                with patch.object(cli, "load_e5_tokenizer", return_value=FakeTokenizer()), \
                        patch.object(cli, "OllamaClient", return_value=FailingEmbedder(error)), \
                        contextlib.redirect_stderr(stderr):
                    with self.assertRaises(SystemExit) as caught:
                        cli.main([
                            "rag-index", "--manifest", str(self.manifest),
                            "--corpus-root", str(self.corpus), "--db", str(self.root / "bad.sqlite3"),
                        ])
                self.assertEqual(caught.exception.code, 2)
                self.assertNotIn("Traceback", stderr.getvalue())
                self.assertIn(str(error), stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
