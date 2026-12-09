"""Size-bounded rotating JSONL writer for agent telemetry buffers."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonlSizeRotator:
    def __init__(self, directory: str | Path, prefix: str = "events", max_bytes: int = 1_048_576) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.prefix = prefix
        self.max_bytes = max_bytes
        self._part = 0

    def _current_path(self) -> Path:
        return self.directory / f"{self.prefix}_{self._part:04d}.jsonl"

    def append(self, record: dict[str, Any]) -> Path:
        line = (json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        target = self._current_path()
        if target.exists() and target.stat().st_size + len(line) > self.max_bytes:
            self._part += 1
            target = self._current_path()
        with target.open("ab") as fh:
            fh.write(line)
        return target
