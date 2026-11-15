import json
import tempfile
import unittest
from pathlib import Path

from rag_study.chunking import chunk_document
from rag_study.evaluation import validate_evaluation_file
from rag_study.ingest import load_document


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def document(self, text, suffix=".md"):
        source = self.root / ("source" + suffix)
        source.write_text(text, encoding="utf-8")
        return load_document(source)

    def evaluation(self, rows):
        target = self.root / "questions.jsonl"
        target.write_text(
            "\n".join(json.dumps(row, ensure_ascii=False) for row in rows),
            encoding="utf-8",
        )
        return target

    def unanswerable(self):
        return dict(question_id="q1", question="Ai?", answerable=False,
                    reference_answer=None, evidence=[])

    def test_empty_question_set_is_rejected(self):
        errors = validate_evaluation_file(self.evaluation([]))
        self.assertTrue(errors, "An empty benchmark cannot be valid")

    def test_missing_corpus_is_rejected_even_for_unanswerable_questions(self):
        errors = validate_evaluation_file(
            self.evaluation([self.unanswerable()]), self.root / "missing"
        )
        self.assertTrue(errors, "Missing corpus must not silently pass")

    def test_empty_corpus_is_rejected(self):
        corpus = self.root / "corpus"
        corpus.mkdir()
        self.assertTrue(validate_evaluation_file(
            self.evaluation([self.unanswerable()]), corpus
        ))

    def test_invalid_answerability_reports_type_error_without_crash(self):
        row = self.unanswerable()
        row["answerable"] = []
        self.assertTrue(validate_evaluation_file(self.evaluation([row])))

    def test_unanswerable_requires_null_reference_answer(self):
        row = self.unanswerable()
        row["reference_answer"] = ""
        self.assertTrue(validate_evaluation_file(self.evaluation([row])))

    def test_unicode_decode_failure_is_a_validation_error(self):
        path = self.root / "invalid.jsonl"
        path.write_bytes(b"\xff")
        self.assertTrue(validate_evaluation_file(path))

    def test_duplicate_ids_are_rejected(self):
        row = self.unanswerable()
        self.assertTrue(validate_evaluation_file(self.evaluation([row, row])))

    def test_wrong_quote_is_rejected(self):
        doc = self.document("Nguồn bằng chứng.")
        row = dict(question_id="q1", question="Nội dung?",
                   answerable=True, reference_answer="Bằng chứng",
                   evidence=[dict(document_id=doc.document_id,
                                  block_id=doc.blocks[0].block_id,
                                  quote="Không có trong nguồn")])
        self.assertTrue(validate_evaluation_file(self.evaluation([row]), self.root))

    def test_markdown_heading_and_table_are_retained(self):
        doc = self.document("# Mục\n\nNội dung có dấu.\n\n| Cột | Giá |\n| --- | --- |\n| A | 10 |\n")
        self.assertEqual([b.block_type for b in doc.blocks],
                         ["heading", "paragraph", "table"])
        self.assertEqual(doc.blocks[1].heading_path, ("Mục",))

    def test_plain_text_does_not_interpret_markdown(self):
        doc = self.document("# Đây là chữ gốc\n\n- Không phải Markdown", ".txt")
        self.assertTrue(all(b.block_type == "paragraph" for b in doc.blocks))
        self.assertIn("# Đây", doc.blocks[0].text)

    def test_heading_text_is_searchable_in_chunks(self):
        doc = self.document("# Thuật ngữ duy nhất\n\nNội dung.")
        combined = " ".join(c.text for c in chunk_document(doc))
        self.assertIn("Thuật ngữ duy nhất", combined)

    def test_heading_only_document_does_not_disappear(self):
        doc = self.document("# Tiêu đề")
        self.assertTrue(chunk_document(doc))

    def test_chunk_has_exact_offsets_into_source_block(self):
        doc = self.document("một hai ba bốn năm sáu bảy")
        chunks = chunk_document(doc, max_units=3)
        block = doc.blocks[0]
        for chunk in chunks:
            span = chunk.source_spans[0]
            self.assertEqual(
                block.text[span.block_char_start:span.block_char_end], chunk.text
            )

    def test_chunk_limits_and_nonoverlap_coverage(self):
        doc = self.document(" ".join(str(i) for i in range(31)))
        chunks = chunk_document(doc, max_units=6, overlap_units=0)
        self.assertTrue(all(0 < c.unit_count <= 6 for c in chunks))
        self.assertEqual(" ".join(c.text for c in chunks), doc.blocks[0].text)

    def test_chunk_overlap_is_exact_for_one_long_block(self):
        doc = self.document(" ".join(str(i) for i in range(31)))
        chunks = chunk_document(doc, max_units=6, overlap_units=2)
        for previous, current in zip(chunks, chunks[1:]):
            self.assertEqual(previous.text.split()[-2:], current.text.split()[:2])

    def test_invalid_overlap_is_rejected(self):
        doc = self.document("nội dung")
        with self.assertRaises(ValueError):
            chunk_document(doc, max_units=3, overlap_units=3)

    def test_unchanged_document_and_chunks_have_stable_ids(self):
        doc = self.document("nội dung tiếng Việt")
        again = load_document(self.root / "source.md")
        self.assertEqual(doc.document_id, again.document_id)
        self.assertEqual(chunk_document(doc), chunk_document(again))

    def test_empty_document_has_no_chunks(self):
        self.assertEqual(chunk_document(self.document("")), [])


if __name__ == "__main__":
    unittest.main()