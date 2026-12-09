import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from rag_study.e5_tokenizer import (
    TOKENIZER_SHA256,
    load_e5_tokenizer,
    verify_tokenizer_asset,
)


def write_test_tokenizer(path: Path) -> None:
    data = {
        "version": "1.0",
        "truncation": {
            "max_length": 1,
            "strategy": "LongestFirst",
            "stride": 0,
            "direction": "Right",
        },
        "added_tokens": [],
        "normalizer": None,
        "pre_tokenizer": {"type": "Whitespace"},
        "post_processor": {
            "type": "TemplateProcessing",
            "single": [
                {"SpecialToken": {"id": "[CLS]", "type_id": 0}},
                {"Sequence": {"id": "A", "type_id": 0}},
                {"SpecialToken": {"id": "[SEP]", "type_id": 0}},
            ],
            "pair": [
                {"SpecialToken": {"id": "[CLS]", "type_id": 0}},
                {"Sequence": {"id": "A", "type_id": 0}},
                {"SpecialToken": {"id": "[SEP]", "type_id": 0}},
                {"Sequence": {"id": "B", "type_id": 1}},
                {"SpecialToken": {"id": "[SEP]", "type_id": 1}},
            ],
            "special_tokens": {
                "[CLS]": {"id": "[CLS]", "ids": [3], "tokens": ["[CLS]"]},
                "[SEP]": {"id": "[SEP]", "ids": [4], "tokens": ["[SEP]"]},
            },
        },
        "decoder": None,
        "model": {
            "type": "WordLevel",
            "vocab": {"[UNK]": 0, "hello": 1, "world": 2, "[CLS]": 3, "[SEP]": 4},
            "unk_token": "[UNK]",
        },
    }
    path.write_text(json.dumps(data), encoding="utf-8")


class E5TokenizerAssetTests(unittest.TestCase):
    def test_verifies_asset_digest_and_rejects_modified_file(self):
        with tempfile.TemporaryDirectory() as temp:
            asset = Path(temp) / "tokenizer.json"
            asset.write_text("{}", encoding="utf-8")
            expected = hashlib.sha256(asset.read_bytes()).hexdigest()
            self.assertEqual(verify_tokenizer_asset(asset, expected), expected)
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                verify_tokenizer_asset(asset, TOKENIZER_SHA256)

    def test_missing_optional_dependency_has_clear_install_guidance(self):
        with tempfile.TemporaryDirectory() as temp:
            asset = Path(temp) / "tokenizer.json"
            write_test_tokenizer(asset)
            with patch.dict(sys.modules, {"tokenizers": None}):
                with self.assertRaisesRegex(RuntimeError, r"Install the optional tokenizer dependency"):
                    load_e5_tokenizer(asset, expected_sha256=hashlib.sha256(asset.read_bytes()).hexdigest())

    @unittest.skipUnless(importlib.util.find_spec("tokenizers"), "optional tokenizers extra is not installed")
    def test_loader_disables_truncation_and_adds_bos_eos_when_requested(self):
        with tempfile.TemporaryDirectory() as temp:
            asset = Path(temp) / "tokenizer.json"
            write_test_tokenizer(asset)
            tokenizer = load_e5_tokenizer(asset, expected_sha256=hashlib.sha256(asset.read_bytes()).hexdigest())
            with_specials = tokenizer.encode("hello world", add_special_tokens=True).ids
            without_specials = tokenizer.encode("hello world", add_special_tokens=False).ids
            self.assertEqual(with_specials, [3, 1, 2, 4])
            self.assertEqual(without_specials, [1, 2])


if __name__ == "__main__":
    unittest.main()
