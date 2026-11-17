import hashlib
import tempfile
import unittest
from pathlib import Path

from rag_study.ingest import load_document


class IngestSourceMapTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def load_bytes(self, raw: bytes, suffix: str = ".md"):
        path = self.root / ("source" + suffix)
        path.write_bytes(raw)
        return load_document(path), raw.decode("utf-8-sig")

    def assert_block_is_mapped(self, block, source):
        cursor = 0
        reconstructed = []
        for segment in block.source_map:
            self.assertEqual(segment.block_char_start, cursor)
            block_piece = block.text[segment.block_char_start:segment.block_char_end]
            source_piece = source[segment.source_char_start:segment.source_char_end]
            if segment.kind == "text":
                self.assertEqual(block_piece, source_piece)
            else:
                self.assertEqual(segment.kind, "line_break")
                self.assertEqual(block_piece, "\n")
                self.assertIn(source_piece, ("\n", "\r\n"))
            reconstructed.append(block_piece)
            cursor = segment.block_char_end
        self.assertEqual(cursor, len(block.text))
        self.assertEqual("".join(reconstructed), block.text)

    def test_plain_text_multiline_maps_lf_and_crlf_exactly(self):
        for newline, source_ranges in ((b"\n", ((0, 3), (3, 4), (4, 7))),
                                      (b"\r\n", ((0, 3), (3, 5), (5, 8)))):
            raw = b"one" + newline + b"two"
            document, source = self.load_bytes(raw, ".txt")
            block = document.blocks[0]
            self.assertEqual(block.text, "one\ntwo")
            self.assertEqual(document.coordinate_scheme, "decoded_text_codepoint_v1")
            self.assertEqual(document.source_char_length, len(source))
            self.assertEqual(
                [(s.source_char_start, s.source_char_end) for s in block.source_map],
                list(source_ranges),
            )
            self.assert_block_is_mapped(block, source)

    def test_utf8_bom_is_hashed_but_excluded_from_decoded_offsets(self):
        raw = bytes.fromhex("efbbbf") + b"A" + bytes((13, 10)) + b"B"
        document, source = self.load_bytes(raw, ".txt")
        block = document.blocks[0]
        self.assertEqual(document.content_sha256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(document.source_char_length, len(source))
        self.assertEqual(source, "A" + chr(13) + chr(10) + "B")
        self.assertEqual([(s.source_char_start, s.source_char_end) for s in block.source_map],
                         [(0, 1), (1, 3), (3, 4)])
    def test_heading_maps_title_but_not_hash_prefix_or_closing_marker(self):
        document, source = self.load_bytes(b"# Title ###\r\n")
        block = document.blocks[0]
        self.assertEqual(block.text, "Title")
        self.assertEqual(len(block.source_map), 1)
        segment = block.source_map[0]
        self.assertEqual((segment.block_char_start, segment.block_char_end), (0, 5))
        self.assertEqual((segment.source_char_start, segment.source_char_end), (2, 7))
        self.assertEqual(source[segment.source_char_start:segment.source_char_end], "Title")

    def test_code_fence_markers_are_unmapped_and_body_is_mapped(self):
        raw = b"~~~python\r\n    return 1\r\n~~~\r\n"
        document, source = self.load_bytes(raw)
        block = document.blocks[0]
        self.assertEqual(block.block_type, "code")
        self.assertEqual(block.text, "    return 1")
        self.assert_block_is_mapped(block, source)
        mapped_source = "".join(source[s.source_char_start:s.source_char_end]
                                 for s in block.source_map)
        self.assertEqual(mapped_source, block.text)
        self.assertNotIn("~~~", mapped_source)

    def test_trimmed_whitespace_is_not_mapped(self):
        document, source = self.load_bytes(b"  abc  \r\n", ".txt")
        block = document.blocks[0]
        self.assertEqual(block.text, "abc")
        self.assertEqual((block.source_map[0].source_char_start,
                          block.source_map[-1].source_char_end), (2, 5))
        self.assert_block_is_mapped(block, source)

    def test_table_and_list_content_have_monotonic_maps(self):
        raw = b"| A | B |\r\n| --- | --- |\r\n| x | y |\r\n\r\n- item one\n- item two"
        document, source = self.load_bytes(raw)
        self.assertEqual([block.block_type for block in document.blocks], ["table", "list"])
        for block in document.blocks:
            self.assert_block_is_mapped(block, source)
            starts = [segment.source_char_start for segment in block.source_map]
            self.assertEqual(starts, sorted(starts))

    def test_rejects_unsupported_splitlines_separators(self):
        separators = ("\r", "\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029")
        for separator in separators:
            with self.subTest(codepoint=f"U+{ord(separator):04X}"):
                path = self.root / "unsupported.txt"
                path.write_text("a" + separator + "b", encoding="utf-8", newline="")
                with self.assertRaisesRegex(ValueError, "separator|newline|line ending"):
                    load_document(path)


if __name__ == "__main__":
    unittest.main()
