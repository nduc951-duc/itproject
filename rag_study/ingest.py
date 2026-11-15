from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .models import Document, DocumentBlock


_HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*)|$)")
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)")
_TABLE_SEPARATOR = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$")


def _line_text(value: str) -> str:
    return value.rstrip("\r\n")


def load_document(path: str | Path, language: str | None = None) -> Document:
    source_path = Path(path)
    raw = source_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    document_id = f"doc_{digest[:16]}"
    suffix = source_path.suffix.lower().lstrip(".")
    if suffix not in {"md", "markdown", "txt"}:
        raise ValueError(
            f"Unsupported format '.{suffix}'. This foundation phase accepts Markdown and TXT; "
            "PDF/DOCX converters are separate study stages."
        )
    text = raw.decode("utf-8-sig")
    blocks = _parse_blocks(text, document_id, markdown=suffix != "txt")
    return Document(
        document_id=document_id,
        source_name=source_path.name,
        source_format=suffix,
        content_sha256=digest,
        language=language,
        converter="markdown_v2" if suffix != "txt" else "plain_text_v1",
        blocks=tuple(blocks),
    )


def _parse_blocks(source: str, document_id: str, markdown: bool = True) -> list[DocumentBlock]:
    lines = source.splitlines(keepends=True)
    if source and not lines:
        lines = [source]

    blocks: list[DocumentBlock] = []
    headings: list[tuple[int, str]] = []
    pending: list[tuple[int, str]] = []
    pending_type = "paragraph"

    def add_block(
        block_type: str,
        start_index: int,
        end_index: int,
        body: str,
        heading_path: tuple[str, ...] | None = None,
    ) -> None:
        cleaned = body if block_type == "code" else body.strip()
        if not cleaned.strip():
            return
        ordinal = len(blocks) + 1
        blocks.append(
            DocumentBlock(
                block_id=f"{document_id}:b{ordinal:04d}",
                document_id=document_id,
                ordinal=ordinal,
                block_type=block_type,
                text=cleaned,
                heading_path=heading_path if heading_path is not None else tuple(title for _, title in headings),
                source_line_start=start_index + 1,
                source_line_end=end_index + 1,
            )
        )

    def flush_pending() -> None:
        nonlocal pending
        if pending:
            body = "\n".join(value for _, value in pending)
            add_block(pending_type, pending[0][0], pending[-1][0], body)
            pending = []

    index = 0
    while index < len(lines):
        current = _line_text(lines[index])
        stripped = current.strip()

        if not stripped:
            flush_pending()
            index += 1
            continue

        if not markdown:
            pending_type = "paragraph"
            pending.append((index, current))
            index += 1
            continue

        heading_match = _HEADING.match(current)
        if heading_match:
            flush_pending()
            level = len(heading_match.group(1))
            title = re.sub(r"[ \t]+#+[ \t]*$", "", heading_match.group(2) or "").strip()
            headings = [(depth, value) for depth, value in headings if depth < level]
            headings.append((level, title))
            add_block("heading", index, index, title, tuple(value for _, value in headings))
            index += 1
            continue

        fence = re.match(r"^ {0,3}(\x60{3,}|~{3,})(.*)$", current)
        if fence and fence.group(1)[0] == chr(96) and chr(96) in fence.group(2):
            fence = None
        if fence:
            flush_pending()
            marker = fence.group(1)
            closing = re.compile(r"^ {0,3}" + re.escape(marker[0])
                                 + "{" + str(len(marker)) + r",}[ \t]*$")
            code_lines: list[str] = []
            start = index
            index += 1
            while index < len(lines) and not closing.fullmatch(_line_text(lines[index])):
                code_lines.append(_line_text(lines[index]))
                index += 1
            end = min(index, len(lines) - 1)
            if index < len(lines):
                index += 1
            add_block("code", start, end, "\n".join(code_lines))
            continue

        if (
            "|" in current
            and index + 1 < len(lines)
            and _TABLE_SEPARATOR.match(_line_text(lines[index + 1]))
        ):
            flush_pending()
            table_lines = [current]
            start = index
            index += 1
            table_lines.append(_line_text(lines[index]))
            index += 1
            while index < len(lines) and "|" in _line_text(lines[index]):
                table_lines.append(_line_text(lines[index]))
                index += 1
            add_block("table", start, index - 1, "\n".join(table_lines))
            continue

        if _LIST_ITEM.match(current):
            if pending and pending_type != "list":
                flush_pending()
            pending_type = "list"
            pending.append((index, current))
            index += 1
            continue

        if pending and pending_type == "list":
            flush_pending()
        pending_type = "paragraph"
        pending.append((index, current))
        index += 1

    flush_pending()
    return blocks