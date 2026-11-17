from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from .models import Document, DocumentBlock, SourceMapSegment


_HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*)|$)")
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)")
_TABLE_SEPARATOR = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$")
_UNSUPPORTED_SPLITLINES_SEPARATORS = frozenset("\v\f\x1c\x1d\x1e\x85\u2028\u2029")


@dataclass(frozen=True, slots=True)
class _SourceLine:
    number: int
    text: str
    source_start: int
    source_end: int
    terminator_start: int
    terminator_end: int


def _split_source_lines(source: str) -> list[_SourceLine]:
    """Split only LF/CRLF while preserving exact decoded-source coordinates."""
    for index, char in enumerate(source):
        if char in _UNSUPPORTED_SPLITLINES_SEPARATORS:
            raise ValueError(
                f"Unsupported source line separator U+{ord(char):04X}; "
                "source mapping accepts LF and CRLF only"
            )
        if char == "\r" and (index + 1 >= len(source) or source[index + 1] != "\n"):
            raise ValueError("Unsupported lone CR newline; source mapping accepts LF and CRLF only")

    lines: list[_SourceLine] = []
    line_start = 0
    index = 0
    while index < len(source):
        if source[index] == "\r":
            lines.append(_SourceLine(len(lines) + 1, source[line_start:index], line_start,
                                     index, index, index + 2))
            index += 2
            line_start = index
        elif source[index] == "\n":
            lines.append(_SourceLine(len(lines) + 1, source[line_start:index], line_start,
                                     index, index, index + 1))
            index += 1
            line_start = index
        else:
            index += 1
    if line_start < len(source):
        lines.append(_SourceLine(len(lines) + 1, source[line_start:], line_start,
                                 len(source), len(source), len(source)))
    return lines


def _parts_for_lines(lines: list[_SourceLine]) -> list[tuple[str, int, int, str]]:
    parts: list[tuple[str, int, int, str]] = []
    for index, line in enumerate(lines):
        if line.text:
            parts.append((line.text, line.source_start, line.source_end, "text"))
        if index + 1 < len(lines):
            if line.terminator_end == line.terminator_start:
                raise ValueError("Source lines lack a source newline between adjacent lines")
            parts.append(("\n", line.terminator_start, line.terminator_end, "line_break"))
    return parts


def _materialize_block(
    parts: list[tuple[str, int, int, str]], *, trim: bool
) -> tuple[str, tuple[SourceMapSegment, ...]]:
    text_parts: list[str] = []
    char_map: list[tuple[int, int, str]] = []
    for value, source_start, source_end, kind in parts:
        if kind == "text":
            if len(value) != source_end - source_start:
                raise ValueError("Text parser segment does not match its source extent")
            text_parts.append(value)
            char_map.extend((source_start + offset, source_start + offset + 1, kind)
                            for offset in range(len(value)))
        elif kind == "line_break":
            if value != "\n" or source_end - source_start not in (1, 2):
                raise ValueError("Normalized line break must map to source LF or CRLF")
            text_parts.append(value)
            char_map.append((source_start, source_end, kind))
        else:
            raise ValueError(f"Unsupported parser source-map kind: {kind}")

    text = "".join(text_parts)
    if trim:
        if not text.strip():
            return "", ()
        left = len(text) - len(text.lstrip())
        right = len(text.rstrip())
        text = text[left:right]
        char_map = char_map[left:right]

    segments: list[SourceMapSegment] = []
    for block_index, (source_start, source_end, kind) in enumerate(char_map):
        if (kind == "text" and segments and segments[-1].kind == "text"
                and segments[-1].block_char_end == block_index
                and segments[-1].source_char_end == source_start):
            prior = segments[-1]
            segments[-1] = SourceMapSegment(
                prior.block_char_start, block_index + 1,
                prior.source_char_start, source_end, "text",
            )
        else:
            segments.append(SourceMapSegment(
                block_index, block_index + 1, source_start, source_end, kind
            ))
    return text, tuple(segments)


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
        coordinate_scheme="decoded_text_codepoint_v1",
        source_char_length=len(text),
    )


