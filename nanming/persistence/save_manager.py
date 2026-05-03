from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path

from nanming.engine.models import SAVE_VERSION, WorldState


@dataclass
class SaveInfo:
    name: str
    path: Path
    saved_at: str
    chapter_index: int
    decisions: int
    finished: bool


class SaveManager:
    def __init__(self, save_dir: str | Path = "saves") -> None:
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(parents=True, exist_ok=True)

    def save(self, state: WorldState, name: str = "autosave") -> Path:
        path = self._path(name)
        payload = state.to_dict()
        payload["_meta"] = {
            "save_version": SAVE_VERSION,
            "saved_at": datetime.now().isoformat(timespec="seconds"),
            "chapter_index": state.chapter_index,
            "decisions": len(state.decisions),
            "finished": state.finished,
        }
        temp_path = path.with_suffix(f"{path.suffix}.tmp")
        with temp_path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        temp_path.replace(path)
        return path

    def load(self, name_or_path: str) -> WorldState:
        path = Path(name_or_path)
        if not path.exists():
            path = self._path(name_or_path)
        with path.open("r", encoding="utf-8") as f:
            return WorldState.from_dict(json.load(f))

    def list_saves(self) -> list[SaveInfo]:
        saves: list[SaveInfo] = []
        for path in sorted(self.save_dir.glob("*.json")):
            try:
                with path.open("r", encoding="utf-8") as f:
                    raw = json.load(f)
            except (OSError, json.JSONDecodeError):
                continue
            meta = raw.get("_meta", {})
            saves.append(
                SaveInfo(
                    name=path.stem,
                    path=path,
                    saved_at=meta.get("saved_at", "未知时间"),
                    chapter_index=int(meta.get("chapter_index", raw.get("chapter_index", 0))),
                    decisions=int(meta.get("decisions", len(raw.get("decisions", [])))),
                    finished=bool(meta.get("finished", raw.get("finished", False))),
                )
            )
        return saves

    def _path(self, name: str) -> Path:
        if not name.endswith(".json"):
            name = f"{name}.json"
        return self.save_dir / name
