import typing
import unittest

from rag_study.retrieval import BM25Index, TextPassage


class RetrievalProtocolTests(unittest.TestCase):
    def test_bm25_passage_annotation_resolves_to_shared_protocol(self):
        hints = typing.get_type_hints(BM25Index.__init__)
        self.assertEqual(hints["passages"], list[TextPassage])
