"""Source-range retrieval metrics independent of Chunk IDs."""
from __future__ import annotations

import re
from typing import Any

from .models import SourceRange
from .retrieval import SearchHit
from .source_mapping import COORDINATE_SCHEME, coalesce_source_ranges


METRIC_NAMES = ("evidence_recall", "all_evidence_success",
                "source_document_recall", "source_document_rr")
METRIC_VERSIONS = frozenset(("source_range_coverage_v1", "source_range_coverage_v2"))
_SHA256 = re.compile(r"[0-9a-f]{64}")


def _passage_ranges(passage: Any, coordinate_scheme: str) -> tuple[SourceRange, ...]:
    declared_source = getattr(passage, "source_sha256", None)
    if not isinstance(declared_source, str) or not _SHA256.fullmatch(declared_source):
        raise ValueError("Passage must declare a valid source SHA-256")
    declared_scheme = getattr(passage, "coordinate_scheme", coordinate_scheme)
    if declared_scheme != coordinate_scheme:
        raise ValueError("Passage coordinate scheme does not match metric coordinate scheme")

    if hasattr(passage, "source_ranges"):
        values = passage.source_ranges
        if not isinstance(values, (tuple, list)):
            raise ValueError("Passage source_ranges must be a list or tuple")
        ranges = tuple(values)
        if not ranges:
            raise ValueError("Non-empty chunk passages require at least one source range")
    else:
        try:
            ranges = (SourceRange(
                passage.source_sha256, coordinate_scheme,
                passage.char_start, passage.char_end,
            ),)
        except AttributeError as error:
            raise ValueError("Passage does not expose source evidence ranges") from error

    for source_range in ranges:
        if not isinstance(source_range, SourceRange):
            raise ValueError("Passage contains an invalid source range")
        if source_range.coordinate_scheme != coordinate_scheme:
            raise ValueError("Passage source-range coordinate scheme mismatch")
        if not _SHA256.fullmatch(source_range.source_sha256):
            raise ValueError("Passage source range has an invalid SHA-256")
        if source_range.source_sha256 != declared_source:
            raise ValueError("Passage source range checksum disagrees with passage source identity")
        if (type(source_range.char_start) is not int or type(source_range.char_end) is not int
                or not 0 <= source_range.char_start < source_range.char_end):
            raise ValueError("Passage source range must be a non-empty half-open interval")
    return coalesce_source_ranges(ranges)


def _covered(
    source: str, start: int, end: int, ranges: tuple[SourceRange, ...]
) -> bool:
    intervals = sorted((item.char_start, item.char_end)
                       for item in ranges if item.source_sha256 == source)
    cursor = start
    for left, right in intervals:
        if right <= cursor:
            continue
        if left > cursor:
            return False
        cursor = right
        if cursor >= end:
            return True
    return False


def evidence_metrics(
    evidence_sets: list[list[dict]],
    hits: list[SearchHit],
    k: int,
    *,
    metric_version: str = "source_range_coverage_v2",
    coordinate_scheme: str = COORDINATE_SCHEME,
) -> dict:
    """Score source anchors against ranked one-or-many hit ranges.

    Schema-v2 anchors have no scheme field; the runner may call this only after
    validation against the exact UTF-8-SIG decoded source and its raw checksum.
    In that case their implicit scheme is decoded_text_codepoint_v1.
    """
    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer")
    if metric_version not in METRIC_VERSIONS:
        raise ValueError(f"Unsupported source-range metric version: {metric_version}")
    if coordinate_scheme != COORDINATE_SCHEME:
        raise ValueError(f"Unsupported metric coordinate scheme: {coordinate_scheme}")
    if not evidence_sets:
        return dict.fromkeys(METRIC_NAMES, None)
    if any(not group for group in evidence_sets):
        raise ValueError("Evidence alternatives must not be empty")

    top = hits[:k]
    top_ranges: list[SourceRange] = []
    top_sources_by_rank: list[set[str]] = []
    for hit in top:
        ranges = _passage_ranges(hit.passage, coordinate_scheme)
        if metric_version == "source_range_coverage_v1" and len(ranges) > 1:
            raise ValueError("Metric v1 accepts one contiguous source range per hit")
        top_ranges.extend(ranges)
        top_sources_by_rank.append({item.source_sha256 for item in ranges})
    normalized_ranges = coalesce_source_ranges(top_ranges)

    groups: list[set[tuple[str, str, int, int]]] = []
    for group in evidence_sets:
        anchors: set[tuple[str, str, int, int]] = set()
        for anchor in group:
            try:
                source = anchor["source_sha256"]
                start, end = anchor["char_start"], anchor["char_end"]
            except (KeyError, TypeError) as error:
                raise ValueError("Evidence anchor requires checksum and source offsets") from error
            scheme = anchor.get("coordinate_scheme", coordinate_scheme)
            if scheme != coordinate_scheme:
                raise ValueError("Evidence anchor coordinate scheme mismatch")
            if (not isinstance(source, str) or not _SHA256.fullmatch(source)
                    or type(start) is not int or type(end) is not int
                    or not 0 <= start < end):
                raise ValueError("Evidence anchor must be a valid source checksum and half-open range")
            anchors.add((source, scheme, start, end))
        groups.append(anchors)

    recalls = [
        sum(_covered(source, start, end, normalized_ranges)
            for source, _scheme, start, end in group) / len(group)
        for group in groups
    ]
    retrieved_sources = {item.source_sha256 for item in normalized_ranges}
    source_groups = [{source for source, _scheme, _start, _end in group} for group in groups]
    doc_recalls = [len(group & retrieved_sources) / len(group) for group in source_groups]
    any_relevant_source = set.union(*source_groups)
    rr = next((1 / rank for rank, sources in enumerate(top_sources_by_rank, start=1)
               if sources & any_relevant_source), 0.0)
    return {
        "evidence_recall": max(recalls),
        "all_evidence_success": float(any(recall == 1 for recall in recalls)),
        "source_document_recall": max(doc_recalls),
        "source_document_rr": rr,
    }
