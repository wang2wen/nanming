import unittest

from nanming.scenario.loader import load_scenario
from nanming.tools.data_validator import ScenarioValidator


class ScenarioValidatorTests(unittest.TestCase):
    def test_nanming_data_is_valid(self) -> None:
        result = ScenarioValidator().validate(load_scenario("nanming"))

        self.assertEqual(result.errors, [])

    def test_content_line_assets_are_loaded(self) -> None:
        scenario = load_scenario("nanming")

        self.assertGreaterEqual(len(scenario["characters"]), 15)
        self.assertGreaterEqual(len(scenario["factions"]), 6)
        self.assertGreaterEqual(len(scenario["events"]), 20)
        self.assertGreaterEqual(len(scenario["regions"]), 12)
        self.assertGreaterEqual(len(scenario["missions"]), 10)
        self.assertGreaterEqual(len(scenario["constraints"]), 10)
        self.assertGreaterEqual(len(scenario["narrative_templates"]), 10)

    def test_validator_catches_unknown_event_participant(self) -> None:
        scenario = load_scenario("nanming")
        event = next(item for item in scenario["events"] if item["id"] == "li_dingguo_enters_guangxi")
        event["participants"].append("missing_person")

        result = ScenarioValidator().validate(scenario)

        self.assertIn(
            "event li_dingguo_enters_guangxi references unknown participant missing_person",
            result.errors,
        )

    def test_validator_catches_flag_required_before_it_can_be_produced(self) -> None:
        scenario = load_scenario("nanming")
        scenario["chapters"][0]["choices"][0]["requires"] = {"flags": ["future_flag"]}
        scenario["chapters"][1]["choices"][0]["effects"]["flags"].append("future_flag")

        result = ScenarioValidator().validate(scenario)

        self.assertIn(
            "choice prepare_logistics requires flag future_flag before any earlier chapter can produce it",
            result.errors,
        )

    def test_validator_catches_extreme_resource_delta(self) -> None:
        scenario = load_scenario("nanming")
        scenario["chapters"][0]["choices"][0]["effects"]["resources"]["military.morale"] = -99

        result = ScenarioValidator().validate(scenario)

        self.assertIn(
            "choice prepare_logistics changes military.morale by -99, exceeds limit 30",
            result.errors,
        )

    def test_validator_catches_unknown_faction_region(self) -> None:
        scenario = load_scenario("nanming")
        scenario["factions"][0]["territory"].append("missing_region")

        result = ScenarioValidator().validate(scenario)

        self.assertIn(
            "faction daxi_li references unknown region missing_region",
            result.errors,
        )

    def test_validator_catches_unknown_event_region(self) -> None:
        scenario = load_scenario("nanming")
        scenario["events"][0]["regions"].append("missing_region")

        result = ScenarioValidator().validate(scenario)

        self.assertIn(
            "event sun_controls_anlong references unknown region missing_region",
            result.errors,
        )


if __name__ == "__main__":
    unittest.main()
