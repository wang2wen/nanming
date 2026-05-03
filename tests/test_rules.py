import unittest

from nanming.rules.resource_calculator import ResourceCalculator


class ResourceCalculatorTests(unittest.TestCase):
    def test_resource_changes_are_clamped_and_report_actual_delta(self) -> None:
        resources = {
            "military": {"morale": 95},
            "logistics": {"grain_tons": 100},
            "political": {"li_dingguo_trust": 3},
        }

        result = ResourceCalculator().apply(
            resources,
            {
                "military.morale": 12,
                "logistics.grain_tons": -150,
                "political.li_dingguo_trust": -5,
            },
        )

        self.assertEqual(resources["military"]["morale"], 100)
        self.assertEqual(resources["logistics"]["grain_tons"], 0)
        self.assertEqual(resources["political"]["li_dingguo_trust"], 0)
        self.assertEqual(result.applied["military.morale"], 5)
        self.assertEqual(result.applied["logistics.grain_tons"], -100)


if __name__ == "__main__":
    unittest.main()
