import hashlib
import json
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import BytesIO, StringIO, TextIOWrapper
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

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

    def test_chunk_segmentation_accepts_strategy_and_keeps_default(self):
        default_args = self.parse(["evaluate-bm25", "q.jsonl", "--corpus", "data",
                                   "--output-dir", "run", "--segmentation", "chunks"])
        fixed_args = self.parse(["evaluate-bm25", "q.jsonl", "--corpus", "data",
                                 "--output-dir", "run", "--segmentation", "chunks",
                                 "--chunk-strategy", "fixed_window_v1"])
        self.assertEqual(default_args.chunk_strategy, "paragraph_aware_window_v2")
        self.assertEqual(fixed_args.chunk_strategy, "fixed_window_v1")

    def test_chunk_segmentation_rejects_strategy_in_paragraph_mode(self):
        captured = StringIO()
        with redirect_stderr(captured), self.assertRaises(SystemExit) as error:
            main(["evaluate-bm25", "q.jsonl", "--corpus", "data", "--output-dir", "run",
                  "--chunk-strategy", "fixed_window_v1"])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("--chunk-strategy requires --segmentation chunks", captured.getvalue())

    def test_chunk_command_default_remains_paragraph_aware_and_serializes_parameters(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.md"
            source.write_text("# Head\n\nalpha beta gamma", encoding="utf-8")
            captured = StringIO()
            with redirect_stdout(captured):
                code = main(["chunk", str(source)])
            result = json.loads(captured.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(result, {
                "document_id": "doc_92bfc6de50ab13be",
                "source_name": "source.md",
                "strategy": "paragraph_aware_window_v2",
                "unit_definition": "whitespace-delimited text unit, not a model tokenizer token",
                "parameters": {"max_units": 120, "overlap_units": 0},
                "chunks": [{
                    "chunk_id": "chk_87a4636cb38d9ff9",
                    "document_id": "doc_92bfc6de50ab13be",
                    "chunk_index": 0,
                    "text": "Head\n\nalpha beta gamma",
                    "block_ids": [
                        "doc_92bfc6de50ab13be:b0001",
                        "doc_92bfc6de50ab13be:b0002",
                    ],
                    "heading_paths": [["Head"]],
                    "source_spans": [
                        {
                            "block_id": "doc_92bfc6de50ab13be:b0001",
                            "block_char_start": 0,
                            "block_char_end": 4,
                            "source_line_start": 1,
                            "source_line_end": 1,
                        },
                        {
                            "block_id": "doc_92bfc6de50ab13be:b0002",
                            "block_char_start": 0,
                            "block_char_end": 16,
                            "source_line_start": 3,
                            "source_line_end": 3,
                        },
                    ],
                    "unit_count": 4,
                    "strategy": "paragraph_aware_window_v2",
                    "parameters": {"max_units": 120, "overlap_units": 0},
                }],
            })

    def test_chunk_command_can_opt_into_pinned_e5_profile_and_token_budget(self):
        class Tokenizer:
            truncation = None

            def encode(self, text, add_special_tokens=True):
                words = text.split()
                return SimpleNamespace(ids=list(range(len(words) + (2 if add_special_tokens else 0))))

        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.md"
            source.write_text("# Heading\n\nalpha beta gamma delta", encoding="utf-8")
            asset = Path(temp) / "tokenizer.json"
            captured = StringIO()
            with patch("rag_study.cli.load_e5_tokenizer", return_value=Tokenizer()) as loader:
                with redirect_stdout(captured):
                    code = main(["chunk", str(source), "--tokenizer-profile", "e5",
                                 "--max-tokens", "8", "--overlap-tokens", "1",
                                 "--e5-strategy", "fixed_window_e5_v1",
                                 "--tokenizer-asset", str(asset)])
            result = json.loads(captured.getvalue())
            self.assertEqual(code, 0)
            loader.assert_called_once_with(asset)
            self.assertEqual(result["tokenizer_profile"], "multilingual-e5-base")
            self.assertEqual(result["strategy"], "fixed_window_e5_v1")
            self.assertEqual(result["parameters"], {"max_tokens": 8, "overlap_tokens": 1})
            self.assertEqual(result["tokenizer"]["revision"], "ed97393e42a7c4d4fb3309b29b6c66ae9c241205")
            self.assertTrue(all(chunk["unit_count"] <= 8 for chunk in result["chunks"]))

    def test_chunk_e5_profile_reports_missing_optional_tokenizer_cleanly(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.md"
            source.write_text("one two", encoding="utf-8")
            captured = StringIO()
            with patch("rag_study.cli.load_e5_tokenizer",
                       side_effect=RuntimeError('Install the optional tokenizer dependency')):
                with redirect_stderr(captured), self.assertRaises(SystemExit) as error:
                    main(["chunk", str(source), "--tokenizer-profile", "e5", "--max-tokens", "8"])
            self.assertEqual(error.exception.code, 2)
            self.assertIn("Install the optional tokenizer dependency", captured.getvalue())
            self.assertNotIn("Traceback", captured.getvalue())

    def test_chunk_command_can_opt_into_structure_first_and_serializes_strategy(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.md"
            source.write_text("# Head\n\nalpha beta gamma", encoding="utf-8")
            captured = StringIO()
            with redirect_stdout(captured):
                code = main(["chunk", str(source), "--strategy", "structure_first_child_v1",
                             "--max-units", "2", "--overlap-units", "1"])
            result = json.loads(captured.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(result["strategy"], "structure_first_child_v1")
            self.assertEqual(result["parameters"], {"max_units": 2, "overlap_units": 1})
            self.assertTrue(all(row["strategy"] == result["strategy"]
                                for row in result["chunks"]))
            self.assertTrue(all(len(row["block_ids"]) == 1 for row in result["chunks"]))

    def test_chunk_command_can_select_fixed_windows(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.md"
            source.write_text("# Head\n\none two three four", encoding="utf-8")
            captured = StringIO()
            with redirect_stdout(captured):
                code = main(["chunk", str(source), "--strategy", "fixed_window_v1",
                             "--max-units", "2"])
            result = json.loads(captured.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(result["strategy"], "fixed_window_v1")
            self.assertTrue(all(row["strategy"] == "fixed_window_v1"
                                for row in result["chunks"]))
            self.assertEqual([row["unit_count"] for row in result["chunks"]], [2, 2, 1])

    def test_chunk_command_rejects_unknown_strategy_and_invalid_window_cleanly(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.md"
            source.write_text("alpha beta", encoding="utf-8")
            for options, expected in [
                (["--strategy", "bad"], "invalid choice"),
                (["--strategy", "structure_first_child_v1", "--max-units", "0"],
                 "max_units must be at least 1"),
                (["--overlap-units", "120"], "overlap_units must be between"),
            ]:
                captured = StringIO()
                with self.subTest(options=options), redirect_stderr(captured), \
                        self.assertRaises(SystemExit) as error:
                    main(["chunk", str(source), *options])
                self.assertEqual(error.exception.code, 2)
                self.assertIn(expected, captured.getvalue())

    def test_chunk_cli_accepts_sentence_packing_strategy(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.md"
            source.write_text("One two. Three four.", encoding="utf-8")
            captured = StringIO()
            with redirect_stdout(captured):
                code = main(["chunk", str(source), "--strategy", "sentence_packed_heuristic_v1",
                             "--max-units", "3", "--overlap-units", "1"])
            result = json.loads(captured.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(result["strategy"], "sentence_packed_heuristic_v1")
            self.assertEqual(result["parameters"], {"max_units": 3, "overlap_units": 1})
            self.assertEqual(
                result["overlap_policy"],
                "Whole-sentence suffix reuse applies only within prose and heading "
                "chunks and is bounded by overlap_units; no overlap crosses "
                "DocumentBlock boundaries or transitions between sentence-packed "
                "chunks and fallback chunks. Realized sentence overlap is zero when "
                "no whole suffix sentence fits the budget and leaves room for a new "
                "sentence. Exact whitespace-unit overlap applies within "
                "oversized-sentence fallback windows and non-prose block-local "
                "list/table/code windows.",
            )
            self.assertTrue(all(row["strategy"] == result["strategy"] for row in result["chunks"]))

    def test_evaluate_bm25_accepts_sentence_strategy_only_with_chunks(self):
        args = self.parse(["evaluate-bm25", "q.jsonl", "--corpus", "data",
                           "--output-dir", "run", "--segmentation", "chunks",
                           "--chunk-strategy", "sentence_packed_heuristic_v1"])
        self.assertEqual(args.chunk_strategy, "sentence_packed_heuristic_v1")
        captured = StringIO()
        with redirect_stderr(captured), self.assertRaises(SystemExit) as error:
            main(["evaluate-bm25", "q.jsonl", "--corpus", "data", "--output-dir", "run",
                  "--chunk-strategy", "sentence_packed_heuristic_v1"])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("--chunk-strategy requires --segmentation chunks", captured.getvalue())

if __name__ == "__main__":
    unittest.main()


class RagAskCLITests(unittest.TestCase):
    def test_rag_ask_parser_exposes_defaults_and_explicit_retrieval_options(self):
        parser = build_parser()
        args = parser.parse_args(["rag-ask", "--db", "index.sqlite3", "--question", "What?"])
        self.assertEqual(args.command, "rag-ask")
        self.assertEqual(args.top_k, 5)
        self.assertEqual(args.retrieval, "hybrid")
        self.assertEqual(args.chat_model, "qwen3:4b")
        explicit = parser.parse_args([
            "rag-ask", "--db", "index.sqlite3", "--question", "What?",
            "--top-k", "2", "--retrieval", "bm25", "--chat-model", "qwen3:test",
        ])
        self.assertEqual((explicit.top_k, explicit.retrieval, explicit.chat_model),
                         (2, "bm25", "qwen3:test"))

    def test_rag_ask_wires_injected_retriever_and_prints_validated_sources(self):
        class ContextStore:
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return None
        store = ContextStore()
        client = SimpleNamespace(list_models=lambda: ["qwen3:test"])
        retriever = SimpleNamespace()
        result = {
            "question": "Question?",
            "answer": "Dữ liệu xác nhận. [S1]",
            "citation_validation": {"status": "valid", "valid": True,
                                    "cited_source_ids": ["S1"], "invalid_markers": []},
            "source_map": [{"source_id": "S1", "title": "Study guide",
                             "section": "Basics > Evidence", "source_ranges": [{"start": 3, "end": 9}],
                             "rank": 1, "score": 0.75, "chunk_id": "chunk-1"}],
        }
        output = StringIO()
        with patch("rag_study.cli.OllamaClient", return_value=client), \
                patch("rag_study.cli.VectorStore.open_readonly", return_value=store), \
                patch("rag_study.cli.RAGRetriever", return_value=retriever) as make_retriever, \
                patch("rag_study.cli.answer_question", return_value=result) as make_answer, \
                redirect_stdout(output):
            code = main(["rag-ask", "--db", "index.sqlite3", "--question", "Question?",
                         "--top-k", "2", "--retrieval", "dense", "--chat-model", "qwen3:test"])

        self.assertEqual(code, 0)
        make_retriever.assert_called_once_with(client, store)
        make_answer.assert_called_once_with(
            retriever, client, "Question?", mode="dense", top_k=2, chat_model="qwen3:test"
        )
        rendered = output.getvalue()
        self.assertIn("Dữ liệu xác nhận. [S1]", rendered)
        self.assertIn("Citation ID membership: VALID (membership checks only; cited claim support is not automatically checked)", rendered)
        self.assertIn("[S1] Study guide", rendered)
        self.assertIn("Basics > Evidence", rendered)
        self.assertIn("rank=1", rendered)
        self.assertIn("score=0.75", rendered)

    def test_rag_ask_marks_invalid_source_map_without_claiming_validity(self):
        class ContextStore:
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return None
        store = ContextStore()
        result = {
            "question": "Question?",
            "answer": "Unverified claim [S9]",
            "citation_validation": {"status": "invalid", "valid": False,
                                    "cited_source_ids": [], "invalid_markers": ["S9"]},
            "source_map": [],
        }
        output = StringIO()
        client = SimpleNamespace(list_models=lambda: ["qwen3:4b"])
        with patch("rag_study.cli.OllamaClient", return_value=client), \
                patch("rag_study.cli.VectorStore.open_readonly", return_value=store), \
                patch("rag_study.cli.RAGRetriever"), \
                patch("rag_study.cli.answer_question", return_value=result), \
                redirect_stdout(output):
            code = main(["rag-ask", "--db", "index.sqlite3", "--question", "Question?"])
        self.assertEqual(code, 0)
        self.assertIn("Citation ID membership: INVALID; invalid markers: S9 (membership checks only; cited claim support is not automatically checked)", output.getvalue())
        self.assertIn("S9", output.getvalue())
        self.assertNotIn("Citation ID membership: VALID (membership checks only; cited claim support is not automatically checked)", output.getvalue())


    def test_rag_ask_missing_index_is_not_created_and_fails_before_ollama(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "missing" / "index.sqlite3"
            output = StringIO()
            client = SimpleNamespace(list_models=lambda: ["qwen3:4b"])
            with patch("rag_study.cli.OllamaClient", return_value=client) as make_client, \
                    redirect_stderr(output), self.assertRaises(SystemExit) as error:
                main(["rag-ask", "--db", str(db), "--question", "Question?"])

            self.assertEqual(error.exception.code, 2)
            self.assertFalse(db.exists())
            make_client.assert_not_called()
            self.assertNotIn("Traceback", output.getvalue())

    def test_rag_ask_unmanaged_sqlite_is_rejected_without_modification(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "unmanaged.sqlite3"
            connection = sqlite3.connect(db)
            connection.execute("CREATE TABLE sentinel (value TEXT)")
            connection.execute("INSERT INTO sentinel VALUES ('keep')")
            connection.commit()
            connection.close()
            before = db.read_bytes()
            client = SimpleNamespace(list_models=lambda: ["qwen3:4b"])
            output = StringIO()
            with patch("rag_study.cli.OllamaClient", return_value=client), \
                    redirect_stderr(output), self.assertRaises(SystemExit) as error:
                main(["rag-ask", "--db", str(db), "--question", "Question?"])

            self.assertEqual(error.exception.code, 2)
            self.assertEqual(db.read_bytes(), before)
            self.assertNotIn("Traceback", output.getvalue())

    def test_rag_ask_non_sqlite_file_is_rejected_without_modification(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "not-sqlite.db"
            db.write_bytes(b"sentinel-not-sqlite")
            before = db.read_bytes()
            client = SimpleNamespace(list_models=lambda: ["qwen3:4b"])
            output = StringIO()
            with patch("rag_study.cli.OllamaClient", return_value=client), \
                    redirect_stderr(output), self.assertRaises(SystemExit) as error:
                main(["rag-ask", "--db", str(db), "--question", "Question?"])

            self.assertEqual(error.exception.code, 2)
            self.assertEqual(db.read_bytes(), before)
            self.assertNotIn("Traceback", output.getvalue())

    def _assert_rag_ask_arguments_fail_before_external_work(self, question, top_k, chat_model):
        with tempfile.TemporaryDirectory() as temp:
            output = StringIO()
            with patch("rag_study.cli.OllamaClient") as make_client, \
                    patch("rag_study.cli.VectorStore.open_readonly") as make_store, \
                    patch("rag_study.cli.RAGRetriever") as make_retriever, \
                    patch("rag_study.cli.answer_question") as make_answer, \
                    redirect_stderr(output), self.assertRaises(SystemExit) as error:
                main(["rag-ask", "--db", str(Path(temp) / "index.sqlite3"),
                      "--question", question, "--top-k", str(top_k), "--chat-model", chat_model])
            self.assertEqual(error.exception.code, 2)
            self.assertNotIn("Traceback", output.getvalue())
            make_client.assert_not_called()
            make_store.assert_not_called()
            make_retriever.assert_not_called()
            make_answer.assert_not_called()

    def test_rag_ask_rejects_blank_question_before_external_work(self):
        self._assert_rag_ask_arguments_fail_before_external_work("   ", 5, "qwen3:4b")

    def test_rag_ask_rejects_nonpositive_top_k_before_external_work(self):
        self._assert_rag_ask_arguments_fail_before_external_work("Question?", 0, "qwen3:4b")

    def test_rag_ask_rejects_blank_chat_model_before_external_work(self):
        self._assert_rag_ask_arguments_fail_before_external_work("Question?", 5, "  ")

    def test_rag_ask_reconfigures_non_utf8_stdout_for_vietnamese(self):
        class ContextStore:
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return None

        byte_capture = BytesIO()
        non_utf8_stdout = TextIOWrapper(byte_capture, encoding="cp1252")
        client = SimpleNamespace(list_models=lambda: ["qwen3:4b"])
        result = {
            "question": "Tài liệu nói gì?",
            "answer": "Không đủ bằng chứng.",
            "citation_validation": {"status": "no_citations", "valid": False,
                                    "cited_source_ids": [], "invalid_markers": []},
            "source_map": [],
        }
        errors = StringIO()
        rendered_bytes = b""
        try:
            with patch("rag_study.cli.OllamaClient", return_value=client), \
                    patch("rag_study.cli.VectorStore.open_readonly", return_value=ContextStore()), \
                    patch("rag_study.cli.RAGRetriever"), \
                    patch("rag_study.cli.answer_question", return_value=result), \
                    redirect_stdout(non_utf8_stdout), redirect_stderr(errors):
                code = main(["rag-ask", "--db", "index.sqlite3", "--question", result["question"]])
            non_utf8_stdout.flush()
            rendered_bytes = byte_capture.getvalue()
        except SystemExit as error:
            self.fail(f"rag-ask failed with exit {error.code}: {errors.getvalue()}")
        finally:
            non_utf8_stdout.close()

        self.assertEqual(code, 0)
        self.assertEqual(non_utf8_stdout.encoding.lower().replace("_", "-"), "utf-8")
        rendered = rendered_bytes.decode("utf-8")
        self.assertIn("Tài liệu nói gì?", rendered)
        self.assertIn("Không đủ bằng chứng.", rendered)

    def test_rag_ask_checks_chat_model_before_retrieval_or_generation(self):
        from rag_study.ollama_client import OllamaModelError

        class ContextStore:
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return None

        client = SimpleNamespace(list_models=lambda: ["bge-m3:latest"])
        output = StringIO()
        with patch("rag_study.cli.OllamaClient", return_value=client), \
                patch("rag_study.cli.VectorStore.open_readonly", return_value=ContextStore()), \
                patch("rag_study.cli.RAGRetriever") as make_retriever, \
                patch("rag_study.cli.answer_question") as make_answer, \
                redirect_stderr(output), self.assertRaises(SystemExit) as error:
            main(["rag-ask", "--db", "index.sqlite3", "--question", "Question?",
                  "--chat-model", "qwen3:4b"])

        self.assertEqual(error.exception.code, 2)
        self.assertIn("qwen3:4b", output.getvalue())
        self.assertIn("ollama pull", output.getvalue())
        self.assertNotIn("Traceback", output.getvalue())
        make_retriever.assert_not_called()
        make_answer.assert_not_called()
