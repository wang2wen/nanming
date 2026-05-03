from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any


SAVE_VERSION = 2


@dataclass
class DecisionRecord:
    chapter_id: int
    choice_id: str
    title: str
    outcome: str
    deltas: dict[str, Any]
    duration_months: int = 0
    rule_trace: dict[str, Any] = field(default_factory=dict)


@dataclass
class ChapterReview:
    chapter_id: int
    chapter_title: str
    choice_id: str
    choice_title: str
    outcome: str
    current_time: str
    next_time: str
    time_spent_months: int
    historical_actual: str
    historical_note: str
    divergence_delta: int
    resource_changes: dict[str, int]
    gained_flags: list[str]
    blocked: bool
    summary: str


@dataclass
class MemoryEntry:
    chapter_id: int
    current_time: str
    kind: str
    title: str
    text: str
    tags: list[str]
    importance: int


@dataclass
class WorldState:
    chapter_index: int
    resources: dict[str, Any]
    flags: list[str] = field(default_factory=list)
    decisions: list[DecisionRecord] = field(default_factory=list)
    chapter_reviews: list[ChapterReview] = field(default_factory=list)
    memory_line: list[MemoryEntry] = field(default_factory=list)
    divergence_score: int = 0
    elapsed_months: int = 0
    finished: bool = False
    ending: dict[str, str] | None = None

    @classmethod
    def from_initial(cls, initial_state: dict[str, Any]) -> "WorldState":
        return cls(
            chapter_index=0,
            resources=deepcopy(initial_state["resources"]),
            flags=list(initial_state.get("flags", [])),
            divergence_score=int(initial_state.get("divergence_score", 0)),
            elapsed_months=int(initial_state.get("elapsed_months", 0)),
        )

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "WorldState":
        return cls(
            chapter_index=raw["chapter_index"],
            resources=raw["resources"],
            flags=raw.get("flags", []),
            decisions=[DecisionRecord(**item) for item in raw.get("decisions", [])],
            chapter_reviews=[ChapterReview(**item) for item in raw.get("chapter_reviews", [])],
            memory_line=[MemoryEntry(**item) for item in raw.get("memory_line", [])],
            divergence_score=raw.get("divergence_score", 0),
            elapsed_months=raw.get("elapsed_months", 0),
            finished=raw.get("finished", False),
            ending=raw.get("ending"),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "save_version": SAVE_VERSION,
            "chapter_index": self.chapter_index,
            "resources": self.resources,
            "flags": self.flags,
            "decisions": [record.__dict__ for record in self.decisions],
            "chapter_reviews": [review.__dict__ for review in self.chapter_reviews],
            "memory_line": [entry.__dict__ for entry in self.memory_line],
            "divergence_score": self.divergence_score,
            "elapsed_months": self.elapsed_months,
            "finished": self.finished,
            "ending": self.ending,
        }
