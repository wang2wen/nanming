from __future__ import annotations

from dataclasses import dataclass
from typing import Any


RESOURCE_ROOTS = {"military", "logistics", "political"}
PERCENT_PATHS = {
    "military.morale",
    "political.court_trust",
    "political.li_dingguo_trust",
    "political.sun_kewang_hostility",
    "political.zheng_chenggong_cooperation"
}


@dataclass
class ValidationResult:
    errors: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


class ScenarioValidator:
    def validate(self, scenario: dict[str, Any]) -> ValidationResult:
        errors: list[str] = []
        self._validate_ids(scenario, errors)
        self._validate_initial_state(scenario, errors)
        self._validate_chapters(scenario, errors)
        self._validate_events(scenario, errors)
        return ValidationResult(errors)

    def _validate_ids(self, scenario: dict[str, Any], errors: list[str]) -> None:
        for key in ("characters", "factions", "events"):
            ids = [item.get("id") for item in scenario.get(key, [])]
            missing = [index for index, item_id in enumerate(ids) if not item_id]
            if missing:
                errors.append(f"{key} has missing ids at indexes {missing}")
            duplicates = sorted({item_id for item_id in ids if ids.count(item_id) > 1})
            if duplicates:
                errors.append(f"{key} has duplicate ids: {duplicates}")

        character_ids = {item["id"] for item in scenario.get("characters", [])}
        faction_ids = {item["id"] for item in scenario.get("factions", [])}
        for character in scenario.get("characters", []):
            if character.get("faction") not in faction_ids:
                errors.append(f"character {character.get('id')} references unknown faction")
        for faction in scenario.get("factions", []):
            leader = faction.get("leader")
            if leader and leader not in character_ids:
                errors.append(f"faction {faction.get('id')} references unknown leader {leader}")

    def _validate_initial_state(self, scenario: dict[str, Any], errors: list[str]) -> None:
        resources = scenario.get("initial_state", {}).get("resources", {})
        for root in RESOURCE_ROOTS:
            if root not in resources:
                errors.append(f"initial_state.resources missing {root}")
        for path in PERCENT_PATHS:
            value = self._get_path(resources, path)
            if value is None or not 0 <= value <= 100:
                errors.append(f"{path} must be between 0 and 100")

    def _validate_chapters(self, scenario: dict[str, Any], errors: list[str]) -> None:
        chapters = scenario.get("chapters", [])
        chapter_ids = [chapter.get("id") for chapter in chapters]
        if chapter_ids != list(range(1, len(chapters) + 1)):
            errors.append("chapter ids must be contiguous starting at 1")

        choice_ids: set[str] = set()
        for chapter in chapters:
            if len(chapter.get("choices", [])) < 2:
                errors.append(f"chapter {chapter.get('id')} needs at least 2 choices")
            if not chapter.get("current_time"):
                errors.append(f"chapter {chapter.get('id')} missing current_time")
            if not chapter.get("historical_actual"):
                errors.append(f"chapter {chapter.get('id')} missing historical_actual")
            if not isinstance(chapter.get("time_limit_months"), int) or chapter.get("time_limit_months") <= 0:
                errors.append(f"chapter {chapter.get('id')} needs positive time_limit_months")
            for choice in chapter.get("choices", []):
                choice_id = choice.get("id")
                if choice_id in choice_ids:
                    errors.append(f"duplicate choice id: {choice_id}")
                choice_ids.add(choice_id)
                if not isinstance(choice.get("duration_months"), int) or choice.get("duration_months") <= 0:
                    errors.append(f"choice {choice_id} needs positive duration_months")
                for field in ("cost", "risk", "consequence_preview", "historical_note"):
                    if not choice.get(field):
                        errors.append(f"choice {choice_id} missing {field}")
                for path in self._resource_paths(choice):
                    if path.split(".")[0] not in RESOURCE_ROOTS:
                        errors.append(f"choice {choice_id} uses unknown resource path {path}")

    def _validate_events(self, scenario: dict[str, Any], errors: list[str]) -> None:
        character_ids = {item["id"] for item in scenario.get("characters", [])}
        chapter_ids = {item["id"] for item in scenario.get("chapters", [])}
        for event in scenario.get("events", []):
            if event.get("chapter_id") not in chapter_ids:
                errors.append(f"event {event.get('id')} references unknown chapter")
            for participant in event.get("participants", []):
                if participant not in character_ids:
                    errors.append(f"event {event.get('id')} references unknown participant {participant}")

    def _resource_paths(self, choice: dict[str, Any]) -> list[str]:
        paths = list(choice.get("effects", {}).get("resources", {}).keys())
        paths.extend(choice.get("blocked_penalty", {}).get("resources", {}).keys())
        paths.extend(choice.get("requires", {}).get("min", {}).keys())
        return paths

    def _get_path(self, resources: dict[str, Any], path: str) -> Any:
        current: Any = resources
        for part in path.split("."):
            if not isinstance(current, dict) or part not in current:
                return None
            current = current[part]
        return current


def validate_or_raise(scenario: dict[str, Any]) -> None:
    result = ScenarioValidator().validate(scenario)
    if not result.ok:
        raise ValueError("\n".join(result.errors))
