from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any


@dataclass
class DecisionRecord:
    chapter_id: int
    choice_id: str
    title: str
    outcome: str
    deltas: dict[str, Any]


@dataclass
class WorldState:
    chapter_index: int
    resources: dict[str, Any]
    flags: list[str] = field(default_factory=list)
    decisions: list[DecisionRecord] = field(default_factory=list)
    divergence_score: int = 0
    finished: bool = False
    ending: dict[str, str] | None = None

    @classmethod
    def from_initial(cls, initial_state: dict[str, Any]) -> "WorldState":
        return cls(
            chapter_index=0,
            resources=deepcopy(initial_state["resources"]),
            flags=list(initial_state.get("flags", [])),
            divergence_score=int(initial_state.get("divergence_score", 0)),
        )

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "WorldState":
        return cls(
            chapter_index=raw["chapter_index"],
            resources=raw["resources"],
            flags=raw.get("flags", []),
            decisions=[DecisionRecord(**item) for item in raw.get("decisions", [])],
            divergence_score=raw.get("divergence_score", 0),
            finished=raw.get("finished", False),
            ending=raw.get("ending"),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "chapter_index": self.chapter_index,
            "resources": self.resources,
            "flags": self.flags,
            "decisions": [record.__dict__ for record in self.decisions],
            "divergence_score": self.divergence_score,
            "finished": self.finished,
            "ending": self.ending,
        }
