from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class SourceRange:
    source_sha256: str
    coordinate_scheme: str
    char_start: int
    char_end: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class SourceMapSegment:
    block_char_start: int
    block_char_end: int
    source_char_start: int
    source_char_end: int
    kind: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class DocumentBlock:
    block_id: str
    document_id: str
    ordinal: int
    block_type: str
    text: str
    heading_path: tuple[str, ...]
    source_line_start: int
    source_line_end: int
    source_map: tuple[SourceMapSegment, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["heading_path"] = list(self.heading_path)
        value["source_map"] = [segment.to_dict() for segment in self.source_map]
        return value


@dataclass(frozen=True, slots=True)
class Document:
    document_id: str
    source_name: str
    source_format: str
    content_sha256: str
    language: str | None
    converter: str
    blocks: tuple[DocumentBlock, ...]
    coordinate_scheme: str = "decoded_text_codepoint_v1"
    source_char_length: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "document_id": self.document_id,
            "source_name": self.source_name,
            "source_format": self.source_format,
            "content_sha256": self.content_sha256,
            "language": self.language,
            "converter": self.converter,
            "coordinate_scheme": self.coordinate_scheme,
            "source_char_length": self.source_char_length,
            "blocks": [block.to_dict() for block in self.blocks],
        }


@dataclass(frozen=True, slots=True)
class SourceSpan:
    block_id: str
    block_char_start: int
    block_char_end: int
    source_line_start: int
    source_line_end: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class Chunk:
    chunk_id: str
    document_id: str
    chunk_index: int
    text: str
    block_ids: tuple[str, ...]
    heading_paths: tuple[tuple[str, ...], ...]
    source_spans: tuple[SourceSpan, ...]
    unit_count: int
    strategy: str
    parameters: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "document_id": self.document_id,
            "chunk_index": self.chunk_index,
            "text": self.text,
            "block_ids": list(self.block_ids),
            "heading_paths": [list(path) for path in self.heading_paths],
            "source_spans": [span.to_dict() for span in self.source_spans],
            "unit_count": self.unit_count,
            "strategy": self.strategy,
            "parameters": dict(self.parameters),
        }