def _parse_blocks(source: str, document_id: str, markdown: bool = True) -> list[DocumentBlock]:
    lines = _split_source_lines(source)
    blocks: list[DocumentBlock] = []
    headings: list[tuple[int, str]] = []
    pending: list[_SourceLine] = []
    pending_type = "paragraph"

    def add_block(
        block_type: str,
        start_index: int,
        end_index: int,
        parts: list[tuple[str, int, int, str]],
        heading_path: tuple[str, ...] | None = None,
    ) -> None:
        text, source_map = _materialize_block(parts, trim=block_type != "code")
        if not text.strip():
            return
        ordinal = len(blocks) + 1
        blocks.append(
            DocumentBlock(
                block_id=f"{document_id}:b{ordinal:04d}",
                document_id=document_id,
                ordinal=ordinal,
                block_type=block_type,
                text=text,
                heading_path=heading_path if heading_path is not None else tuple(title for _, title in headings),
                source_line_start=start_index + 1,
                source_line_end=end_index + 1,
                source_map=source_map,
            )
        )

    def flush_pending() -> None:
        nonlocal pending
        if pending:
            add_block(pending_type, pending[0].number - 1, pending[-1].number - 1,
                      _parts_for_lines(pending))
            pending = []

    index = 0
    while index < len(lines):
        line = lines[index]
        current = line.text
        stripped = current.strip()

        if not stripped:
            flush_pending()
            index += 1
            continue

        if not markdown:
            pending_type = "paragraph"
            pending.append(line)
            index += 1
            continue

        heading_match = _HEADING.match(current)
        if heading_match:
            flush_pending()
            level = len(heading_match.group(1))
            raw_title = heading_match.group(2) or ""
            title_end = len(raw_title)
            closing_hashes = re.search(r"[ \t]+#+[ \t]*$", raw_title)
            if closing_hashes:
                title_end = closing_hashes.start()
            candidate = raw_title[:title_end]
            title_left = len(candidate) - len(candidate.lstrip())
            title_right = len(candidate.rstrip())
            title = candidate[title_left:title_right]
            headings = [(depth, value) for depth, value in headings if depth < level]
            headings.append((level, title))
            parts = []
            if title:
                title_source_start = line.source_start + heading_match.start(2) + title_left
                parts.append((title, title_source_start,
                              title_source_start + len(title), "text"))
            add_block("heading", line.number - 1, line.number - 1, parts,
                      tuple(value for _, value in headings))
            index += 1
            continue

        fence = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", current)
        if fence and fence.group(1)[0] == "`" and "`" in fence.group(2):
            fence = None
        if fence:
            flush_pending()
            marker = fence.group(1)
            closing = re.compile(r"^ {0,3}" + re.escape(marker[0])
                                 + "{" + str(len(marker)) + r",}[ \t]*$")
            code_lines: list[_SourceLine] = []
            start = line.number - 1
            index += 1
            while index < len(lines) and not closing.fullmatch(lines[index].text):
                code_lines.append(lines[index])
                index += 1
            end = min(index, len(lines) - 1)
            if index < len(lines):
                index += 1
            add_block("code", start, end, _parts_for_lines(code_lines))
            continue

        if ("|" in current and index + 1 < len(lines)
                and _TABLE_SEPARATOR.match(lines[index + 1].text)):
            flush_pending()
            table_lines = [line]
            start = index
            index += 1
            table_lines.append(lines[index])
            index += 1
            while index < len(lines) and "|" in lines[index].text:
                table_lines.append(lines[index])
                index += 1
            add_block("table", start, index - 1, _parts_for_lines(table_lines))
            continue

        if _LIST_ITEM.match(current):
            if pending and pending_type != "list":
                flush_pending()
            pending_type = "list"
            pending.append(line)
            index += 1
            continue

        if pending and pending_type == "list":
            flush_pending()
        pending_type = "paragraph"
        pending.append(line)
        index += 1

    flush_pending()
    return blocks
