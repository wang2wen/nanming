import unittest

from nanming.scenario.loader import load_scenario
from nanming.tools.data_validator import ScenarioValidator


class ScenarioValidatorTests(unittest.TestCase):
    def test_nanming_data_is_valid(self) -> None:
        result = ScenarioValidator().validate(load_scenario("nanming"))

        self.assertEqual(result.errors, [])

    def test_validator_catches_unknown_event_participant(self) -> None:
        scenario = load_scenario("nanming")
        scenario["events"][0]["participants"].append("missing_person")

        result = ScenarioValidator().validate(scenario)

        self.assertIn(
            "event li_dingguo_enters_guangxi references unknown participant missing_person",
            result.errors,
        )


if __name__ == "__main__":
    unittest.main()
