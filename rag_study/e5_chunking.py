"""Token-budget chunking measured with the pinned multilingual E5 tokenizer.

Every candidate is measured as ``encode("passage: " + text, special tokens on)``
without truncation. ``overlap_tokens`` budgets repeated source content encodings
without the passage prefix or special tokens; whitespace and sentence boundaries
can therefore make the realized overlap smaller than the requested budget.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from .e5_tokenizer import TOKENIZER_REVISION, TOKENIZER_SHA256
from .models import Chunk, Document, DocumentBlock, SourceSpan

_WORD = re.compile(r"\S+")
_SENTENCE_END = re.compile(r"[.?!…](?=\s|$)")
_PREFIX = "passage: "
_STRATEGIES = {
    "fixed_window": "fixed_window_e5_v1",
    "paragraph_aware_window": "paragraph_aware_e5_v1",
    "structure_first_child": "structure_first_child_e5_v1",
    "sentence_packed_heuristic": "sentence_packed_heuristic_e5_v1",
}


@dataclass(frozen=True, slots=True)
class _Ref:
    block: DocumentBlock
    start: int
    end: int


def _encode(tokenizer, text: str, *, special: bool = True) -> list[int]:
    """Call the tokenizers API explicitly so tokenizer truncation stays disabled."""
    return tokenizer.encode(text, add_special_tokens=special).ids


def _render(refs: list[_Ref]) -> tuple[str, tuple[str, ...], tuple[tuple[str, ...], ...], tuple[SourceSpan, ...]]:
    groups: list[tuple[DocumentBlock, int, int]] = []
    for ref in refs:
        if groups and groups[-1][0].block_id == ref.block.block_id:
            prior, first, _ = groups[-1]
            groups[-1] = prior, first, ref.end
        else:
            groups.append((ref.block, ref.start, ref.end))
    text = "\n\n".join(block.text[first:last] for block, first, last in groups)
    block_ids = tuple(dict.fromkeys(block.block_id for block, _, _ in groups))
    paths = tuple(dict.fromkeys(block.heading_path for block, _, _ in groups if block.heading_path))
    spans = tuple(SourceSpan(block.block_id, first, last, block.source_line_start,
                             block.source_line_end) for block, first, last in groups)
    return text, block_ids, paths, spans


def _source_content_count(tokenizer, refs: list[_Ref]) -> int:
    # Measure exactly the repeated text as rendered, with neither the passage
    # prefix nor special tokens. Source spans still exclude generated separators.
    text, *_ = _render(refs)
    return len(_encode(tokenizer, text, special=False))


def chunk_document_e5(
    document: Document,
    tokenizer,
    max_tokens: int,
    overlap_tokens: int = 0,
    *,
    strategy: str = "paragraph_aware_window",
) -> list[Chunk]:
    """Chunk a document under a measured E5 passage-token budget.

    ``max_tokens`` includes the literal ``passage: `` prefix and tokenizer-added
    special tokens and is capped at the model limit of 512. ``strategy`` names one
    of the four families: fixed_window, paragraph_aware_window,
    structure_first_child, or sentence_packed_heuristic. Stable IDs are scoped by
    the pinned tokenizer revision and asset SHA-256.
    """
    if not isinstance(max_tokens, int) or max_tokens < 1 or max_tokens > 512:
        raise ValueError("max_tokens must be between 1 and the E5 limit of 512")
    if not isinstance(overlap_tokens, int) or overlap_tokens < 0 or overlap_tokens >= max_tokens:
        raise ValueError("overlap_tokens must be between 0 and max_tokens - 1")
    strategy = next((family for family, version in _STRATEGIES.items()
                     if strategy == version), strategy)
    if strategy not in _STRATEGIES:
        raise ValueError(f"Unknown E5 chunking strategy: {strategy}")
    if not hasattr(tokenizer, "truncation"):
        raise ValueError("Tokenizer must expose truncation state; use an untruncated E5 tokenizer")
    if tokenizer.truncation is not None:
        raise ValueError("Tokenizer truncation must be disabled for E5 chunking")

    refs_by_block = {
        block.block_id: [_Ref(block, m.start(), m.end()) for m in _WORD.finditer(block.text)]
        for block in document.blocks
    }
    if strategy == "structure_first_child":
        refs = [ref for block in document.blocks for ref in refs_by_block[block.block_id]]
        regions = [[ref for ref in refs_by_block[b.block_id]] for b in document.blocks]
        chunks = _window_chunks(document, tokenizer, regions, max_tokens, overlap_tokens,
                                _STRATEGIES[strategy], block_local=True)
    elif strategy == "sentence_packed_heuristic":
        chunks = _sentence_chunks(document, tokenizer, refs_by_block, max_tokens, overlap_tokens)
    else:
        refs = [ref for block in document.blocks for ref in refs_by_block[block.block_id]]
        chunks = _window_chunks(document, tokenizer, [refs], max_tokens, overlap_tokens,
                                _STRATEGIES[strategy],
                                paragraph_aware=(strategy == "paragraph_aware_window"))
    return chunks


def _window_chunks(document, tokenizer, regions, max_tokens, overlap_tokens, strategy,
                   *, block_local=False, paragraph_aware=False, into=None):
    chunks: list[Chunk] = [] if into is None else into
    for region in regions:
        start = 0
        covered_refs: set[tuple[str, int, int]] = set()
        while start < len(region):
            end = start
            while end < len(region):
                candidate = region[start:end + 1]
                text, *_ = _render(candidate)
                if len(_encode(tokenizer, _PREFIX + text)) > max_tokens:
                    break
                end += 1
            if end == start:
                unit = region[start]
                raise ValueError(
                    f"single whitespace unit {unit.block.text[unit.start:unit.end]!r} "
                    f"plus passage prefix/special tokens exceeds max_tokens={max_tokens}"
                )
            # Paragraph-aware windows may end at a block boundary, if one exists
            # among the fitting candidates. This does not extend beyond the cap.
            if paragraph_aware and end < len(region):
                boundaries = [i for i in range(start + 1, end)
                              if region[i - 1].block.block_id != region[i].block.block_id
                              and any((ref.block.block_id, ref.start, ref.end) not in covered_refs
                                      for ref in region[start:i])]
                if boundaries:
                    end = boundaries[-1]
            selected = region[start:end]
            _append_chunk(chunks, document, tokenizer, selected, max_tokens,
                          overlap_tokens, strategy)
            covered_refs.update((ref.block.block_id, ref.start, ref.end) for ref in selected)
            if end == len(region):
                break
            # Select the longest source suffix fitting the content-token overlap.
            next_start = end
            if overlap_tokens:
                suffix_start = end
                while suffix_start > start:
                    trial = region[suffix_start - 1:end]
                    if _source_content_count(tokenizer, trial) > overlap_tokens:
                        break
                    suffix_start -= 1
                # A fitting overlap suffix is useful only if it leaves room for
                # the first source unit beyond the previous window. Trim it until
                # that new unit fits, otherwise continue without overlap.
                while suffix_start < end:
                    next_window = region[suffix_start:end + 1]
                    text, *_ = _render(next_window)
                    if len(_encode(tokenizer, _PREFIX + text)) <= max_tokens:
                        break
                    suffix_start += 1
                if suffix_start < end and suffix_start < len(region):
                    next_start = suffix_start
            if next_start <= start:  # Guarantee progress even with unusual tokenizers.
                next_start = end
            start = next_start
    return chunks


def _sentence_chunks(document, tokenizer, refs_by_block, max_tokens, overlap_tokens):
    strategy = _STRATEGIES["sentence_packed_heuristic"]
    chunks: list[Chunk] = []
    for block in document.blocks:
        refs = refs_by_block[block.block_id]
        if not refs:
            continue
        if block.block_type not in {"paragraph", "heading"}:
            _window_chunks(document, tokenizer, [refs], max_tokens, overlap_tokens,
                           strategy, block_local=True, into=chunks)
            continue
        sentence_ranges: list[list[_Ref]] = []
        cursor = 0
        for boundary in _SENTENCE_END.finditer(block.text):
            last = cursor
            while last < len(refs) and refs[last].end <= boundary.end():
                last += 1
            if last > cursor:
                sentence_ranges.append(refs[cursor:last])
                cursor = last
        if cursor < len(refs):
            sentence_ranges.append(refs[cursor:])
        index = 0
        while index < len(sentence_ranges):
            end = index
            selected: list[_Ref] = []
            while end < len(sentence_ranges):
                candidate = selected + sentence_ranges[end]
                text, *_ = _render(candidate)
                if len(_encode(tokenizer, _PREFIX + text)) > max_tokens:
                    break
                selected = candidate
                end += 1
            if end == index:  # A sentence cannot fit: use exact whitespace windows.
                _window_chunks(document, tokenizer, [sentence_ranges[index]], max_tokens,
                               overlap_tokens, strategy, block_local=True, into=chunks)
                index += 1
                continue
            _append_chunk(chunks, document, tokenizer, selected, max_tokens,
                          overlap_tokens, strategy)
            if end == len(sentence_ranges):
                break
            # Reuse whole sentence suffixes only when they fit and leave room for
            # at least one new sentence within the passage-token cap.
            suffix_start = end
            suffix: list[_Ref] = []
            while suffix_start > index:
                trial = sentence_ranges[suffix_start - 1] + suffix
                if _source_content_count(tokenizer, trial) > overlap_tokens:
                    break
                suffix = trial
                suffix_start -= 1
            if suffix and suffix_start < end:
                candidate = suffix + sentence_ranges[end]
                text, *_ = _render(candidate)
                index = suffix_start if len(_encode(tokenizer, _PREFIX + text)) <= max_tokens else end
            else:
                index = end
    return chunks


def _append_chunk(chunks, document, tokenizer, refs, max_tokens, overlap_tokens, strategy):
    text, block_ids, heading_paths, spans = _render(refs)
    token_count = len(_encode(tokenizer, _PREFIX + text))
    if token_count > max_tokens:
        raise AssertionError("internal error: E5 passage chunk exceeded max_tokens")
    index = len(chunks)
    signature = (f"{document.document_id}|{strategy}|{max_tokens}|{overlap_tokens}|"
                 f"{TOKENIZER_REVISION}|{TOKENIZER_SHA256}|{index}|{text}")
    chunk_id = "chk_" + hashlib.sha256(signature.encode("utf-8")).hexdigest()[:16]
    chunks.append(Chunk(
        chunk_id=chunk_id, document_id=document.document_id, chunk_index=index,
        text=text, block_ids=block_ids, heading_paths=heading_paths, source_spans=spans,
        unit_count=token_count, strategy=strategy,
        parameters={"max_tokens": max_tokens, "overlap_tokens": overlap_tokens},
    ))
