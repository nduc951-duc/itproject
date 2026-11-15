import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from rag_study.evaluation import validate_evaluation_file


class SourceEvidenceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.corpus = self.root / "corpus"
        self.corpus.mkdir()
        self.raw = "Tiêu đề\r\n\r\nHọc máy học từ dữ liệu.\r\n"
        self.source = self.corpus / "source.txt"
        self.source.write_bytes(self.raw.encode("utf-8"))
        quote = "Học máy học từ dữ liệu."
        self.anchor = dict(source_sha256=hashlib.sha256(self.source.read_bytes()).hexdigest(),
                           char_start=self.raw.index(quote),
                           char_end=self.raw.index(quote) + len(quote),
                           quote=quote)
        self.row = dict(schema_version=2, question_id="q1", question="Học máy học từ đâu?",
                        question_type="direct", group_id="g1", split="dev",
                        answerable=True, reference_answer="Từ dữ liệu.",
                        evidence_sets=[[self.anchor]],
                        review=dict(status="draft", reviewer=None, reviewed_at=None))

    def check(self, rows=None, **kwargs):
        path = self.root / "questions.jsonl"
        path.write_text("\n".join(json.dumps(r, ensure_ascii=False)
                                  for r in (rows if rows is not None else [self.row])),
                        encoding="utf-8")
        return validate_evaluation_file(path, self.corpus, **kwargs)

    def test_v2_anchors_use_original_decoded_text_including_crlf(self):
        self.assertEqual(self.check(), [])

    def test_wrong_offset_is_rejected(self):
        self.anchor["char_start"] += 1
        self.assertTrue(self.check())

    def test_changed_source_hash_is_rejected(self):
        self.source.write_text("Nội dung khác.", encoding="utf-8")
        self.assertTrue(self.check())

    def test_boolean_is_not_a_valid_integer_offset(self):
        self.anchor["char_start"] = True
        self.assertTrue(self.check())

    def test_invalid_alternative_evidence_set_is_rejected(self):
        self.row["evidence_sets"].append([])
        self.assertTrue(self.check())

    def test_multiple_required_evidence_and_alternative_sets_are_valid(self):
        self.row["evidence_sets"] = [[dict(self.anchor), dict(self.anchor)],
                                     [dict(self.anchor)]]
        self.assertEqual(self.check(), [])

    def test_unanswerable_has_no_evidence_sets(self):
        self.row.update(answerable=False, reference_answer=None, evidence_sets=[])
        self.assertEqual(self.check(), [])

    def test_schema_version_must_be_supported(self):
        self.row["schema_version"] = 999
        self.assertTrue(self.check())

    def test_group_cannot_leak_between_splits(self):
        other = dict(self.row, question_id="q2", split="test")
        self.assertTrue(self.check([self.row, other]))

    def test_draft_is_rejected_when_review_is_required(self):
        self.assertTrue(self.check(require_reviewed=True))

    def test_review_requires_reviewer_and_date(self):
        self.row["review"]["status"] = "approved"
        self.assertTrue(self.check())

    def test_approved_review_rejects_non_contract_date_formats(self):
        self.row["review"] = dict(status="approved", reviewer="synthetic-only",
                                  reviewed_at="20261115")
        self.assertTrue(self.check(require_reviewed=True))
        self.row["review"]["reviewed_at"] = "2026-W46-7"
        self.assertTrue(self.check(require_reviewed=True))

    def test_approved_review_rejects_impossible_calendar_date(self):
        self.row["review"] = dict(status="approved", reviewer="synthetic-only",
                                  reviewed_at="2026-02-30")
        self.assertTrue(self.check(require_reviewed=True))

    def test_approved_record_passes_review_gate(self):
        self.row["review"] = dict(status="approved", reviewer="human-checker",
                                  reviewed_at="2026-11-15")
        self.assertEqual(self.check(require_reviewed=True), [])

    def test_v2_requires_corpus_for_anchor_verification(self):
        path = self.root / "no-corpus.jsonl"
        path.write_text(json.dumps(self.row), encoding="utf-8")
        self.assertTrue(validate_evaluation_file(path))


if __name__ == "__main__":
    unittest.main()