"""Transparent BM25 baseline over original TXT paragraphs; no external models."""
from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
import hashlib
import math
from pathlib import Path
import re
import unicodedata
from typing import Protocol


class TextPassage(Protocol):
    """Minimum passage shape required by the BM25 index."""

    passage_id: str
    text: str


@dataclass(frozen=True, slots=True)
class Passage:
    passage_id: str
    source_sha256: str
    source_name: str
    char_start: int
    char_end: int
    text: str

    def to_dict(self):
        return asdict(self)


@dataclass(frozen=True, slots=True)
class SearchHit:
    passage: TextPassage
    score: float

    def to_dict(self):
        return asdict(self)


def tokenize(text: str) -> list[str]:
    """NFC + casefold + Unicode word runs; Vietnamese syllables, not word segmentation."""
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold())


def paragraph_passages(path: str | Path) -> list[Passage]:
    path = Path(path)
    if path.suffix.lower() != ".txt":
        raise ValueError("Original-paragraph baseline supports TXT only")
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    checksum = hashlib.sha256(raw).hexdigest()
    passages: list[Passage] = []
    offset = 0
    start: int | None = None

    def emit(end: int) -> None:
        nonlocal start
        if start is None:
            return
        # Trim outside whitespace, keeping internal CRLF and indentation verbatim.
        left = start
        while left < end and text[left].isspace():
            left += 1
        while end > left and text[end - 1].isspace():
            end -= 1
        if left < end:
            key = hashlib.sha256(f"{checksum}:{left}:{end}".encode()).hexdigest()[:20]
            passages.append(Passage("psg_" + key, checksum, path.name,
                                    left, end, text[left:end]))
        start = None

    for line in text.splitlines(keepends=True):
        if line.strip():
            if start is None:
                start = offset
        else:
            emit(offset)
        offset += len(line)
    emit(len(text))
    return passages


class BM25Index:
    """Educational scoring implementation with positive IDF and binary query weights.

    score = sum IDF(t) * tf*(k1+1)/(tf + k1*(1-b+b*dl/avgdl))
    IDF = log(1+(N-df+0.5)/(df+0.5)).
    """
    def __init__(self, passages: list[TextPassage], k1: float = 1.2, b: float = .75):
        if not math.isfinite(k1) or k1 <= 0 or not math.isfinite(b) or not 0 <= b <= 1:
            raise ValueError("BM25 requires finite k1 > 0 and 0 <= b <= 1")
        if len({p.passage_id for p in passages}) != len(passages):
            raise ValueError("Duplicate passage IDs in index")
        self.passages = tuple(passages)
        self.k1, self.b = k1, b
        self.counts = tuple(Counter(tokenize(p.text)) for p in passages)
        self.lengths = tuple(sum(count.values()) for count in self.counts)
        self.average_length = sum(self.lengths) / len(passages) if passages else 0
        self.document_frequency: Counter[str] = Counter()
        for count in self.counts:
            self.document_frequency.update(count.keys())

    def search(self, query: str, k: int = 5) -> list[SearchHit]:
        if type(k) is not int or k < 1:
            raise ValueError("k must be a positive integer")
        query_terms = set(tokenize(query))
        hits: list[SearchHit] = []
        total = len(self.passages)
        if not self.average_length:
            return []
        for passage, counts, length in zip(self.passages, self.counts, self.lengths):
            score = 0.0
            for term in sorted(query_terms):
                tf = counts.get(term, 0)
                if not tf:
                    continue
                df = self.document_frequency[term]
                idf = math.log1p((total - df + .5) / (df + .5))
                denominator = tf + self.k1 * (1 - self.b + self.b * length / self.average_length)
                score += idf * tf * (self.k1 + 1) / denominator
            if score > 0:
                hits.append(SearchHit(passage=passage, score=score))
        hits.sort(key=lambda hit: (-hit.score, hit.passage.passage_id))
        return hits[:k]