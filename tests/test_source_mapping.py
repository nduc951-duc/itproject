import unittest
import importlib.util

from rag_study import models


def load_api():
    assert hasattr(models, "SourceRange"), "models.SourceRange is not implemented"
    assert hasattr(models, "SourceMapSegment"), "models.SourceMapSegment is not implemented"
    assert importlib.util.find_spec("rag_study.source_mapping") is not None, (
        "rag_study.source_mapping is not implemented"
    )
    from rag_study.source_mapping import (
        coalesce_source_ranges,
        project_block_span,
        validate_source_map,
    )
    return models.SourceRange, models.SourceMapSegment, coalesce_source_ranges, project_block_span, validate_source_map


class SourceMappingTests(unittest.TestCase):
    def test_projects_identity_text_as_same_half_open_range(self):
        SourceRange, Segment, _, project, _ = load_api()
        segments = (Segment(0, 5, 10, 15, "text"),)
        self.assertEqual(
            project(segments, 1, 4, block_char_length=5, source_char_length=20,
                    source_sha256="a" * 64, coordinate_scheme="decoded_text_codepoint_v1"),
            (SourceRange("a" * 64, "decoded_text_codepoint_v1", 11, 14),),
        )

    def test_projects_normalized_lf_to_source_crlf(self):
        SourceRange, Segment, _, project, _ = load_api()
        segments = (
            Segment(0, 3, 0, 3, "text"),
            Segment(3, 4, 3, 5, "line_break"),
            Segment(4, 7, 5, 8, "text"),
        )
        self.assertEqual(
            project(segments, 3, 4, block_char_length=7, source_char_length=8,
                    source_sha256="b" * 64, coordinate_scheme="decoded_text_codepoint_v1"),
            (SourceRange("b" * 64, "decoded_text_codepoint_v1", 3, 5),),
        )

    def test_rejects_unmapped_block_gap_and_invalid_bounds(self):
        _, Segment, _, project, _ = load_api()
        segments = (Segment(0, 2, 0, 2, "text"), Segment(3, 5, 3, 5, "text"))
        with self.assertRaisesRegex(ValueError, "cover|gap|span"):
            project(segments, 1, 4, block_char_length=5, source_char_length=5,
                    source_sha256="c" * 64, coordinate_scheme="decoded_text_codepoint_v1")
        with self.assertRaisesRegex(ValueError, "bounds|range|span"):
            project((Segment(0, 5, 0, 5, "text"),), -1, 1, block_char_length=5, source_char_length=5,
                    source_sha256="c" * 64, coordinate_scheme="decoded_text_codepoint_v1")

    def test_coalesce_rejects_invalid_entries_before_sorting(self):
        _, _, coalesce, _, _ = load_api()
        with self.assertRaisesRegex(ValueError, "range|SourceRange"):
            coalesce([object()])
        malformed = models.SourceRange("a" * 64, "decoded_text_codepoint_v1", "0", 2)
        with self.assertRaisesRegex(ValueError, "range|integer"):
            coalesce([malformed])

    def test_rejects_source_segment_endpoint_beyond_decoded_extent(self):
        _, Segment, _, _, validate = load_api()
        segments = (Segment(0, 2, 2, 4, "text"),)
        with self.assertRaisesRegex(ValueError, "source|extent|bound"):
            validate(segments, block_char_length=2, source_char_length=3,
                     coordinate_scheme="decoded_text_codepoint_v1")

    def test_coalesces_overlap_and_adjacency_without_crossing_source_gaps(self):
        SourceRange, _, coalesce, _, _ = load_api()
        scheme, checksum = "decoded_text_codepoint_v1", "d" * 64
        ranges = (
            SourceRange(checksum, scheme, 0, 3),
            SourceRange(checksum, scheme, 2, 5),
            SourceRange(checksum, scheme, 5, 8),
            SourceRange(checksum, scheme, 9, 12),
        )
        self.assertEqual(coalesce(ranges), (SourceRange(checksum, scheme, 0, 8),
                                             SourceRange(checksum, scheme, 9, 12)))


if __name__ == "__main__":
    unittest.main()
