import tempfile
import unittest
from pathlib import Path

from rag_study.chunking import chunk_document
from rag_study.ingest import load_document


class ParserEdgeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def doc(self, text):
        path = self.root / "source.md"
        path.write_text(text, encoding="utf-8")
        return load_document(path)

    def test_skipped_heading_level_does_not_become_parent_of_sibling(self):
        doc = self.doc("# Gốc\n\n### Nhánh sâu\n\n## Nhánh mới\n\nĐoạn.")
        self.assertEqual(doc.blocks[-1].heading_path, ("Gốc", "Nhánh mới"))

    def test_siblings_after_skipped_heading_level_do_not_nest(self):
        doc = self.doc("# Gốc\n\n### Một\n\n### Hai\n\nĐoạn.")
        self.assertEqual(doc.blocks[-1].heading_path, ("Gốc", "Hai"))

    def test_hash_in_heading_word_is_preserved(self):
        doc = self.doc("# Ngôn ngữ C#\n")
        self.assertEqual(doc.blocks[0].text, "Ngôn ngữ C#")

    def test_separated_closing_hashes_are_removed(self):
        doc = self.doc("# Tiêu đề ###\n")
        self.assertEqual(doc.blocks[0].text, "Tiêu đề")

    def test_shorter_fence_inside_longer_fence_is_content(self):
        fence = chr(96)
        source = fence * 4 + "\na\n" + fence * 3 + "\nb\n" + fence * 4 + "\n\nSau."
        doc = self.doc(source)
        self.assertEqual(doc.blocks[0].text, "a\n" + fence * 3 + "\nb")
        self.assertEqual(doc.blocks[-1].text, "Sau.")

    def test_fence_with_trailing_text_does_not_close_code(self):
        doc = self.doc("~~~\na\n~~~not-a-close\nb\n~~~\n")
        self.assertEqual(doc.blocks[0].text, "a\n~~~not-a-close\nb")

    def test_code_indentation_is_preserved(self):
        doc = self.doc("~~~python\n    return 1\n~~~\n")
        self.assertEqual(doc.blocks[0].text, "    return 1")

    def test_unclosed_fence_keeps_remaining_content(self):
        doc = self.doc("~~~\na\nb")
        self.assertEqual(len(doc.blocks), 1)
        self.assertEqual(doc.blocks[0].text, "a\nb")

    def test_different_fence_type_is_not_a_closer(self):
        doc = self.doc("~~~\na\n" + chr(96) * 3 + "\nb\n~~~")
        self.assertIn("b", doc.blocks[0].text)

    def test_multiblock_overlap_adds_new_content_every_time(self):
        doc = self.doc("0 1 2\n\n3 4 5 6 7 8 9 10 11")
        chunks = chunk_document(doc, max_units=6, overlap_units=2)
        seen = set()
        for chunk in chunks:
            units = set(chunk.text.split())
            self.assertTrue(units - seen, chunk.text)
            seen.update(units)
        self.assertEqual(seen, {str(i) for i in range(12)})

    def test_overlap_across_blocks_matches_requested_unit_count(self):
        doc = self.doc("0 1 2\n\n3 4 5 6 7 8 9 10 11")
        chunks = chunk_document(doc, max_units=6, overlap_units=2)
        for previous, current in zip(chunks, chunks[1:]):
            self.assertEqual(previous.text.split()[-2:], current.text.split()[:2])

    def test_multiblock_spans_reconstruct_every_chunk(self):
        doc = self.doc("# Gốc\n\nĐoạn một có dấu.\n\nĐoạn hai có nội dung khác.")
        blocks = {block.block_id: block for block in doc.blocks}
        for overlap in (0, 1, 3):
            for chunk in chunk_document(doc, max_units=5, overlap_units=overlap):
                restored = "\n\n".join(
                    blocks[s.block_id].text[s.block_char_start:s.block_char_end]
                    for s in chunk.source_spans
                )
                self.assertEqual(restored, chunk.text)
                self.assertLessEqual(chunk.unit_count, 5)


if __name__ == "__main__":
    unittest.main()