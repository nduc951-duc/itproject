import re
import tempfile
import unittest

from rag_study.chunking import chunk_document
from rag_study.e5_chunking import chunk_document_e5
from rag_study.ingest import load_document


class FakeEncoding:
    def __init__(self, ids):
        self.ids = ids


class FakeTokenizer:
    """Word-count tokenizer with two passage prefix and two special tokens."""
    truncation = None

    def encode(self, text, add_special_tokens=True):
        words = text.split()
        ids = list(range(len(words)))
        return FakeEncoding(([900] if add_special_tokens else []) + ids + ([901] if add_special_tokens else []))

    def get_vocab_size(self, with_added_tokens=True):
        return 1000


class TruncatingFakeTokenizer(FakeTokenizer):
    truncation = {"max_length": 4}

    def encode(self, text, add_special_tokens=True):
        return FakeEncoding(super().encode(text, add_special_tokens).ids[:4])


class VariableCostTokenizer:
    truncation = None
    costs = {"a": 1, "b": 1, "c": 3, "d": 1}

    def encode(self, text, add_special_tokens=True):
        cost = sum(self.costs.get(word, 0) for word in text.split())
        if add_special_tokens:
            cost += 3  # passage prefix plus tokenizer-added special tokens
        return FakeEncoding(list(range(cost)))


