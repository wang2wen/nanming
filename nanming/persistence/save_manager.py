from __future__ import annotations

import json
from pathlib import Path

from nanming.engine.models import WorldState


class SaveManager:
    def __init__(self, save_dir: str | Path = "saves") -> None:
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(parents=True, exist_ok=True)

    def save(self, state: WorldState, name: str = "autosave") -> Path:
        path = self._path(name)
        with path.open("w", encoding="utf-8") as f:
            json.dump(state.to_dict(), f, ensure_ascii=False, indent=2)
        return path

    def load(self, name_or_path: str) -> WorldState:
        path = Path(name_or_path)
        if not path.exists():
            path = self._path(name_or_path)
        with path.open("r", encoding="utf-8") as f:
            return WorldState.from_dict(json.load(f))

    def _path(self, name: str) -> Path:
        if not name.endswith(".json"):
            name = f"{name}.json"
        return self.save_dir / name
