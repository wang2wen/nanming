import unittest

from nanming.engine.game import GameEngine
from nanming.scenario.loader import load_scenario


class GameEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = GameEngine(load_scenario("nanming"))

    def test_full_tier_two_path_finishes(self) -> None:
        state = self.engine.new_state()
        for choice in [1, 1, 1, 3, 3]:
            state, _ = self.engine.submit_choice(state, choice)

        self.assertTrue(state.finished)
        self.assertTrue(state.ending["name"].startswith("Tier 2"))
        self.assertEqual(len(state.decisions), 5)

    def test_high_performance_path_can_reach_tier_three(self) -> None:
        state = self.engine.new_state()
        for choice in [1, 2, 3, 1, 3]:
            state, _ = self.engine.submit_choice(state, choice)

        self.assertTrue(state.finished)
        self.assertTrue(state.ending["name"].startswith("Tier 3"))

    def test_blocked_choice_still_advances_with_penalty(self) -> None:
        state = self.engine.new_state()
        state.resources["logistics"]["grain_tons"] = 1000
        state, _ = self.engine.submit_choice(state, 1)
        state, _ = self.engine.submit_choice(state, 2)

        self.assertTrue(state.decisions[-1].outcome.startswith("方案被搁置"))
        self.assertEqual(state.chapter_index, 2)

    def test_first_chapter_briefing_includes_deepened_decision_context(self) -> None:
        briefing = self.engine.get_briefing(self.engine.new_state())

        self.assertIn("【章节目标】", briefing)
        self.assertIn("【历史压力】", briefing)
        self.assertIn("【待决事项】", briefing)
        self.assertIn("【历史参照】", briefing)
        self.assertIn("代价：粮草 -450", briefing)
        self.assertIn("风险：孙可望会认为", briefing)
        self.assertIn("预期后果：提高李定国信任", briefing)


if __name__ == "__main__":
    unittest.main()
