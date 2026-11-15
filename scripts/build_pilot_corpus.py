"""Build a small, attributed Vietnamese text pilot from pinned Wikipedia leads.

Default: rebuild from local API snapshots, without network. --download fetches
only missing snapshots, with public GET requests. No API keys or LLM calls.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
import time
from pathlib import Path
from rag_study.pilot_artifacts import write_frozen
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
    ("01-hoc-may", "Học máy"),
    ("02-tri-tue-nhan-tao", "Trí tuệ nhân tạo"),
    ("03-hoc-sau", "Học sâu"),
    ("04-xu-ly-ngon-ngu", "Xử lý ngôn ngữ tự nhiên"),
    ("05-khai-pha-du-lieu", "Khai phá dữ liệu"),
    ("06-thi-giac-may-tinh", "Thị giác máy tính"),
    ("07-hoc-co-giam-sat", "Học có giám sát"),
    ("08-hoc-khong-giam-sat", "Học không giám sát"),
    ("09-hoc-tang-cuong", "Học tăng cường"),
    ("10-mang-no-ron", "Mạng nơ-ron nhân tạo"),
]
LICENSE_URL = "https://creativecommons.org/licenses/by-sa/4.0/"


class LeadTextParser(HTMLParser):
    """Extract paragraph text; omit reference markers and non-text media."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paragraphs = []
        self.parts = None
        self.ignored = None
        self.ignore_depth = 0

    def handle_starttag(self, tag, attrs):
        if self.ignored:
            if tag == self.ignored:
                self.ignore_depth += 1
            return
        classes = dict(attrs).get("class", "").split()
        if tag in ("sup", "table", "style", "script", "figure") or "error" in classes:
            self.ignored, self.ignore_depth = tag, 1
        elif tag == "p":
            self.parts = []
        elif tag == "br" and self.parts is not None:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if self.ignored:
            if tag == self.ignored:
                self.ignore_depth -= 1
                if self.ignore_depth == 0:
                    self.ignored = None
            return
        if tag == "p" and self.parts is not None:
            text = " ".join("".join(self.parts).split())
            if len(text) >= 40:
                self.paragraphs.append(text)
            self.parts = None

    def handle_data(self, data):
        if not self.ignored and self.parts is not None:
            self.parts.append(data)


def api(**params):
    time.sleep(3)  # Deliberate pacing for the public API.
    url = "https://vi.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        dict(params, format="json", formatversion=2)
    )
    request = urllib.request.Request(
        url, headers={"User-Agent": "RAGStudyPilot/0.1 (educational local pilot; 10 articles)"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)
    if "error" in data:
        raise RuntimeError(data["error"])
    return data


def build(download=False):
    raw_dir = ROOT / "data/pilot/raw"
    corpus = ROOT / "data/corpus/pilot-v1"
    raw_dir.mkdir(parents=True, exist_ok=True)
    corpus.mkdir(parents=True, exist_ok=True)
    manifest = []
    for slug, requested_title in SOURCES:
        snapshot_path = raw_dir / f"{slug}.json"
        if not snapshot_path.exists():
            if not download:
                raise FileNotFoundError(f"{snapshot_path}: run with --download once")
            query = api(action="query", titles=requested_title, redirects=1,
                        prop="revisions", rvprop="ids|timestamp")
            page = query["query"]["pages"][0]
            if "missing" in page or not page.get("revisions"):
                raise RuntimeError(f"Missing article: {requested_title}")
            revision = page["revisions"][0]
            parsed = api(action="parse", oldid=revision["revid"], section=0,
                         prop="text|revid")
            if parsed["parse"]["revid"] != revision["revid"]:
                raise RuntimeError("Revision mismatch")
            snapshot = dict(
                requested_title=requested_title, title=page["title"],
                revision_id=revision["revid"], revision_timestamp=revision["timestamp"],
                retrieved_at=datetime.now(timezone.utc).isoformat(),
                html=parsed["parse"]["text"],
            )
            write_frozen(snapshot_path, (json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        parser = LeadTextParser()
        parser.feed(snapshot["html"])
        if not parser.paragraphs:
            raise RuntimeError(f"No usable paragraphs: {requested_title}")
        # The frozen TXT is the source artifact for downstream parser experiments.
        # Offsets refer to it, not to the Wikipedia HTML.
        text = snapshot["title"] + "\n\n" + "\n\n".join(parser.paragraphs) + "\n"
        raw = text.encode("utf-8")
        target = corpus / f"{slug}.txt"
        write_frozen(target, raw)
        revision_id = snapshot["revision_id"]
        manifest.append(dict(
            source_id=slug, title=snapshot["title"],
            path=target.relative_to(ROOT).as_posix(),
            source_sha256=hashlib.sha256(raw).hexdigest(),
            snapshot_path=snapshot_path.relative_to(ROOT).as_posix(),
            snapshot_sha256=hashlib.sha256(snapshot_path.read_bytes()).hexdigest(),
            revision_id=revision_id, revision_timestamp=snapshot["revision_timestamp"],
            retrieved_at=snapshot["retrieved_at"],
            source_url="https://vi.wikipedia.org/w/index.php?oldid=" + str(revision_id),
            history_url="https://vi.wikipedia.org/w/index.php?" + urllib.parse.urlencode(
                dict(title=snapshot["title"], action="history")),
            attribution="Vietnamese Wikipedia contributors; see source/history URLs",
            license="CC BY-SA 4.0", license_url=LICENSE_URL,
            transformation="Lead section only; paragraphs >=40 chars; whitespace collapsed; "
                           "reference markers, tables, media omitted. No factual edits.",
            converter="wikipedia_lead_paragraphs_v1", paragraph_count=len(parser.paragraphs),
            utf8_bytes=len(raw), review_status="pending_human_review",
        ))
        print(f"{slug}: {len(parser.paragraphs)} paragraphs, {len(raw)} bytes")
    output = ROOT / "data/manifests/pilot-v1.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    write_frozen(output, (json.dumps(dict(
        corpus_id="vi-ai-pilot-v1", status="draft",
        source_text_policy="Frozen derived TXT; offsets index UTF-8-sig decoded text, "
                           "without newline normalization. SHA-256 covers exact TXT bytes.",
        limitation="Text-only lead excerpts; not a PDF/OCR/table/image benchmark. "
                   "No human-certified labels yet.",
        sources=manifest,
    ), ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    arguments = parser.parse_args()
    build(download=arguments.download)