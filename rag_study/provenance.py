"""Record executable source and environment identity without reading user config."""
from __future__ import annotations

import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import subprocess


def _git(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True,
            text=True, encoding="utf-8", errors="replace", timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def capture_provenance(project_root: str | Path | None = None) -> dict:
    root = Path(project_root).resolve() if project_root is not None else Path(__file__).resolve().parents[1]
    paths = []
    for folder in ("rag_study", "scripts"):
        directory = root / folder
        if directory.is_dir():
            paths.extend(path for path in directory.rglob("*.py") if path.is_file())
    if (root / "pyproject.toml").is_file():
        paths.append(root / "pyproject.toml")

    snapshots = {}
    for path in sorted(paths):
        if not path.resolve().is_relative_to(root):
            raise ValueError("Code snapshot path escapes the project root")
        name = path.relative_to(root).as_posix()
        # Git may normalize source-code line endings. Corpus hashes remain byte-exact.
        snapshots[name] = path.read_bytes().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    if not snapshots:
        raise ValueError("No source files found for provenance")
    hashes = {name: hashlib.sha256(text.encode("utf-8")).hexdigest()
              for name, text in snapshots.items()}
    fingerprint = hashlib.sha256(
        json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    git_root = _git(root, "rev-parse", "--show-toplevel")
    git_commit, git_dirty = None, None
    if git_root is not None and Path(git_root).resolve() == root:
        git_commit = _git(root, "rev-parse", "--verify", "HEAD")
        status = _git(root, "status", "--porcelain=v1", "--untracked-files=normal")
        git_dirty = bool(status) if status is not None else None
    versions = {}
    for distribution in metadata.distributions():
        name = distribution.metadata.get("Name")
        if name:
            versions[name] = distribution.version
    return dict(
        provenance_version="source_snapshot_v1",
        code_sha256=fingerprint, code_file_sha256=hashes,
        code_hash_policy="SHA-256 per UTF-8 source file with LF newlines; "
                         "combined hash over canonical sorted path-to-hash JSON",
        code_snapshot=snapshots,
        git_commit=git_commit, git_dirty=git_dirty,
        installed_versions=dict(sorted(versions.items())),
        hardware=dict(machine=platform.machine(), processor=platform.processor(),
                      logical_cpu_count=os.cpu_count()),
        seed=None, seed_note="No stochastic step in this BM25 implementation",
        cache_state="No persistent index/query cache; freshly built in memory",
    )