import importlib.util
import tempfile
import unittest
from pathlib import Path


class ProvenanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if importlib.util.find_spec("rag_study.provenance") is None:
            raise AssertionError("Code provenance capture is not implemented")
        from rag_study.provenance import capture_provenance
        cls.capture = staticmethod(capture_provenance)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "rag_study").mkdir()
        self.source = self.root / "rag_study/example.py"
        self.source.write_bytes(b"value = 1\n")
        (self.root / "pyproject.toml").write_bytes(b'[project]\nname="fixture"\n')

    def test_same_code_produces_same_fingerprint(self):
        self.assertEqual(self.capture(self.root)["code_sha256"],
                         self.capture(self.root)["code_sha256"])

    def test_code_change_changes_fingerprint(self):
        old = self.capture(self.root)["code_sha256"]
        self.source.write_bytes(b"value = 2\n")
        self.assertNotEqual(old, self.capture(self.root)["code_sha256"])

    def test_newlines_are_canonicalized_for_code_not_data(self):
        old = self.capture(self.root)["code_sha256"]
        self.source.write_bytes(b"value = 1\r\n")
        self.assertEqual(old, self.capture(self.root)["code_sha256"])

    def test_only_explicit_code_files_are_captured(self):
        (self.root / ".env").write_text("SHOULD_NOT_BE_CAPTURED=example", encoding="utf-8")
        (self.root / "private.txt").write_text("not code", encoding="utf-8")
        result = self.capture(self.root)
        self.assertNotIn(".env", result["code_snapshot"])
        self.assertNotIn("private.txt", result["code_snapshot"])
        self.assertEqual(set(result["code_snapshot"]),
                         {"rag_study/example.py", "pyproject.toml"})
        self.assertIsNone(result["git_commit"])


if __name__ == "__main__":
    unittest.main()