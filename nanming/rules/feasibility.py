from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from nanming.engine.models import WorldState
from nanming.rules.resource_calculator import ResourceCalculator


@dataclass(frozen=True)
class FeasibilityResult:
    ok: bool
    reason: str | None = None
    failed_requirement: dict[str, Any] | None = None


class FeasibilityChecker:
    def __init__(self, resources: ResourceCalculator | None = None) -> None:
        self.resources = resources or ResourceCalculator()

    def check_choice(self, state: WorldState, choice: dict[str, Any]) -> FeasibilityResult:
        requires = choice.get("requires", {})
        for path, minimum in requires.get("min", {}).items():
            value = self.resources.get_path(state.resources, path)
            if value < minimum:
                return FeasibilityResult(
                    ok=False,
                    reason=f"{path} 低于最低需求 {minimum}",
                    failed_requirement={
                        "type": "resource_minimum",
                        "path": path,
                        "actual": value,
                        "minimum": minimum,
                    },
                )

        for flag in requires.get("flags", []):
            if flag not in state.flags:
                return FeasibilityResult(
                    ok=False,
                    reason=f"缺少前置条件：{flag}",
                    failed_requirement={
                        "type": "flag",
                        "flag": flag,
                    },
                )

        return FeasibilityResult(ok=True)
