import hashlib
import importlib.util
import math
import tempfile
import unittest
import unicodedata
from pathlib import Path


class RetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # First run must fail on the missing capability, not an import error.
        if importlib.util.find_spec("rag_study.retrieval") is None:
            raise AssertionError("BM25 retrieval module is not implemented")
        if importlib.util.find_spec("rag_study.retrieval_metrics") is None:
            raise AssertionError("Source-aware retrieval metrics are not implemented")
        from rag_study.retrieval import Passage, SearchHit, BM25Index, paragraph_passages, tokenize
        from rag_study.retrieval_metrics import evidence_metrics
        cls.Passage = Passage
        cls.SearchHit = SearchHit
        cls.BM25Index = BM25Index
        cls.paragraph_passages = staticmethod(paragraph_passages)
        cls.tokenize = staticmethod(tokenize)
        cls.evidence_metrics = staticmethod(evidence_metrics)

    def passage(self, key, text, checksum="a" * 64, start=0):
        return self.Passage(key, checksum, "source.txt", start, start + len(text), text)

    def hit(self, start, end, checksum="a" * 64, key=None):
        p = self.passage(key or f"p-{start}-{end}", "x" * (end-start), checksum, start)
        return self.SearchHit(passage=p, score=1.0)

    def anchor(self, start, end, checksum="a" * 64):
        return dict(source_sha256=checksum, char_start=start, char_end=end, quote="x" * (end-start))

    def test_bm25_matches_hand_calculated_tf_and_idf(self):
        index = self.BM25Index([self.passage("a", "a a"),
                                self.passage("b", "a b"), self.passage("c", "c c")])
        hits = index.search("a", k=3)
        self.assertEqual([h.passage.passage_id for h in hits], ["a", "b"])
        self.assertAlmostEqual(hits[0].score, math.log(1.6) * (2 * 2.2) / (2 + 1.2))
        self.assertAlmostEqual(hits[1].score, math.log(1.6))

    def test_repeated_query_terms_have_binary_weight(self):
        index = self.BM25Index([self.passage("a", "dữ liệu")])
        self.assertEqual(index.search("dữ"), index.search("dữ dữ"))

    def test_unicode_normalization_and_casefold(self):
        self.assertEqual(self.tokenize("DỮ LIỆU"), self.tokenize(unicodedata.normalize("NFD", "dữ liệu")))

    def test_no_match_returns_no_zero_score_fillers(self):
        index = self.BM25Index([self.passage("a", "học máy")])
        self.assertEqual(index.search("zzz"), [])
        self.assertEqual(index.search("..."), [])

    def test_equal_scores_have_deterministic_tie_break(self):
        index = self.BM25Index([self.passage("b", "học"), self.passage("a", "học")])
        self.assertEqual([h.passage.passage_id for h in index.search("học", 2)], ["a", "b"])

    def test_empty_index_is_valid_and_returns_no_hits(self):
        self.assertEqual(self.BM25Index([]).search("học"), [])

    def test_invalid_bm25_parameters_are_rejected(self):
        for k1, b in [(0, .75), (-1, .75), (1.2, -1), (1.2, 2), (float("nan"), .75)]:
            with self.subTest(k1=k1, b=b), self.assertRaises(ValueError):
                self.BM25Index([], k1=k1, b=b)

    def test_duplicate_passage_ids_are_rejected(self):
        p = self.passage("a", "học")
        with self.assertRaises(ValueError):
            self.BM25Index([p, p])

    def test_k_must_be_a_positive_integer(self):
        index = self.BM25Index([])
        for k in (0, -1, True, 1.5):
            with self.subTest(k=k), self.assertRaises(ValueError):
                index.search("học", k=k)

    def test_paragraph_ranges_preserve_original_crlf_and_repeated_text(self):
        raw = "Tiêu đề\r\n\r\nLặp lại.\r\nDòng hai.\r\n\r\nLặp lại.\r\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "source.txt"
            path.write_bytes(raw.encode("utf-8"))
            passages = self.paragraph_passages(path)
            self.assertEqual(len(passages), 3)
            self.assertEqual(len({p.passage_id for p in passages}), 3)
            for p in passages:
                self.assertEqual(raw[p.char_start:p.char_end], p.text)
                self.assertEqual(p.source_sha256, hashlib.sha256(path.read_bytes()).hexdigest())

    def test_partial_overlap_does_not_count_as_complete_evidence(self):
        result = self.evidence_metrics([[self.anchor(0, 10)]], [self.hit(0, 5)], 1)
        self.assertEqual(result["evidence_recall"], 0)
        self.assertEqual(result["all_evidence_success"], 0)
        self.assertEqual(result["source_document_recall"], 1)

    def test_adjacent_retrieved_spans_can_jointly_cover_an_anchor(self):
        result = self.evidence_metrics([[self.anchor(0, 10)]],
                                       [self.hit(0, 5), self.hit(5, 10)], 2)
        self.assertEqual(result["evidence_recall"], 1)
        self.assertEqual(result["all_evidence_success"], 1)

    def test_gap_between_spans_is_not_full_coverage(self):
        result = self.evidence_metrics([[self.anchor(0, 10)]],
                                       [self.hit(0, 4), self.hit(5, 10)], 2)
        self.assertEqual(result["evidence_recall"], 0)

    def test_duplicate_hits_do_not_inflate_evidence_recall(self):
        result = self.evidence_metrics([[self.anchor(0, 5), self.anchor(10, 15)]],
                                       [self.hit(0, 5), self.hit(0, 5)], 2)
        self.assertEqual(result["evidence_recall"], .5)

    def test_alternative_complete_evidence_set_is_sufficient(self):
        sets = [[self.anchor(0, 5), self.anchor(10, 15)],
                [self.anchor(20, 25)]]
        result = self.evidence_metrics(sets, [self.hit(20, 25)], 1)
        self.assertEqual(result["all_evidence_success"], 1)
        self.assertEqual(result["evidence_recall"], 1)

    def test_top_k_cutoff_is_applied(self):
        result = self.evidence_metrics([[self.anchor(0, 5)]],
                                       [self.hit(8, 10), self.hit(0, 5)], 1)
        self.assertEqual(result["evidence_recall"], 0)

    def test_wrong_source_does_not_cover_evidence(self):
        result = self.evidence_metrics([[self.anchor(0, 5)]],
                                       [self.hit(0, 5, "b" * 64)], 1)
        self.assertEqual(result["source_document_recall"], 0)
        self.assertEqual(result["evidence_recall"], 0)

    def test_document_rr_is_explicitly_document_level(self):
        result = self.evidence_metrics([[self.anchor(10, 15)]],
                                       [self.hit(0, 5, "b" * 64), self.hit(0, 5)], 2)
        self.assertEqual(result["source_document_rr"], .5)
        self.assertEqual(result["evidence_recall"], 0)

    def test_unanswerable_is_excluded_from_relevance_metrics(self):
        result = self.evidence_metrics([], [], 5)
        self.assertTrue(all(value is None for value in result.values()))


if __name__ == "__main__":
    unittest.main()