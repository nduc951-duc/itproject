"""Evidence anchored to a frozen source text, independently of parser/chunker."""
from __future__ import annotations

from datetime import date
import re
from typing import Any


def validate_source_question(
    row: dict[str, Any],
    sources: dict[str, str],
    *,
    require_reviewed: bool = False,
) -> list[str]:
    errors: list[str] = []
    for field in ("question_id", "question", "question_type", "group_id"):
        if not isinstance(row.get(field), str) or not row[field].strip():
            errors.append(f"{field} must be a non-empty string")
    if row.get("split") not in ("dev", "test"):
        errors.append("split must be dev or test")
    if type(row.get("answerable")) is not bool:
        errors.append("answerable must be a boolean")
    if "reference_answer" not in row:
        errors.append("reference_answer is required")

    review = row.get("review")
    if not isinstance(review, dict) or review.get("status") not in ("draft", "approved"):
        errors.append("review must have status draft or approved")
    elif review["status"] == "approved":
        if not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip():
            errors.append("approved review requires reviewer")
        value = review.get("reviewed_at")
        if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            errors.append("approved review requires reviewed_at as YYYY-MM-DD")
        else:
            try:
                date.fromisoformat(value)
            except ValueError:
                errors.append("approved review requires a valid calendar date")
    elif require_reviewed:
        errors.append("human review required: question is still draft")

    sets = row.get("evidence_sets")
    if not isinstance(sets, list):
        return errors + ["evidence_sets must be an array"]
    if row.get("answerable") is True:
        answer = row.get("reference_answer")
        if not isinstance(answer, str) or not answer.strip():
            errors.append("answerable question needs a reference_answer")
        if not sets:
            errors.append("answerable question needs at least one evidence set")
    elif row.get("answerable") is False:
        if row.get("reference_answer") is not None or sets:
            errors.append("unanswerable question needs null answer and empty evidence_sets")

    for set_index, anchors in enumerate(sets, start=1):
        prefix = f"evidence set {set_index}"
        if not isinstance(anchors, list) or not anchors:
            errors.append(f"{prefix} must be a non-empty array")
            continue
        for anchor_index, anchor in enumerate(anchors, start=1):
            label = f"{prefix}, anchor {anchor_index}"
            if not isinstance(anchor, dict):
                errors.append(f"{label} must be an object")
                continue
            checksum = anchor.get("source_sha256")
            start, end, quote = (anchor.get(key) for key in ("char_start", "char_end", "quote"))
            if not isinstance(checksum, str) or not re.fullmatch(r"[0-9a-f]{64}", checksum):
                errors.append(f"{label}: source_sha256 must be a lowercase SHA-256")
                continue
            if type(start) is not int or type(end) is not int or not 0 <= start < end:
                errors.append(f"{label}: expected integer offsets 0 <= char_start < char_end")
                continue
            if not isinstance(quote, str) or not quote.strip():
                errors.append(f"{label}: quote must be a non-empty string")
                continue
            text = sources.get(checksum)
            if text is None:
                errors.append(f"{label}: source checksum not found in corpus")
            elif end > len(text) or text[start:end] != quote:
                errors.append(f"{label}: quote does not match the exact source range")
    return errors