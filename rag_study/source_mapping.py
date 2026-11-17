"""Typed source-coordinate validation and projection for normalized blocks."""
from __future__ import annotations

from collections.abc import Iterable, Sequence

from .models import SourceMapSegment, SourceRange


COORDINATE_SCHEME = "decoded_text_codepoint_v1"


def coalesce_source_ranges(ranges: Iterable[SourceRange]) -> tuple[SourceRange, ...]:
    """Merge overlapping or adjacent ranges without crossing source identities."""
    candidates = tuple(ranges)
    for item in candidates:
        if not isinstance(item, SourceRange):
            raise ValueError("Source ranges must contain SourceRange values")
        if (type(item.char_start) is not int or type(item.char_end) is not int
                or item.char_start < 0 or item.char_end <= item.char_start):
            raise ValueError("Source ranges must be non-empty, non-negative half-open ranges")
        if not isinstance(item.source_sha256, str) or not item.source_sha256:
            raise ValueError("Source ranges require a source checksum")
        if not isinstance(item.coordinate_scheme, str) or not item.coordinate_scheme:
            raise ValueError("Source ranges require a coordinate scheme")
    ordered = sorted(candidates, key=lambda item: (
        item.source_sha256, item.coordinate_scheme, item.char_start, item.char_end
    ))
    merged: list[SourceRange] = []
    for item in ordered:
        if merged:
            prior = merged[-1]
            same_coordinate = (
                prior.source_sha256 == item.source_sha256
                and prior.coordinate_scheme == item.coordinate_scheme
            )
            if same_coordinate and item.char_start <= prior.char_end:
                merged[-1] = SourceRange(
                    prior.source_sha256, prior.coordinate_scheme, prior.char_start,
                    max(prior.char_end, item.char_end),
                )
                continue
        merged.append(item)
    return tuple(merged)


def validate_source_map(
    segments: Sequence[SourceMapSegment],
    *,
    block_char_length: int,
    source_char_length: int,
    coordinate_scheme: str,
) -> None:
    """Validate complete Block coverage and every Block/source extent."""
    if coordinate_scheme != COORDINATE_SCHEME:
        raise ValueError(f"Unsupported source coordinate scheme: {coordinate_scheme}")
    if type(block_char_length) is not int or block_char_length < 0:
        raise ValueError("Block extent must be a non-negative integer")
    if type(source_char_length) is not int or source_char_length < 0:
        raise ValueError("Source extent must be a non-negative integer")
    if block_char_length == 0:
        if segments:
            raise ValueError("Empty Block cannot have source-map segments")
        return
    if not segments:
        raise ValueError("Source map is missing for non-empty Block")

    block_cursor = 0
    prior_source_end = -1
    for segment in segments:
        if not isinstance(segment, SourceMapSegment):
            raise ValueError("Source map contains an invalid segment")
        values = (segment.block_char_start, segment.block_char_end,
                  segment.source_char_start, segment.source_char_end)
        if any(type(value) is not int for value in values):
            raise ValueError("Source-map endpoints must be integers")
        bs, be, ss, se = values
        if not (0 <= bs < be <= block_char_length):
            raise ValueError("Block source-map endpoint is outside Block extent")
        if not (0 <= ss < se <= source_char_length):
            raise ValueError("Source-map endpoint is outside decoded source extent")
        if bs != block_cursor:
            raise ValueError("Source map must cover every Block character without gaps or overlaps")
        if ss < prior_source_end:
            raise ValueError("Source-map source ranges must be monotonic and non-overlapping")
        block_width, source_width = be - bs, se - ss
        if segment.kind == "text":
            if block_width != source_width:
                raise ValueError("Text source-map segments must be 1:1")
        elif segment.kind == "line_break":
            if block_width != 1 or source_width not in (1, 2):
                raise ValueError("Line-break segments map one Block LF to source LF or CRLF")
        else:
            raise ValueError(f"Unsupported source-map segment kind: {segment.kind}")
        block_cursor = be
        prior_source_end = se
    if block_cursor != block_char_length:
        raise ValueError("Source map does not cover the full Block text")


def project_block_span(
    segments: Sequence[SourceMapSegment],
    start: int,
    end: int,
    *,
    block_char_length: int,
    source_char_length: int,
    source_sha256: str,
    coordinate_scheme: str,
) -> tuple[SourceRange, ...]:
    """Project a Block-local half-open span into validated source ranges."""
    validate_source_map(
        segments,
        block_char_length=block_char_length,
        source_char_length=source_char_length,
        coordinate_scheme=coordinate_scheme,
    )
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= block_char_length:
        raise ValueError("Requested Block span is outside Block bounds or empty")
    if not source_sha256:
        raise ValueError("Source checksum is required for projection")

    projected: list[SourceRange] = []
    for segment in segments:
        left = max(start, segment.block_char_start)
        right = min(end, segment.block_char_end)
        if left >= right:
            continue
        if segment.kind == "text":
            source_left = segment.source_char_start + (left - segment.block_char_start)
            source_right = segment.source_char_start + (right - segment.block_char_start)
        else:
            # A line-break segment has exactly one Block character, so any
            # integer span intersection includes the full source LF or CRLF.
            source_left, source_right = segment.source_char_start, segment.source_char_end
        projected.append(SourceRange(source_sha256, coordinate_scheme, source_left, source_right))
    if not projected:
        raise ValueError("Block span did not project to any source range")
    return coalesce_source_ranges(projected)
