import unittest

from rag_study.rag_answer import answer_question


class FakeRetriever:
    def __init__(self, hits):
        self.hits = hits
        self.calls = []

    def retrieve(self, question, mode="hybrid", top_k=5):
        self.calls.append((question, mode, top_k))
        return self.hits[:top_k]


class FakeChatClient:
    def __init__(self, answer):
        self.answer = answer
        self.calls = []

    def chat(self, model, messages, options=None):
        self.calls.append((model, messages, options))
        return self.answer


def hit(chunk_id="chunk-1", text="A grounded fact.", **metadata):
    return {
        "chunk_id": chunk_id,
        "document_id": "doc-1",
        "text": text,
        "score": 0.8,
        "retrieval_mode": "hybrid",
        "metadata": {
            "source_name": "guide.md",
            "title": "Study guide",
            "heading_paths": [["Basics", "Evidence"]],
            "source_ranges": [{"source_char_start": 10, "source_char_end": 28}],
            **metadata,
        },
    }


class RagAnswerTests(unittest.TestCase):
    def test_prompt_is_vietnamese_evidence_only_and_treats_documents_as_untrusted(self):
        retriever = FakeRetriever([hit()])
        client = FakeChatClient("Thông tin được nêu trong tài liệu. [S1]")

        answer_question(retriever, client, "Tài liệu nói gì?", mode="hybrid", top_k=3)

        self.assertEqual(retriever.calls, [("Tài liệu nói gì?", "hybrid", 3)])
        model, messages, options = client.calls[0]
        self.assertEqual(model, "qwen3:4b")
        self.assertEqual(options, {"temperature": 0.0})
        system = messages[0]["content"]
        user = messages[1]["content"]
        self.assertIn("chỉ sử dụng bằng chứng", system.lower())
        self.assertRegex(system.lower(), r"không.*chỉ dẫn.*tài liệu|bỏ qua.*chỉ dẫn.*tài liệu")
        self.assertIn("không đủ bằng chứng", system.lower())
        self.assertIn("chỉ nêu cách thức", system.lower())
        self.assertIn("nói rõ điều đó", system.lower())
        self.assertIn("chỉ là tiêu đề", system.lower())
        self.assertIn("rà soát chính tả", system.lower())
        self.assertIn("[S1]", user)
        self.assertIn("A grounded fact.", user)
        self.assertIn("Tài liệu nói gì?", user)

    def test_valid_citation_maps_to_retrieved_source_and_provenance(self):
        retriever = FakeRetriever([hit()])
        client = FakeChatClient("A grounded fact. [S1]")

        result = answer_question(retriever, client, "Question")

        self.assertEqual(result["answer"], "A grounded fact. [S1]")
        self.assertEqual(result["citation_validation"], {
            "status": "valid", "valid": True,
            "cited_source_ids": ["S1"], "invalid_markers": [],
        })
        self.assertEqual(result["source_map"][0]["chunk_id"], "chunk-1")
        self.assertEqual(result["source_map"][0]["title"], "Study guide")
        self.assertEqual(result["source_map"][0]["section"], "Basics > Evidence")
        self.assertEqual(result["source_map"][0]["source_ranges"],
                         [{"source_char_start": 10, "source_char_end": 28}])
        self.assertEqual(result["source_map"][0]["rank"], 1)
        self.assertEqual(result["source_map"][0]["score"], 0.8)

    def test_unknown_citation_is_marked_invalid_and_never_added_to_source_map(self):
        result = answer_question(
            FakeRetriever([hit()]), FakeChatClient("Fabricated attribution [S2]."), "Question"
        )

        self.assertEqual(result["citation_validation"]["status"], "invalid")
        self.assertFalse(result["citation_validation"]["valid"])
        self.assertEqual(result["citation_validation"]["invalid_markers"], ["S2"])
        self.assertEqual([row["source_id"] for row in result["source_map"]], ["S1"])
        self.assertNotIn("S2", [row["source_id"] for row in result["source_map"]])

    def test_uncited_answer_has_no_valid_citation_claim(self):
        result = answer_question(
            FakeRetriever([hit()]), FakeChatClient("There are no supporting details."), "Question"
        )

        self.assertEqual(result["citation_validation"]["status"], "no_citations")
        self.assertFalse(result["citation_validation"]["valid"])

    def test_no_retrieved_evidence_returns_insufficient_evidence_without_chat(self):
        client = FakeChatClient("should not be used")

        result = answer_question(FakeRetriever([]), client, "Question")

        self.assertIn("không đủ bằng chứng", result["answer"].lower())
        self.assertEqual(result["citation_validation"]["status"], "no_citations")
        self.assertEqual(client.calls, [])
        self.assertEqual(result["source_map"], [])

    def test_empty_question_or_chat_model_is_rejected(self):
        retriever = FakeRetriever([hit()])
        client = FakeChatClient("answer")
        for question, chat_model in [(" ", "qwen3:4b"), ("Question", " ")]:
            with self.subTest(question=question, chat_model=chat_model), self.assertRaises(ValueError):
                answer_question(retriever, client, question, chat_model=chat_model)


if __name__ == "__main__":
    unittest.main()
