import importlib.util
import tempfile
import unittest
from pathlib import Path


class FrozenArtifactTests(unittest.TestCase):
    def test_existing_edited_annotation_is_never_silently_overwritten(self):
        spec = importlib.util.find_spec("rag_study.pilot_artifacts")
        self.assertIsNotNone(spec, "Need frozen artifact protection before rebuilding labels")
        from rag_study.pilot_artifacts import write_frozen
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "questions.jsonl"
            write_frozen(path, b'{"review":"approved"}\n')
            write_frozen(path, b'{"review":"approved"}\n')
            with self.assertRaises(ValueError):
                write_frozen(path, b'{"review":"draft"}\n')
            self.assertIn(b"approved", path.read_bytes())


if __name__ == "__main__":
    unittest.main()