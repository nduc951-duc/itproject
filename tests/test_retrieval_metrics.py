import unittest

from rag_study.chunk_passages import ChunkPassage
from rag_study.retrieval import Passage, SearchHit
from rag_study.retrieval_metrics import evidence_metrics
from rag_study.models import SourceRange


SCHEME = "decoded_text_codepoint_v1"
SOURCE = "a" * 64
OTHER_SOURCE = "b" * 64


def chunk_hit(*ranges, passage_id="chunk", source=SOURCE):
    passage = ChunkPassage(
        passage_id=passage_id, chunk_id="chk_" + passage_id, document_id="doc_a",
        source_name="a.txt", source_sha256=source, coordinate_scheme=SCHEME,
        text="candidate", source_ranges=tuple(ranges), strategy="test", parameters={},
    )
    return SearchHit(passage, 1.0)


def anchor(start, end, *, source=SOURCE, scheme=None):
    value = {"source_sha256": source, "char_start": start, "char_end": end}
    if scheme is not None:
        value["coordinate_scheme"] = scheme
    return value


def score(evidence_sets, hits, *, k=5, version="source_range_coverage_v2"):
    try:
        return evidence_metrics(evidence_sets, hits, k, metric_version=version)
    except (AttributeError, TypeError) as error:
        raise AssertionError(f"metric does not implement the requested range contract: {error}") from error


class MultiRangeMetricTests(unittest.TestCase):
    def test_disjoint_ranges_cover_only_when_union_has_no_gap(self):
        complete = chunk_hit(SourceRange(SOURCE, SCHEME, 10, 15),
                             SourceRange(SOURCE, SCHEME, 15, 20))
        result = score([[anchor(10, 20)]], [complete])
        self.assertEqual(result["evidence_recall"], 1.0)
        gap = chunk_hit(SourceRange(SOURCE, SCHEME, 10, 14),
                        SourceRange(SOURCE, SCHEME, 16, 20))
        result = score([[anchor(10, 20)]], [gap])
        self.assertEqual(result["evidence_recall"], 0.0)
        self.assertEqual(result["all_evidence_success"], 0.0)

    def test_duplicate_and_overlapping_chunk_ranges_do_not_inflate_recall(self):
        repeated = SourceRange(SOURCE, SCHEME, 0, 10)
        hits = [chunk_hit(repeated, passage_id="one"),
                chunk_hit(repeated, passage_id="two"),
                chunk_hit(SourceRange(SOURCE, SCHEME, 0, 8), passage_id="three")]
        result = score([[anchor(0, 10), anchor(20, 30)]], hits, k=3)
        self.assertEqual(result["evidence_recall"], 0.5)
        self.assertEqual(result["all_evidence_success"], 0.0)

    def test_rejects_checksum_and_coordinate_scheme_mismatch(self):
        wrong_scheme = chunk_hit(SourceRange(SOURCE, "byte_offset_v1", 0, 5))
        with self.assertRaisesRegex(ValueError, "coordinate|scheme"):
            score([[anchor(0, 5)]], [wrong_scheme])
        wrong_anchor = anchor(0, 5, scheme="byte_offset_v1")
        with self.assertRaisesRegex(ValueError, "coordinate|scheme"):
            score([[wrong_anchor]], [chunk_hit(SourceRange(SOURCE, SCHEME, 0, 5))])
        inconsistent = chunk_hit(SourceRange(OTHER_SOURCE, SCHEME, 0, 5))
        with self.assertRaisesRegex(ValueError, "checksum|source identity"):
            score([[anchor(0, 5, source=OTHER_SOURCE)]], [inconsistent])
        foreign = chunk_hit(SourceRange(OTHER_SOURCE, SCHEME, 0, 5), source=OTHER_SOURCE)
        self.assertEqual(score([[anchor(0, 5)]], [foreign])["evidence_recall"], 0.0)

    def test_rejects_chunk_passage_with_no_source_ranges(self):
        with self.assertRaisesRegex(ValueError, "empty|source range"):
            score([[anchor(0, 5)]], [chunk_hit()])

    def test_v1_rejects_multirange_hits_to_preserve_historical_contract(self):
        multi = chunk_hit(SourceRange(SOURCE, SCHEME, 0, 5),
                          SourceRange(SOURCE, SCHEME, 10, 15))
        with self.assertRaisesRegex(ValueError, "v1|single|range"):
            score([[anchor(0, 15)]], [multi], version="source_range_coverage_v1")
    def test_paragraph_single_range_metrics_match_v1_fixture(self):
        paragraph = Passage("p1", SOURCE, "a.txt", 10, 20, "ten chars")
        result = score([[anchor(10, 20)]], [SearchHit(paragraph, 2.0)],
                       version="source_range_coverage_v1")
        self.assertEqual(result, {
            "evidence_recall": 1.0,
            "all_evidence_success": 1.0,
            "source_document_recall": 1.0,
            "source_document_rr": 1.0,
        })

    def test_alternative_evidence_sets_keep_or_and_anchor_groups_keep_and(self):
        alternatives = [[anchor(0, 5), anchor(10, 15)], [anchor(20, 25)]]
        result = score(alternatives, [chunk_hit(SourceRange(SOURCE, SCHEME, 20, 25))])
        self.assertEqual(result["evidence_recall"], 1.0)
        self.assertEqual(result["all_evidence_success"], 1.0)


if __name__ == "__main__":
    unittest.main()
