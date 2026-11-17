import importlib.util
from dataclasses import replace
import tempfile
import unittest
from pathlib import Path

from rag_study.chunking import chunk_document
from rag_study.ingest import load_document
from rag_study.models import Chunk, SourceSpan


def load_api():
    assert importlib.util.find_spec("rag_study.chunk_passages") is not None, (
        "rag_study.chunk_passages is not implemented"
    )
    from rag_study.chunk_passages import chunk_passages
    return chunk_passages


class ChunkPassageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = "Alpha.\n\nBeta."
        self.path = self.root / "source.md"
        self.path.write_text(self.source, encoding="utf-8", newline="")
        self.document = load_document(self.path)

    def make_chunk(self, *, chunk_id="chk_test", spans=None, text=None):
        blocks = {block.block_id: block for block in self.document.blocks}
        if spans is None:
            spans = tuple(SourceSpan(block.block_id, 0, len(block.text),
                                     block.source_line_start, block.source_line_end)
                          for block in self.document.blocks)
        if text is None:
            text = "\n\n".join(blocks[span.block_id].text for span in spans)
        return Chunk(chunk_id, self.document.document_id, 0, text,
                     tuple(dict.fromkeys(span.block_id for span in spans)), (),
                     tuple(spans), sum(len(blocks[s.block_id].text.split()) for s in spans if s.block_id in blocks),
                     "test_multi_block", {"max_units": 20, "overlap_units": 0})

    def test_chunk_crossing_blocks_keeps_separate_source_ranges(self):
        adapt = load_api()
        chunk = self.make_chunk()
        passage, = adapt(self.document, [chunk])
        self.assertEqual([(r.char_start, r.char_end) for r in passage.source_ranges],
                         [(0, 6), (8, 13)])
        self.assertNotIn((6, 8), [(r.char_start, r.char_end) for r in passage.source_ranges])

    def test_generated_double_newline_has_no_source_range(self):
        adapt = load_api()
        chunk = self.make_chunk()
        passage, = adapt(self.document, [chunk])
        self.assertIn("\n\n", passage.text)
        self.assertEqual(passage.source_ranges[0].char_end, 6)
        self.assertEqual(passage.source_ranges[1].char_start, 8)

    def test_overlap_chunks_retain_duplicate_ranges_without_changing_gold(self):
        adapt = load_api()
        first = self.make_chunk(chunk_id="chk_first")
        second = self.make_chunk(chunk_id="chk_second")
        passages = adapt(self.document, [first, second])
        self.assertEqual(passages[0].source_ranges, passages[1].source_ranges)
        self.assertNotEqual(passages[0].passage_id, passages[1].passage_id)
        self.assertEqual(self.source[0:6], "Alpha.")

    def test_rejects_document_checksum_or_chunk_block_mismatch(self):
        adapt = load_api()
        chunk = self.make_chunk()
        wrong_document = Chunk(chunk.chunk_id, "doc_wrong", chunk.chunk_index,
                               chunk.text, chunk.block_ids, chunk.heading_paths,
                               chunk.source_spans, chunk.unit_count, chunk.strategy,
                               chunk.parameters)
        with self.assertRaisesRegex(ValueError, "document|checksum"):
            adapt(self.document, [wrong_document])
        relabeled_document = replace(self.document, content_sha256="f" * 64)
        with self.assertRaisesRegex(ValueError, "document ID|checksum identity"):
            adapt(relabeled_document, [chunk])
        unknown_span = SourceSpan("unknown:block", 0, 1, 1, 1)
        unknown = self.make_chunk(spans=(unknown_span,), text="x")
        with self.assertRaisesRegex(ValueError, "block|span"):
            adapt(self.document, [unknown])

    def test_chunker_output_adapts_without_reconstructing_offsets_from_lines(self):
        adapt = load_api()
        chunks = chunk_document(self.document, max_units=1, overlap_units=0)
        passages = adapt(self.document, chunks)
        self.assertEqual([p.text for p in passages], [c.text for c in chunks])
        self.assertTrue(all(p.source_ranges for p in passages))


if __name__ == "__main__":
    unittest.main()
