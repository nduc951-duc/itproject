from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Any

from .ingest import load_document
from .source_evidence import validate_source_question


def validate_evaluation_file(
    evaluation_path: str | Path,
    corpus_dir: str | Path | None = None,
    *,
    require_reviewed: bool = False,
) -> list[str]:
    path = Path(evaluation_path)
    errors: list[str] = []
    seen_ids: set[str] = set()
    known_blocks: dict[str, dict[str, str]] = {}
    sources: dict[str, str] = {}
    group_splits: dict[str, str] = {}

    if corpus_dir is not None:
        root = Path(corpus_dir)
        if not root.is_dir():
            return [f"Corpus directory does not exist: {root}"]
        for source in sorted(root.rglob("*")):
            if source.is_file() and source.suffix.lower() in {".md", ".markdown", ".txt"}:
                try:
                    raw = source.read_bytes()
                    sources[hashlib.sha256(raw).hexdigest()] = raw.decode('utf-8-sig')
                    document = load_document(source)
                except (OSError, UnicodeError, ValueError) as error:
                    errors.append(f"Corpus file {source}: {error}")
                    continue
                known_blocks[document.document_id] = {
                    block.block_id: block.text for block in document.blocks
                }

        if not known_blocks:
            errors.append("Corpus contains no supported Markdown/TXT documents")

    try:
        rows = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError) as error:
        return [f"Cannot read evaluation file: {error}"]

    if not any(line.strip() for line in rows):
        errors.append("Evaluation file must contain at least one question")

    for line_number, line in enumerate(rows, start=1):
        if not line.strip():
            continue
        try:
            row: Any = json.loads(line)
        except json.JSONDecodeError as error:
            errors.append(f"Line {line_number}: invalid JSON: {error.msg}")
            continue
        if not isinstance(row, dict):
            errors.append(f"Line {line_number}: each row must be a JSON object")
            continue

        version = row.get("schema_version", 1)
        if type(version) is not int or version not in (1, 2):
            errors.append(f"Line {line_number}: unsupported schema_version")
            continue
        if version == 2:
            if corpus_dir is None:
                errors.append(f"Line {line_number}: schema v2 requires --corpus")
            errors.extend(
                f"Line {line_number}: {message}"
                for message in validate_source_question(row, sources, require_reviewed=require_reviewed)
            )
            question_id = row.get("question_id")
            if isinstance(question_id, str):
                if question_id in seen_ids:
                    errors.append(f"Line {line_number}: duplicate question_id '{question_id}'")
                seen_ids.add(question_id)
            group, split = row.get("group_id"), row.get("split")
            if isinstance(group, str) and split in ("dev", "test"):
                if group in group_splits and group_splits[group] != split:
                    errors.append(f"Line {line_number}: group '{group}' leaks between splits")
                group_splits[group] = split
            continue
        if require_reviewed:
            errors.append(f"Line {line_number}: legacy schema has no verified review metadata")
        required = ("question_id", "question", "answerable", "reference_answer", "evidence")
        missing = [field for field in required if field not in row]
        if missing:
            errors.append(f"Line {line_number}: missing fields: {', '.join(missing)}")
            continue

        question_id = row["question_id"]
        if not isinstance(question_id, str) or not question_id.strip():
            errors.append(f"Line {line_number}: question_id must be a non-empty string")
        elif question_id in seen_ids:
            errors.append(f"Line {line_number}: duplicate question_id '{question_id}'")
        else:
            seen_ids.add(question_id)

        if not isinstance(row["question"], str) or not row["question"].strip():
            errors.append(f"Line {line_number}: question must be a non-empty string")
        if not isinstance(row["answerable"], bool):
            errors.append(f"Line {line_number}: answerable must be a boolean")
        if not isinstance(row["evidence"], list):
            errors.append(f"Line {line_number}: evidence must be an array")
            continue

        if row["answerable"] is True:
            if not isinstance(row["reference_answer"], str) or not row["reference_answer"].strip():
                errors.append(f"Line {line_number}: answerable questions need a reference_answer")
            if not row["evidence"]:
                errors.append(f"Line {line_number}: answerable questions need at least one evidence item")
        elif row["evidence"]:
            errors.append(f"Line {line_number}: unanswerable questions must have empty evidence")
        elif row["reference_answer"] is not None:
            errors.append(f"Line {line_number}: unanswerable questions must have a null reference_answer")

        for evidence_index, evidence in enumerate(row["evidence"], start=1):
            prefix = f"Line {line_number}, evidence {evidence_index}"
            if not isinstance(evidence, dict):
                errors.append(f"{prefix}: evidence item must be an object")
                continue
            evidence_missing = [
                field for field in ("document_id", "block_id", "quote") if field not in evidence
            ]
            if evidence_missing:
                errors.append(f"{prefix}: missing fields: {', '.join(evidence_missing)}")
                continue
            if not all(isinstance(evidence[field], str) and evidence[field].strip()
                       for field in ("document_id", "block_id", "quote")):
                errors.append(f"{prefix}: document_id, block_id, and quote must be non-empty strings")
                continue
            if corpus_dir is not None:
                blocks = known_blocks.get(evidence["document_id"])
                if blocks is None:
                    errors.append(f"{prefix}: document_id not found in corpus")
                elif evidence["block_id"] not in blocks:
                    errors.append(f"{prefix}: block_id not found in document")
                elif evidence["quote"] not in blocks[evidence["block_id"]]:
                    errors.append(f"{prefix}: quote does not occur verbatim in the referenced block")

    return errors