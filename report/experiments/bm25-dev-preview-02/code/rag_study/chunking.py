from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from .models import Chunk, Document, DocumentBlock, SourceSpan


_WORD = re.compile(r"\S+")


@dataclass(frozen=True, slots=True)
class _TokenRef:
    block: DocumentBlock
    start: int
    end: int


def chunk_document(
    document: Document,
    max_units: int = 120,
    overlap_units: int = 0,
) -> list[Chunk]:
    """Create a paragraph-aware baseline using whitespace-delimited units."""
    if max_units < 1:
        raise ValueError("max_units must be at least 1")
    if overlap_units < 0 or overlap_units >= max_units:
        raise ValueError("overlap_units must be between 0 and max_units - 1")

    tokens = [
        _TokenRef(block=block, start=match.start(), end=match.end())
        for block in document.blocks
        for match in _WORD.finditer(block.text)
    ]
    if not tokens:
        return []

    chunks: list[Chunk] = []
    start = 0
    strategy = "paragraph_aware_window_v2"
    parameters = {"max_units": max_units, "overlap_units": overlap_units}

    while start < len(tokens):
        end = min(start + max_units, len(tokens))
        if end < len(tokens):
            boundaries = [
                position
                for position in range(start + overlap_units + 1, end + 1)
                if position < len(tokens)
                and tokens[position - 1].block.block_id != tokens[position].block.block_id
            ]
            if boundaries:
                end = max(boundaries)

        selected = tokens[start:end]
        groups: list[tuple[DocumentBlock, int, int]] = []
        for token in selected:
            if groups and groups[-1][0].block_id == token.block.block_id:
                prior_block, first_start, _ = groups[-1]
                groups[-1] = (prior_block, first_start, token.end)
            else:
                groups.append((token.block, token.start, token.end))

        text_parts = [block.text[first:end_offset] for block, first, end_offset in groups]
        chunk_text = "\n\n".join(text_parts)
        block_ids = tuple(dict.fromkeys(block.block_id for block, _, _ in groups))
        heading_paths = tuple(
            dict.fromkeys(block.heading_path for block, _, _ in groups if block.heading_path)
        )
        source_spans = tuple(
            SourceSpan(
                block_id=block.block_id,
                block_char_start=first,
                block_char_end=end_offset,
                source_line_start=block.source_line_start,
                source_line_end=block.source_line_end,
            )
            for block, first, end_offset in groups
        )
        signature = (
            f"{document.document_id}|{strategy}|{max_units}|{overlap_units}|"
            f"{len(chunks)}|{chunk_text}"
        )
        chunk_id = "chk_" + hashlib.sha256(signature.encode("utf-8")).hexdigest()[:16]
        chunks.append(
            Chunk(
                chunk_id=chunk_id,
                document_id=document.document_id,
                chunk_index=len(chunks),
                text=chunk_text,
                block_ids=block_ids,
                heading_paths=heading_paths,
                source_spans=source_spans,
                unit_count=end - start,
                strategy=strategy,
                parameters=parameters,
            )
        )

        if end >= len(tokens):
            break
        start = end - overlap_units

    return chunks