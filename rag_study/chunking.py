from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from .models import Chunk, Document, DocumentBlock, SourceSpan


_WORD = re.compile(r"\S+")
_SENTENCE_END = re.compile(r"[.?!…](?=\s|$)")
SENTENCE_PACKED_OVERLAP_POLICY = (
    "Whole-sentence suffix reuse applies only within prose and heading chunks and "
    "is bounded by overlap_units; no overlap crosses DocumentBlock boundaries or "
    "transitions between sentence-packed chunks and fallback chunks. Realized "
    "sentence overlap is zero when no whole suffix sentence fits the budget and "
    "leaves room for a new sentence. Exact whitespace-unit overlap applies within "
    "oversized-sentence fallback windows and non-prose block-local list/table/code "
    "windows."
)


@dataclass(frozen=True, slots=True)
class _TokenRef:
    block: DocumentBlock
    start: int
    end: int


def chunk_document(
    document: Document,
    max_units: int = 120,
    overlap_units: int = 0,
    *,
    strategy: str = "paragraph_aware_window_v2",
) -> list[Chunk]:
    """Create chunks using a named whitespace-unit window strategy."""
    if max_units < 1:
        raise ValueError("max_units must be at least 1")
    if overlap_units < 0 or overlap_units >= max_units:
        raise ValueError("overlap_units must be between 0 and max_units - 1")
    if strategy not in {
        "paragraph_aware_window_v2", "structure_first_child_v1", "fixed_window_v1",
        "sentence_packed_heuristic_v1",
    }:
        raise ValueError(f"Unknown chunking strategy: {strategy}")

    if strategy == "structure_first_child_v1":
        return _chunk_structure_first(document, max_units, overlap_units)
    if strategy == "sentence_packed_heuristic_v1":
        return _chunk_sentence_packed(document, max_units, overlap_units)

    tokens = [
        _TokenRef(block=block, start=match.start(), end=match.end())
        for block in document.blocks
        for match in _WORD.finditer(block.text)
    ]
    if not tokens:
        return []

    chunks: list[Chunk] = []
    start = 0
    parameters = {"max_units": max_units, "overlap_units": overlap_units}

    while start < len(tokens):
        end = min(start + max_units, len(tokens))
        if strategy == "paragraph_aware_window_v2" and end < len(tokens):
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


