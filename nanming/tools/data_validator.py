from __future__ import annotations

from dataclasses import dataclass
from typing import Any


RESOURCE_ROOTS = {"military", "logistics", "political"}
LEGACY_REGION_IDS = {
    "yunnan",
    "guizhou",
    "guangxi_west",
    "anlong",
    "fujian_coast",
    "sea_routes",
    "huguang",
    "guangdong",
    "jiangnan",
}
DATASET_KEYS = (
    "characters",
    "factions",
    "events",
    "regions",
    "missions",
    "constraints",
    "narrative_templates",
)
PERCENT_PATHS = {
    "military.morale",
    "political.court_trust",
    "political.li_dingguo_trust",
    "political.sun_kewang_hostility",
    "political.zheng_chenggong_cooperation"
}
RESOURCE_DELTA_LIMITS = {
    "military.total_troops": 20000,
    "military.combat_ready": 15000,
    "military.morale": 30,
    "logistics.grain_tons": 2000,
    "logistics.silver_taels": 50000,
    "political.court_trust": 30,
    "political.li_dingguo_trust": 30,
    "political.sun_kewang_hostility": 30,
    "political.zheng_chenggong_cooperation": 35,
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
        self._validate_regions(scenario, errors)
        self._validate_missions(scenario, errors)
        self._validate_constraints(scenario, errors)
        self._validate_narrative_templates(scenario, errors)
        return ValidationResult(errors)

    def _validate_ids(self, scenario: dict[str, Any], errors: list[str]) -> None:
        for key in DATASET_KEYS:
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
                for path, delta in self._resource_deltas(choice).items():
                    limit = RESOURCE_DELTA_LIMITS.get(path)
                    if limit is not None and abs(int(delta)) > limit:
                        errors.append(f"choice {choice_id} changes {path} by {delta}, exceeds limit {limit}")
        self._validate_flag_flow(scenario, errors)

    def _validate_events(self, scenario: dict[str, Any], errors: list[str]) -> None:
        character_ids = {item["id"] for item in scenario.get("characters", [])}
        chapter_ids = {item["id"] for item in scenario.get("chapters", [])}
        region_ids = {item["id"] for item in scenario.get("regions", [])}
        for event in scenario.get("events", []):
            if event.get("chapter_id") not in chapter_ids:
                errors.append(f"event {event.get('id')} references unknown chapter")
            for participant in event.get("participants", []):
                if participant not in character_ids:
                    errors.append(f"event {event.get('id')} references unknown participant {participant}")
            for region in event.get("regions", []):
                if region_ids and region not in region_ids:
                    errors.append(f"event {event.get('id')} references unknown region {region}")

    def _validate_regions(self, scenario: dict[str, Any], errors: list[str]) -> None:
        region_ids = {item["id"] for item in scenario.get("regions", [])}
        known_region_ids = region_ids or LEGACY_REGION_IDS
        faction_ids = {item["id"] for item in scenario.get("factions", [])}

        for faction in scenario.get("factions", []):
            for territory in faction.get("territory", []):
                if territory not in known_region_ids:
                    errors.append(f"faction {faction.get('id')} references unknown region {territory}")

        for region in scenario.get("regions", []):
            controller = region.get("controller")
            if controller and controller not in faction_ids:
                errors.append(f"region {region.get('id')} references unknown controller {controller}")
            for neighbor in region.get("neighbors", []):
                if neighbor not in region_ids:
                    errors.append(f"region {region.get('id')} references unknown neighbor {neighbor}")

    def _validate_missions(self, scenario: dict[str, Any], errors: list[str]) -> None:
        chapter_ids = {item["id"] for item in scenario.get("chapters", [])}
        chapter_flags = self._produced_flags_by_chapter(scenario)

        for mission in scenario.get("missions", []):
            chapter_id = mission.get("chapter_id")
            if chapter_id not in chapter_ids:
                errors.append(f"mission {mission.get('id')} references unknown chapter")
            available_flags = set().union(
                *(flags for cid, flags in chapter_flags.items() if isinstance(chapter_id, int) and cid < chapter_id)
            )
            for flag in mission.get("required_flags", []):
                if flag not in available_flags:
                    errors.append(f"mission {mission.get('id')} requires unavailable flag {flag}")
            for path in mission.get("resource_focus", []):
                if path.split(".")[0] not in RESOURCE_ROOTS:
                    errors.append(f"mission {mission.get('id')} uses unknown resource path {path}")

    def _validate_constraints(self, scenario: dict[str, Any], errors: list[str]) -> None:
        for constraint in scenario.get("constraints", []):
            if constraint.get("severity") not in {"hard", "soft", "warning"}:
                errors.append(f"constraint {constraint.get('id')} has invalid severity")
            self._validate_typed_refs("constraint", constraint, scenario, errors)

    def _validate_narrative_templates(self, scenario: dict[str, Any], errors: list[str]) -> None:
        for template in scenario.get("narrative_templates", []):
            if not template.get("template"):
                errors.append(f"narrative_template {template.get('id')} missing template")
            self._validate_typed_refs("narrative_template", template, scenario, errors)

    def _resource_paths(self, choice: dict[str, Any]) -> list[str]:
        paths = list(choice.get("effects", {}).get("resources", {}).keys())
        paths.extend(choice.get("blocked_penalty", {}).get("resources", {}).keys())
        paths.extend(choice.get("requires", {}).get("min", {}).keys())
        return paths

    def _resource_deltas(self, choice: dict[str, Any]) -> dict[str, int]:
        deltas = dict(choice.get("effects", {}).get("resources", {}))
        deltas.update(choice.get("blocked_penalty", {}).get("resources", {}))
        return deltas

    def _validate_flag_flow(self, scenario: dict[str, Any], errors: list[str]) -> None:
        available_flags = set(scenario.get("initial_state", {}).get("flags", []))
        for chapter in scenario.get("chapters", []):
            produced_in_chapter: set[str] = set()
            for choice in chapter.get("choices", []):
                choice_id = choice.get("id")
                for flag in choice.get("requires", {}).get("flags", []):
                    if flag not in available_flags:
                        errors.append(f"choice {choice_id} requires flag {flag} before any earlier chapter can produce it")
                produced_in_chapter.update(choice.get("effects", {}).get("flags", []))
            available_flags.update(produced_in_chapter)

    def _get_path(self, resources: dict[str, Any], path: str) -> Any:
        current: Any = resources
        for part in path.split("."):
            if not isinstance(current, dict) or part not in current:
                return None
            current = current[part]
        return current

    def _produced_flags_by_chapter(self, scenario: dict[str, Any]) -> dict[int, set[str]]:
        produced: dict[int, set[str]] = {}
        for chapter in scenario.get("chapters", []):
            chapter_id = chapter.get("id")
            if not isinstance(chapter_id, int):
                continue
            for choice in chapter.get("choices", []):
                produced.setdefault(chapter_id, set()).update(choice.get("effects", {}).get("flags", []))
        return produced

    def _validate_typed_refs(
        self,
        label: str,
        item: dict[str, Any],
        scenario: dict[str, Any],
        errors: list[str],
    ) -> None:
        reference_sets = {
            "character": {entry["id"] for entry in scenario.get("characters", [])},
            "faction": {entry["id"] for entry in scenario.get("factions", [])},
            "event": {entry["id"] for entry in scenario.get("events", [])},
            "region": {entry["id"] for entry in scenario.get("regions", [])},
            "mission": {entry["id"] for entry in scenario.get("missions", [])},
            "constraint": {entry["id"] for entry in scenario.get("constraints", [])},
            "chapter": {str(entry["id"]) for entry in scenario.get("chapters", [])},
        }
        for ref in item.get("applies_to", []):
            if ref == "global":
                continue
            if ":" not in ref:
                errors.append(f"{label} {item.get('id')} has untyped reference {ref}")
                continue
            ref_type, ref_id = ref.split(":", 1)
            if ref_type not in reference_sets or ref_id not in reference_sets[ref_type]:
                errors.append(f"{label} {item.get('id')} references unknown {ref}")


def validate_or_raise(scenario: dict[str, Any]) -> None:
    result = ScenarioValidator().validate(scenario)
    if not result.ok:
        raise ValueError("\n".join(result.errors))
