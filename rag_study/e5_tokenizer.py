from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.request import urlopen

TOKENIZER_REVISION = "ed97393e42a7c4d4fb3309b29b6c66ae9c241205"
TOKENIZER_SHA256 = "62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626"
TOKENIZER_URL = (
    "https://huggingface.co/intfloat/multilingual-e5-base/resolve/"
    f"{TOKENIZER_REVISION}/tokenizer.json"
)


def verify_tokenizer_asset(path: Path, expected_sha256: str = TOKENIZER_SHA256) -> str:
    """Return a verified tokenizer asset digest or reject the local file."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Tokenizer asset not found: {path}")
    observed = hashlib.sha256(path.read_bytes()).hexdigest()
    if observed != expected_sha256:
        raise ValueError(
            f"Tokenizer asset SHA-256 mismatch: expected {expected_sha256}, got {observed}"
        )
    return observed


def download_tokenizer_asset(path: Path) -> Path:
    """Download only the pinned tokenizer.json file, then verify its digest."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".download")
    try:
        with urlopen(TOKENIZER_URL, timeout=60) as response, temporary.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
        verify_tokenizer_asset(temporary)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


def load_e5_tokenizer(path: Path, expected_sha256: str = TOKENIZER_SHA256):
    """Load the verified local E5 tokenizer without truncation."""
    verify_tokenizer_asset(path, expected_sha256)
    try:
        from tokenizers import Tokenizer
    except ImportError as exc:
        raise RuntimeError(
            "Install the optional tokenizer dependency with: "
            'python -m pip install -e ".[e5-tokenizer]"'
        ) from exc
    tokenizer = Tokenizer.from_file(str(path))
    tokenizer.no_truncation()
    return tokenizer