def _chunk_sentence_packed(
    document: Document, max_units: int, overlap_units: int
) -> list[Chunk]:
    """Pack heuristic sentences within prose blocks; non-prose blocks use fixed windows.

    Sentence boundaries are `.?!…` followed by whitespace or end of block. This is
    intentionally a simple punctuation heuristic, not a language-aware segmenter.
    Lists, tables, and code retain block-local fixed whitespace windows because
    sentence segmentation does not preserve their semantic structure.
    """
    strategy = "sentence_packed_heuristic_v1"
    parameters = {"max_units": max_units, "overlap_units": overlap_units}
    chunks: list[Chunk] = []

    def append_range(block: DocumentBlock, first: int, last: int, unit_count: int) -> None:
        chunk_index = len(chunks)
        chunk_text = block.text[first:last]
        signature = (
            f"{document.document_id}|{strategy}|{max_units}|{overlap_units}|"
            f"{chunk_index}|{chunk_text}"
        )
        chunk_id = "chk_" + hashlib.sha256(signature.encode("utf-8")).hexdigest()[:16]
        chunks.append(Chunk(
            chunk_id=chunk_id,
            document_id=document.document_id,
            chunk_index=chunk_index,
            text=chunk_text,
            block_ids=(block.block_id,),
            heading_paths=(block.heading_path,) if block.heading_path else (),
            source_spans=(SourceSpan(
                block_id=block.block_id,
                block_char_start=first,
                block_char_end=last,
                source_line_start=block.source_line_start,
                source_line_end=block.source_line_end,
            ),),
            unit_count=unit_count,
            strategy=strategy,
            parameters=parameters,
        ))

    def append_fixed(block: DocumentBlock) -> None:
        tokens = list(_WORD.finditer(block.text))
        start = 0
        while start < len(tokens):
            end = min(start + max_units, len(tokens))
            append_range(block, tokens[start].start(), tokens[end - 1].end(), end - start)
            if end == len(tokens):
                break
            start = end - overlap_units

    for block in document.blocks:
        if block.block_type not in {"paragraph", "heading"}:
            append_fixed(block)
            continue
        matches = list(_WORD.finditer(block.text))
        if not matches:
            continue

        # End a unit at punctuation before following whitespace; unpunctuated tail
        # text is one final sentence. Leading/trailing block whitespace is excluded.
        sentence_ranges: list[tuple[int, int, int]] = []
        sentence_start = matches[0].start()
        token_cursor = 0
        sentence_token_start = 0
        for boundary in _SENTENCE_END.finditer(block.text):
            if boundary.start() < sentence_start:
                continue
            sentence_end = boundary.end()
            while token_cursor < len(matches) and matches[token_cursor].end() <= sentence_end:
                token_cursor += 1
            unit_count = token_cursor - sentence_token_start
            if unit_count:
                sentence_ranges.append((sentence_start, sentence_end, unit_count))
            sentence_token_start = token_cursor
            sentence_start = matches[token_cursor].start() if token_cursor < len(matches) else len(block.text)
        if sentence_token_start < len(matches):
            tail_tokens = matches[sentence_token_start:]
            sentence_ranges.append((tail_tokens[0].start(), tail_tokens[-1].end(), len(tail_tokens)))

        index = 0
        while index < len(sentence_ranges):
            first, last, count = sentence_ranges[index]
            if count > max_units:
                tokens = [token for token in matches if first <= token.start() and token.end() <= last]
                token_start = 0
                while token_start < len(tokens):
                    token_end = min(token_start + max_units, len(tokens))
                    append_range(block, tokens[token_start].start(), tokens[token_end - 1].end(),
                                 token_end - token_start)
                    if token_end == len(tokens):
                        break
                    token_start = token_end - overlap_units
                index += 1
                continue

            pack_start = index
            pack_end = index + 1
            pack_units = count
            while pack_end < len(sentence_ranges):
                next_count = sentence_ranges[pack_end][2]
                if next_count > max_units or pack_units + next_count > max_units:
                    break
                pack_units += next_count
                pack_end += 1
            append_range(block, sentence_ranges[pack_start][0],
                         sentence_ranges[pack_end - 1][1], pack_units)
            if pack_end == len(sentence_ranges):
                break

            # Reuse only a whole-sentence suffix that fits the overlap budget and
            # still leaves room for the first new sentence; otherwise use no overlap.
            suffix_units = 0
            suffix_start = pack_end
            while suffix_start > pack_start and suffix_units + sentence_ranges[suffix_start - 1][2] <= overlap_units:
                suffix_start -= 1
                suffix_units += sentence_ranges[suffix_start][2]
            if (suffix_start < pack_end and pack_end < len(sentence_ranges)
                    and sentence_ranges[pack_end][2] + suffix_units <= max_units):
                index = suffix_start
            else:
                index = pack_end

    return chunks


def _chunk_structure_first(
    document: Document, max_units: int, overlap_units: int
) -> list[Chunk]:
    """Window each block independently; chunks never cross block boundaries."""
    strategy = "structure_first_child_v1"
    parameters = {"max_units": max_units, "overlap_units": overlap_units}
    chunks: list[Chunk] = []

    for block in document.blocks:
        tokens = list(_WORD.finditer(block.text))
        start = 0
        while start < len(tokens):
            end = min(start + max_units, len(tokens))
            first = tokens[start].start()
            last = tokens[end - 1].end()
            chunk_text = block.text[first:last]
            chunk_index = len(chunks)
            signature = (
                f"{document.document_id}|{strategy}|{max_units}|{overlap_units}|"
                f"{chunk_index}|{chunk_text}"
            )
            chunk_id = "chk_" + hashlib.sha256(signature.encode("utf-8")).hexdigest()[:16]
            chunks.append(
                Chunk(
                    chunk_id=chunk_id,
                    document_id=document.document_id,
                    chunk_index=chunk_index,
                    text=chunk_text,
                    block_ids=(block.block_id,),
                    heading_paths=(block.heading_path,) if block.heading_path else (),
                    source_spans=(
                        SourceSpan(
                            block_id=block.block_id,
                            block_char_start=first,
                            block_char_end=last,
                            source_line_start=block.source_line_start,
                            source_line_end=block.source_line_end,
                        ),
                    ),
                    unit_count=end - start,
                    strategy=strategy,
                    parameters=parameters,
                )
            )
            if end >= len(tokens):
                break
            start = end - overlap_units

    return chunks
