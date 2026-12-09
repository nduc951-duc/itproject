import json
import tempfile
import unittest
from dataclasses import replace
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

    def test_structure_first_chunks_never_mix_document_blocks(self):
        doc = self.document("# Heading\n\nalpha beta gamma delta\n\nlast block")
        chunks = chunk_document(doc, max_units=2, strategy="structure_first_child_v1")
        self.assertEqual([chunk.block_ids for chunk in chunks], [
            (doc.blocks[0].block_id,),
            (doc.blocks[1].block_id,),
            (doc.blocks[1].block_id,),
            (doc.blocks[2].block_id,),
        ])
        self.assertTrue(all(len(chunk.source_spans) == 1 for chunk in chunks))
        self.assertTrue(all(chunk.unit_count <= 2 for chunk in chunks))

    def test_structure_first_overlap_and_provenance_are_block_local_and_deterministic(self):
        doc = self.document("# Heading\n\nzero one two three four")
        chunks = chunk_document(doc, max_units=3, overlap_units=1,
                                strategy="structure_first_child_v1")
        again = chunk_document(doc, max_units=3, overlap_units=1,
                               strategy="structure_first_child_v1")
        self.assertEqual(chunks, again)
        self.assertEqual([chunk.text.split() for chunk in chunks], [
            ["Heading"], ["zero", "one", "two"], ["two", "three", "four"]
        ])
        for chunk in chunks:
            self.assertEqual(chunk.strategy, "structure_first_child_v1")
            self.assertEqual(chunk.parameters, {"max_units": 3, "overlap_units": 1})
            self.assertEqual(len(chunk.block_ids), 1)
            self.assertEqual(len(chunk.heading_paths), 1)
            span, = chunk.source_spans
            block = next(block for block in doc.blocks if block.block_id == span.block_id)
            self.assertEqual(block.text[span.block_char_start:span.block_char_end], chunk.text)

    def test_structure_first_skips_empty_and_whitespace_only_blocks(self):
        doc = self.document("visible content")
        content_block = doc.blocks[0]
        empty_block = replace(content_block, block_id="empty", ordinal=1, text="")
        whitespace_block = replace(content_block, block_id="whitespace", ordinal=2,
                                   text=" \t\n ")
        doc = replace(doc, blocks=(empty_block, whitespace_block, content_block))

        chunks = chunk_document(doc, strategy="structure_first_child_v1")

        self.assertEqual([chunk.text for chunk in chunks], ["visible content"])
        self.assertEqual(chunks[0].block_ids, (content_block.block_id,))
        self.assertEqual(chunks[0].heading_paths, ())

    def test_structure_first_single_unit_windows_and_maximum_overlap_progress(self):
        single_unit_doc = self.document("alpha beta gamma")
        single_unit_chunks = chunk_document(
            single_unit_doc, max_units=1, strategy="structure_first_child_v1"
        )
        self.assertEqual([chunk.text for chunk in single_unit_chunks],
                         ["alpha", "beta", "gamma"])
        self.assertTrue(all(chunk.unit_count == 1 for chunk in single_unit_chunks))
        self.assertTrue(all(chunk.heading_paths == () for chunk in single_unit_chunks))

        overlap_doc = self.document("a b c d e")
        overlap_chunks = chunk_document(
            overlap_doc, max_units=3, overlap_units=2,
            strategy="structure_first_child_v1",
        )
        self.assertEqual([chunk.text for chunk in overlap_chunks],
                         ["a b c", "b c d", "c d e"])
        self.assertTrue(all(chunk.unit_count > 2 for chunk in overlap_chunks))
        for previous, current in zip(overlap_chunks, overlap_chunks[1:]):
            self.assertEqual(previous.text.split()[-2:], current.text.split()[:2])
            self.assertGreater(len(current.text.split()), 2)

    def test_unknown_chunk_strategy_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "strategy"):
            chunk_document(self.document("alpha"), strategy="unknown")

    def test_fixed_window_uses_exact_global_windows_and_excludes_generated_separators(self):
        doc = self.document("# Heading\n\nalpha beta gamma delta")
        heading, paragraph = doc.blocks

        chunks = chunk_document(doc, max_units=3, strategy="fixed_window_v1")

        self.assertEqual([chunk.text for chunk in chunks], [
            "Heading\n\nalpha beta", "gamma delta",
        ])
        self.assertEqual([chunk.unit_count for chunk in chunks], [3, 2])
        self.assertEqual(chunks[0].block_ids, (heading.block_id, paragraph.block_id))
        self.assertEqual(chunks[0].heading_paths, (("Heading",),))
        self.assertEqual(chunks[0].source_spans[0].block_id, heading.block_id)
        span = chunks[0].source_spans[0]
        self.assertEqual(heading.text[span.block_char_start:span.block_char_end], "Heading")
        span = chunks[0].source_spans[1]
        self.assertEqual(paragraph.text[span.block_char_start:span.block_char_end], "alpha beta")
        self.assertNotIn("\n\n", paragraph.text[span.block_char_start:span.block_char_end])

    def test_fixed_window_overlap_progress_and_ids_are_deterministic(self):
        doc = self.document("one two three four five six seven")

        chunks = chunk_document(doc, max_units=3, overlap_units=2,
                                strategy="fixed_window_v1")
        again = chunk_document(doc, max_units=3, overlap_units=2,
                               strategy="fixed_window_v1")

        self.assertEqual([chunk.text for chunk in chunks], [
            "one two three", "two three four", "three four five",
            "four five six", "five six seven",
        ])
        self.assertEqual(chunks, again)
        self.assertEqual([chunk.unit_count for chunk in chunks], [3] * 5)
        self.assertEqual(len({chunk.chunk_id for chunk in chunks}), len(chunks))
        self.assertTrue(all(chunk.strategy == "fixed_window_v1" for chunk in chunks))

    def test_sentence_packing_splits_at_punctuation_and_packs_within_cap(self):
        doc = self.document("One two. Three four! Five six? End seven…")
        chunks = chunk_document(doc, max_units=4, strategy="sentence_packed_heuristic_v1")
        self.assertEqual([chunk.text for chunk in chunks], [
            "One two. Three four!", "Five six? End seven…",
        ])
        self.assertEqual([chunk.unit_count for chunk in chunks], [4, 4])
        self.assertTrue(all(chunk.strategy == "sentence_packed_heuristic_v1" for chunk in chunks))

    def test_sentence_packing_preserves_source_spans_and_deterministic_ids(self):
        doc = self.document("Intro sentence.  Next sentence! Tail.")
        first = chunk_document(doc, max_units=3, strategy="sentence_packed_heuristic_v1")
        again = chunk_document(doc, max_units=3, strategy="sentence_packed_heuristic_v1")
        self.assertEqual(first, again)
        block = doc.blocks[0]
        for chunk in first:
            self.assertEqual(len(chunk.block_ids), 1)
            self.assertEqual(len(chunk.source_spans), 1)
            span, = chunk.source_spans
            self.assertEqual(block.text[span.block_char_start:span.block_char_end], chunk.text)
            self.assertEqual(chunk.heading_paths, ())

    def test_sentence_packing_uses_whole_sentence_suffix_overlap_or_zero(self):
        doc = self.document("A B. C D. E F.")
        overlapped = chunk_document(doc, max_units=4, overlap_units=2,
                                    strategy="sentence_packed_heuristic_v1")
        self.assertEqual([chunk.text for chunk in overlapped], ["A B. C D.", "C D. E F."])
        self.assertTrue(all(chunk.unit_count <= 4 for chunk in overlapped))
        no_fit = chunk_document(doc, max_units=3, overlap_units=1,
                                strategy="sentence_packed_heuristic_v1")
        self.assertEqual([chunk.text for chunk in no_fit], ["A B.", "C D.", "E F."])
        self.assertTrue(all(chunk.unit_count > 1 for chunk in no_fit))

    def test_sentence_packing_falls_back_to_exact_overlapping_windows_for_long_sentence(self):
        doc = self.document("alpha beta gamma delta epsilon")
        chunks = chunk_document(doc, max_units=3, overlap_units=1,
                                strategy="sentence_packed_heuristic_v1")
        self.assertEqual([chunk.text for chunk in chunks], [
            "alpha beta gamma", "gamma delta epsilon",
        ])
        self.assertEqual([chunk.unit_count for chunk in chunks], [3, 3])
        for chunk in chunks:
            span, = chunk.source_spans
            self.assertEqual(doc.blocks[0].text[span.block_char_start:span.block_char_end], chunk.text)

    def test_sentence_strategy_keeps_block_structure_and_heading_provenance(self):
        doc = self.document(
            "# First. Second\n\nProse one. Prose two.\n\n- list one.\n- list two\n\n"
            "```py\ncode one. code two\n```\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n"
        )
        chunks = chunk_document(doc, max_units=2, strategy="sentence_packed_heuristic_v1")
        by_block = {}
        for chunk in chunks:
            self.assertEqual(len(chunk.block_ids), 1)
            by_block.setdefault(chunk.block_ids[0], []).append(chunk)
        self.assertEqual([b.block_type for b in doc.blocks], [
            "heading", "paragraph", "list", "code", "table",
        ])
        heading = doc.blocks[0]
        self.assertTrue(all(chunk.heading_paths == (heading.heading_path,) for chunk in by_block[heading.block_id]))
        self.assertEqual([chunk.text for chunk in by_block[heading.block_id]], ["First. Second"])
        prose = doc.blocks[1]
        self.assertEqual([chunk.text for chunk in by_block[prose.block_id]], [
            "Prose one.", "Prose two."
        ])
        for block in doc.blocks[2:]:
            expected = chunk_document(
                replace(doc, blocks=(block,)), max_units=2,
                strategy="structure_first_child_v1",
            )
            self.assertEqual([chunk.text for chunk in by_block[block.block_id]],
                             [chunk.text for chunk in expected])
            self.assertTrue(all(chunk.unit_count <= 2 for chunk in by_block[block.block_id]))

    def test_sentence_strategy_rejects_unknown_and_keeps_existing_default(self):
        doc = self.document("A B. C D.")
        self.assertEqual(chunk_document(doc), chunk_document(
            doc, strategy="paragraph_aware_window_v2"))
        with self.assertRaisesRegex(ValueError, "Unknown chunking strategy"):
            chunk_document(doc, strategy="not-a-strategy")

if __name__ == "__main__":
    unittest.main()
