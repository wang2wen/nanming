from __future__ import annotations

from copy import deepcopy
from typing import Any

from nanming.engine.models import DecisionRecord, WorldState
from nanming.rules.feasibility import FeasibilityChecker, FeasibilityResult
from nanming.rules.resource_calculator import ResourceCalculator


class Adjudicator:
    def __init__(self) -> None:
        self.resources = ResourceCalculator()
        self.feasibility = FeasibilityChecker(self.resources)

    def apply_choice(self, state: WorldState, chapter: dict[str, Any], choice: dict[str, Any]) -> WorldState:
        next_state = deepcopy(state)
        feasibility = self.feasibility.check_choice(next_state, choice)
        if not feasibility.ok:
            return self._apply_blocked(next_state, chapter, choice, feasibility)

        deltas = choice.get("effects", {})
        resource_result = self.resources.apply(next_state.resources, deltas.get("resources", {}))
        next_state.divergence_score += int(deltas.get("divergence", 0))
        flags_added = []
        for flag in deltas.get("flags", []):
            if flag not in next_state.flags:
                next_state.flags.append(flag)
                flags_added.append(flag)

        duration_months = self._choice_duration(choice)
        next_state.decisions.append(
            DecisionRecord(
                chapter_id=chapter["id"],
                choice_id=choice["id"],
                title=choice["title"],
                outcome=choice.get("outcome", "局势继续推进"),
                deltas=deltas,
                duration_months=duration_months,
                rule_trace={
                    "blocked": False,
                    "resource_changes": resource_result.__dict__,
                    "flags_added": flags_added,
                    "divergence_delta": int(deltas.get("divergence", 0)),
                    "time_limit_months": chapter.get("time_limit_months"),
                },
            )
        )
        next_state.chapter_index += 1
        return next_state

    def evaluate_ending(self, state: WorldState, scenario: dict[str, Any]) -> dict[str, str]:
        endings = scenario["endings"]
        resources = state.resources
        troops = resources["military"]["combat_ready"]
        morale = resources["military"]["morale"]
        grain = resources["logistics"]["grain_tons"]
        li_trust = resources["political"]["li_dingguo_trust"]
        sun_hostility = resources["political"]["sun_kewang_hostility"]
        zheng = resources["political"]["zheng_chenggong_cooperation"]

        if (
            troops >= 52000
            and morale >= 70
            and grain >= 2200
            and li_trust >= 82
            and sun_hostility <= 82
            and zheng >= 45
            and "li_zheng_channel" in state.flags
        ):
            return endings["tier_3"]
        if troops >= 39000 and morale >= 55 and li_trust >= 70 and sun_hostility <= 75:
            return endings["tier_2"]
        return endings["tier_1"]

    def _apply_blocked(
        self, state: WorldState, chapter: dict[str, Any], choice: dict[str, Any], feasibility: FeasibilityResult
    ) -> WorldState:
        penalty = choice.get("blocked_penalty", {"resources": {"political.li_dingguo_trust": -2}})
        resource_result = self.resources.apply(state.resources, penalty.get("resources", {}))
        duration_months = self._choice_duration(choice)
        state.decisions.append(
            DecisionRecord(
                chapter_id=chapter["id"],
                choice_id=choice["id"],
                title=choice["title"],
                outcome=f"方案被搁置：{feasibility.reason}",
                deltas=penalty,
                duration_months=duration_months,
                rule_trace={
                    "blocked": True,
                    "blocked_reason": feasibility.reason,
                    "failed_requirement": feasibility.failed_requirement,
                    "resource_changes": resource_result.__dict__,
                    "time_limit_months": chapter.get("time_limit_months"),
                },
            )
        )
        state.chapter_index += 1
        return state

    def _choice_duration(self, choice: dict[str, Any]) -> int:
        return int(choice.get("duration_months", 0))
