from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ResourceDeltaResult:
    before: dict[str, int]
    after: dict[str, int]
    applied: dict[str, int]


class ResourceCalculator:
    def apply(self, resources: dict[str, Any], deltas: dict[str, int]) -> ResourceDeltaResult:
        before: dict[str, int] = {}
        after: dict[str, int] = {}
        applied: dict[str, int] = {}

        for path, delta in deltas.items():
            current = self.get_path(resources, path)
            next_value = self._clamp(path, current + delta)
            self._set_path(resources, path, next_value)
            before[path] = current
            after[path] = next_value
            applied[path] = next_value - current

        return ResourceDeltaResult(before=before, after=after, applied=applied)

    def get_path(self, resources: dict[str, Any], path: str) -> int:
        target: Any = resources
        for part in path.split("."):
            target = target[part]
        return int(target)

    def _set_path(self, resources: dict[str, Any], path: str, value: int) -> None:
        parts = path.split(".")
        target = resources
        for part in parts[:-1]:
            target = target[part]
        target[parts[-1]] = value

    def _clamp(self, path: str, value: int) -> int:
        value = max(0, value)
        if path.startswith("political.") or path == "military.morale":
            return min(100, value)
        return value
