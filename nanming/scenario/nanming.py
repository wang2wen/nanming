from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from nanming.scenario.base import Scenario


class NanmingScenario(Scenario):
    def __init__(self, data_path: Path | None = None) -> None:
        self.data_path = data_path or (
            Path(__file__).resolve().parents[1] / "data" / "nanming" / "scenario.json"
        )

    def load(self) -> dict[str, Any]:
        with self.data_path.open("r", encoding="utf-8") as f:
            scenario = json.load(f)

        data_dir = self.data_path.parent
        for key, filename in {
            "characters": "characters.json",
            "factions": "factions.json",
            "events": "events.json",
            "regions": "regions.json",
            "missions": "missions.json",
            "constraints": "constraints.json",
            "narrative_templates": "narrative_templates.json",
        }.items():
            path = data_dir / filename
            if path.exists():
                with path.open("r", encoding="utf-8") as f:
                    scenario[key] = json.load(f)
        return scenario
