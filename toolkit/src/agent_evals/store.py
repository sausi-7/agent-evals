"""JSONL persistence helpers.

JSONL is the lingua franca of eval results: stream-friendly, diff-friendly,
and works with `jq` from the command line.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator


def append_jsonl(path: str | Path, record: dict[str, Any]) -> None:
    """Append one record as a single JSON line. Creates the file if needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(record, default=str) + "\n")


def read_jsonl(path: str | Path) -> Iterator[dict[str, Any]]:
    path = Path(path)
    with path.open() as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)