class E5ChunkingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = __import__("pathlib").Path(self.temp.name)
        self.tokenizer = FakeTokenizer()

    def document(self, text):
        path = self.root / "source.md"
        path.write_text(text, encoding="utf-8")
        return load_document(path)

    def count_passage(self, text):
        return len(self.tokenizer.encode("passage: " + text, add_special_tokens=True).ids)

    def chunk(self, doc, strategy, cap=6, overlap=1):
        return chunk_document_e5(doc, self.tokenizer, cap, overlap, strategy=strategy)

    def test_all_families_enforce_full_passage_cap_and_unique_namespaced_ids(self):
        doc = self.document("# Topic\n\nalpha beta gamma delta epsilon zeta eta theta")
        strategies = {
            "fixed_window": "fixed_window_e5_v1",
            "paragraph_aware_window": "paragraph_aware_e5_v1",
            "structure_first_child": "structure_first_child_e5_v1",
            "sentence_packed_heuristic": "sentence_packed_heuristic_e5_v1",
        }
        for family, version in strategies.items():
            with self.subTest(family=family):
                chunks = chunk_document_e5(doc, self.tokenizer, 6, 1, strategy=family)
                self.assertTrue(chunks)
                self.assertTrue(all(self.count_passage(c.text) <= 6 for c in chunks))
                self.assertTrue(all(c.unit_count == self.count_passage(c.text) for c in chunks))
                self.assertTrue(all(c.strategy == version for c in chunks))
                self.assertTrue(all(c.parameters["max_tokens"] == 6 for c in chunks))
                self.assertTrue(all(c.parameters["overlap_tokens"] == 1 for c in chunks))
                self.assertTrue(all(version not in old.strategy for old in chunk_document(doc, 3)))
                if family == "fixed_window":
                    self.assertEqual(
                        chunks,
                        chunk_document_e5(doc, self.tokenizer, 6, 1, strategy=version),
                    )

    def test_fixed_windows_span_blocks_without_mapping_generated_separators(self):
        doc = self.document("# Head\n\nalpha beta gamma")
        chunks = self.chunk(doc, "fixed_window", cap=6, overlap=0)
        self.assertEqual(chunks[0].text, "Head\n\nalpha beta")
        self.assertEqual(len(chunks[0].source_spans), 2)
        self.assertNotIn("\n\n", [doc.blocks[0].text[s.block_char_start:s.block_char_end] for s in chunks[0].source_spans])

    def test_structure_first_stays_in_block_and_preserves_heading_path(self):
        doc = self.document("# Heading\n\nalpha beta gamma delta")
        chunks = self.chunk(doc, "structure_first_child", cap=6, overlap=0)
        self.assertTrue(all(len(c.block_ids) == 1 for c in chunks))
        self.assertEqual(chunks[0].heading_paths, (doc.blocks[0].heading_path,))

    def test_sentence_mode_nonprose_blocks_share_chunk_id_sequence(self):
        doc = self.document("```py\nsame code\n```\n\n```py\nsame code\n```\n")
        chunks = self.chunk(doc, "sentence_packed_heuristic", cap=10, overlap=0)
        self.assertEqual([chunk.block_ids for chunk in chunks], [
            (doc.blocks[0].block_id,), (doc.blocks[1].block_id,),
        ])
        self.assertEqual([chunk.chunk_index for chunk in chunks], [0, 1])
        self.assertEqual(len({chunk.chunk_id for chunk in chunks}), 2)

    def test_overlap_counts_content_tokens_and_never_emits_overlap_only_tail(self):
        doc = self.document("one two three four five six")
        chunks = self.chunk(doc, "fixed_window", cap=6, overlap=2)
        self.assertGreaterEqual(len(chunks), 2)
        for prior, current in zip(chunks, chunks[1:]):
            self.assertTrue(current.text)
            shared = [word for word in prior.text.split() if word in current.text.split()]
            self.assertLessEqual(len(shared), 2)
            self.assertGreater(len(current.text.split()), len(shared))

    def test_paragraph_boundary_adjustment_never_emits_only_prior_overlap(self):
        doc = self.document("a b\n\nc d e f")
        chunks = self.chunk(doc, "paragraph_aware_window", cap=6, overlap=1)
        covered = set()
        for chunk_index, chunk in enumerate(chunks):
            current = set()
            block_by_id = {block.block_id: block for block in doc.blocks}
            for span in chunk.source_spans:
                block = block_by_id[span.block_id]
                for match in re.finditer(r"\S+", block.text):
                    if span.block_char_start <= match.start() and match.end() <= span.block_char_end:
                        current.add((span.block_id, match.start(), match.end()))
            if chunk_index:
                self.assertTrue(current - covered, f"chunk contains only prior overlap: {chunk.text!r}")
            covered.update(current)

    def test_fixed_window_drops_overlap_when_it_blocks_next_source_unit(self):
        doc = self.document("a b c d")
        chunks = chunk_document_e5(
            doc, VariableCostTokenizer(), 6, 1, strategy="fixed_window"
        )
        self.assertEqual([chunk.text for chunk in chunks], ["a b", "c", "d"])
        self.assertTrue(all(chunk.unit_count <= 6 for chunk in chunks))

    def test_sentence_family_keeps_whole_sentence_packing_and_falls_back_for_long_sentence(self):
        doc = self.document("One two. Three four. Five six seven eight nine.")
        chunks = self.chunk(doc, "sentence_packed_heuristic", cap=7, overlap=1)
        self.assertTrue(all(self.count_passage(c.text) <= 7 for c in chunks))
        self.assertTrue(any("One two. Three four." in c.text for c in chunks))
        self.assertEqual(" ".join(w for c in chunks for w in c.text.split()).count("One"), 1)

    def test_unicode_ranges_reconstruct_exact_chunk_source_text_and_ids_are_deterministic(self):
        doc = self.document("Tiếng Việt — máy học và AI.")
        first = self.chunk(doc, "structure_first_child", cap=20, overlap=0)
        again = self.chunk(doc, "structure_first_child", cap=20, overlap=0)
        self.assertEqual(first, again)
        span, = first[0].source_spans
        self.assertEqual(doc.blocks[0].text[span.block_char_start:span.block_char_end], first[0].text)
        self.assertNotEqual(first[0].chunk_id, chunk_document(doc, 20)[0].chunk_id)

    def test_empty_documents_and_blocks_are_skipped(self):
        self.assertEqual(self.chunk(self.document(""), "fixed_window"), [])
        doc = self.document("visible")
        from dataclasses import replace
        doc = replace(doc, blocks=(replace(doc.blocks[0], block_id="empty", text=" \n "), doc.blocks[0]))
        self.assertEqual([c.text for c in self.chunk(doc, "structure_first_child", cap=10)], ["visible"])

    def test_oversized_single_whitespace_unit_fails_instead_of_exceeding_cap(self):
        doc = self.document("unrepresentable")
        with self.assertRaisesRegex(ValueError, "single whitespace unit.*max_tokens"):
            self.chunk(doc, "fixed_window", cap=3)

    def test_invalid_caps_and_strategy_are_rejected(self):
        doc = self.document("one two")
        for cap in (0, 513):
            with self.assertRaises(ValueError):
                chunk_document_e5(doc, self.tokenizer, cap)
        with self.assertRaisesRegex(ValueError, "strategy"):
            self.chunk(doc, "unknown")

    def test_rejects_tokenizer_with_truncation_enabled(self):
        doc = self.document("one two three four five six")
        with self.assertRaisesRegex(ValueError, "truncation"):
            chunk_document_e5(doc, TruncatingFakeTokenizer(), 6, strategy="fixed_window")

    def test_whitespace_chunker_golden_output_is_unchanged(self):
        doc = self.document("# Topic\n\nalpha beta gamma delta epsilon")
        chunks = chunk_document(doc, max_units=3, overlap_units=1)
        self.assertEqual([c.text for c in chunks], ["Topic\n\nalpha beta", "beta gamma delta", "delta epsilon"])
        self.assertEqual([c.strategy for c in chunks], ["paragraph_aware_window_v2"] * 3)


if __name__ == "__main__":
    unittest.main()
