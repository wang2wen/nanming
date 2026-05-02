from __future__ import annotations

from copy import deepcopy
from typing import Any

from nanming.engine.models import DecisionRecord, WorldState


class Adjudicator:
    def apply_choice(self, state: WorldState, chapter: dict[str, Any], choice: dict[str, Any]) -> WorldState:
        next_state = deepcopy(state)
        blocked = self._blocked_reason(next_state, choice)
        if blocked:
            return self._apply_blocked(next_state, chapter, choice, blocked)

        deltas = choice.get("effects", {})
        self._apply_deltas(next_state.resources, deltas.get("resources", {}))
        next_state.divergence_score += int(deltas.get("divergence", 0))
        for flag in deltas.get("flags", []):
            if flag not in next_state.flags:
                next_state.flags.append(flag)

        next_state.decisions.append(
            DecisionRecord(
                chapter_id=chapter["id"],
                choice_id=choice["id"],
                title=choice["title"],
                outcome=choice.get("outcome", "局势继续推进"),
                deltas=deltas,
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

    def _blocked_reason(self, state: WorldState, choice: dict[str, Any]) -> str | None:
        requires = choice.get("requires", {})
        for path, minimum in requires.get("min", {}).items():
            value = self._get_path(state.resources, path)
            if value < minimum:
                return f"{path} 低于最低需求 {minimum}"
        for flag in requires.get("flags", []):
            if flag not in state.flags:
                return f"缺少前置条件：{flag}"
        return None

    def _apply_blocked(
        self, state: WorldState, chapter: dict[str, Any], choice: dict[str, Any], reason: str
    ) -> WorldState:
        penalty = choice.get("blocked_penalty", {"resources": {"political.li_dingguo_trust": -2}})
        self._apply_deltas(state.resources, penalty.get("resources", {}))
        state.decisions.append(
            DecisionRecord(
                chapter_id=chapter["id"],
                choice_id=choice["id"],
                title=choice["title"],
                outcome=f"方案被搁置：{reason}",
                deltas=penalty,
            )
        )
        state.chapter_index += 1
        return state

    def _apply_deltas(self, resources: dict[str, Any], deltas: dict[str, int]) -> None:
        for path, delta in deltas.items():
            parts = path.split(".")
            target = resources
            for part in parts[:-1]:
                target = target[part]
            key = parts[-1]
            target[key] = self._clamp(path, target[key] + delta)

    def _get_path(self, resources: dict[str, Any], path: str) -> int:
        target: Any = resources
        for part in path.split("."):
            target = target[part]
        return int(target)

    def _clamp(self, path: str, value: int) -> int:
        value = max(0, value)
        if path.startswith("political.") or path == "military.morale":
            return min(100, value)
        return value
