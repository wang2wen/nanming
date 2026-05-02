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
        self.assertEqual(state.ending["name"], "Tier 2：延缓败局")
        self.assertEqual(len(state.decisions), 5)

    def test_high_performance_path_can_reach_tier_three(self) -> None:
        state = self.engine.new_state()
        for choice in [1, 2, 3, 1, 3]:
            state, _ = self.engine.submit_choice(state, choice)

        self.assertTrue(state.finished)
        self.assertEqual(state.ending["name"], "Tier 3：局部改写")

    def test_blocked_choice_still_advances_with_penalty(self) -> None:
        state = self.engine.new_state()
        state.resources["logistics"]["grain_tons"] = 1000
        state, _ = self.engine.submit_choice(state, 1)
        state, _ = self.engine.submit_choice(state, 2)

        self.assertIn("方案被搁置", state.decisions[-1].outcome)
        self.assertEqual(state.chapter_index, 2)


if __name__ == "__main__":
    unittest.main()
