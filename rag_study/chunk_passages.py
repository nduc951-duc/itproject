"""Adapt chunker output into source-aware lexical passages."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import re
from typing import Any

from .models import Chunk, Document, SourceRange
from .source_mapping import COORDINATE_SCHEME, coalesce_source_ranges, project_block_span


_SHA256 = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True, slots=True)
class ChunkPassage:
    passage_id: str
    chunk_id: str
    document_id: str
    source_name: str
    source_sha256: str
    coordinate_scheme: str
    text: str
    source_ranges: tuple[SourceRange, ...]
    strategy: str
    parameters: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["source_ranges"] = [source_range.to_dict() for source_range in self.source_ranges]
        value["parameters"] = dict(self.parameters)
        return value


def _passage_id(document: Document, chunk: Chunk) -> str:
    signature = json.dumps(
        [document.content_sha256, chunk.chunk_id, chunk.strategy, chunk.parameters],
        ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    )
    return "cps_" + hashlib.sha256(signature.encode("utf-8")).hexdigest()[:20]


def chunk_passages(document: Document, chunks: list[Chunk]) -> list[ChunkPassage]:
    """Validate chunk provenance and project Block-local spans to source ranges."""
    if not _SHA256.fullmatch(document.content_sha256):
        raise ValueError("Document content checksum must be lowercase SHA-256")
    if document.document_id != f"doc_{document.content_sha256[:16]}":
        raise ValueError("Document ID does not match its content checksum identity")
    if document.coordinate_scheme != COORDINATE_SCHEME:
        raise ValueError(f"Unsupported document coordinate scheme: {document.coordinate_scheme}")
    if type(document.source_char_length) is not int or document.source_char_length < 0:
        raise ValueError("Document is missing a valid decoded source extent")

    blocks: dict[str, Any] = {}
    for block in document.blocks:
        if block.block_id in blocks:
            raise ValueError(f"Duplicate DocumentBlock ID: {block.block_id}")
        if block.document_id != document.document_id:
            raise ValueError(f"Block belongs to a different document: {block.block_id}")
        blocks[block.block_id] = block

    passages: list[ChunkPassage] = []
    seen_ids: set[str] = set()
    for chunk in chunks:
        if chunk.document_id != document.document_id:
            raise ValueError(f"Chunk belongs to a different document: {chunk.chunk_id}")
        if not chunk.source_spans:
            raise ValueError(f"Chunk has no source spans: {chunk.chunk_id}")

        span_block_ids = tuple(dict.fromkeys(span.block_id for span in chunk.source_spans))
        if span_block_ids != chunk.block_ids:
            raise ValueError(f"Chunk block IDs do not match source spans: {chunk.chunk_id}")

        ranges: list[SourceRange] = []
        text_parts: list[str] = []
        for span in chunk.source_spans:
            block = blocks.get(span.block_id)
            if block is None:
                raise ValueError(f"Chunk references an unknown source Block: {span.block_id}")
            if (span.source_line_start != block.source_line_start
                    or span.source_line_end != block.source_line_end):
                raise ValueError(f"Chunk source line metadata disagrees with Block: {span.block_id}")
            if type(span.block_char_start) is not int or type(span.block_char_end) is not int:
                raise ValueError(f"Chunk span offsets must be integers: {span.block_id}")
            if not 0 <= span.block_char_start < span.block_char_end <= len(block.text):
                raise ValueError(f"Chunk span is outside Block bounds: {span.block_id}")
            text_parts.append(block.text[span.block_char_start:span.block_char_end])
            ranges.extend(project_block_span(
                block.source_map,
                span.block_char_start,
                span.block_char_end,
                block_char_length=len(block.text),
                source_char_length=document.source_char_length,
                source_sha256=document.content_sha256,
                coordinate_scheme=document.coordinate_scheme,
            ))

        reconstructed = "\n\n".join(text_parts)
        if reconstructed != chunk.text:
            raise ValueError(f"Chunk text does not match its source spans: {chunk.chunk_id}")
        passage_id = _passage_id(document, chunk)
        if passage_id in seen_ids:
            raise ValueError(f"Duplicate adapted chunk passage ID: {passage_id}")
        seen_ids.add(passage_id)
        passages.append(ChunkPassage(
            passage_id=passage_id,
            chunk_id=chunk.chunk_id,
            document_id=document.document_id,
            source_name=document.source_name,
            source_sha256=document.content_sha256,
            coordinate_scheme=document.coordinate_scheme,
            text=chunk.text,
            source_ranges=coalesce_source_ranges(ranges),
            strategy=chunk.strategy,
            parameters=dict(chunk.parameters),
        ))
    return passages
