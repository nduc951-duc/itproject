"""Do not destroy versioned source snapshots or reviewed labels on rebuild."""
from pathlib import Path


def write_frozen(path: Path, data: bytes) -> None:
    path = Path(path)
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(
                f"Refusing to overwrite changed artifact: {path}. "
                "Preserve human edits; use a new corpus version for changed inputs."
            )
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)