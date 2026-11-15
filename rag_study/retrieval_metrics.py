"""Metrics on validated source anchors; independent of chunk IDs.

Each evidence_set requires all its anchors. Any complete alternative set suffices.
A source document hit does not imply its answer-bearing span was retrieved.
"""
from __future__ import annotations

from .retrieval import SearchHit

METRIC_NAMES = ("evidence_recall", "all_evidence_success",
                "source_document_recall", "source_document_rr")


def _covered(source: str, start: int, end: int, hits: list[SearchHit]) -> bool:
    intervals = sorted((h.passage.char_start, h.passage.char_end)
                       for h in hits if h.passage.source_sha256 == source)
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


def evidence_metrics(evidence_sets: list[list[dict]], hits: list[SearchHit], k: int) -> dict:
    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer")
    if not evidence_sets:
        return dict.fromkeys(METRIC_NAMES, None)
    if any(not group for group in evidence_sets):
        raise ValueError("Evidence alternatives must not be empty")

    top = hits[:k]
    groups = [
        {(a["source_sha256"], a["char_start"], a["char_end"]) for a in group}
        for group in evidence_sets
    ]
    recalls = [sum(_covered(*anchor, top) for anchor in group) / len(group) for group in groups]
    retrieved_sources = {h.passage.source_sha256 for h in top}
    source_groups = [{anchor[0] for anchor in group} for group in groups]
    doc_recalls = [len(group & retrieved_sources) / len(group) for group in source_groups]
    any_relevant_source = set.union(*source_groups)
    rr = next((1 / rank for rank, hit in enumerate(top, start=1)
               if hit.passage.source_sha256 in any_relevant_source), 0.0)
    return {
        "evidence_recall": max(recalls),
        "all_evidence_success": float(any(recall == 1 for recall in recalls)),
        "source_document_recall": max(doc_recalls),
        "source_document_rr": rr,
    }