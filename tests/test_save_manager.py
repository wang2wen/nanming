import unittest
from pathlib import Path

from nanming.engine.game import GameEngine
from nanming.engine.models import WorldState
from nanming.persistence.save_manager import SaveManager
from nanming.scenario.loader import load_scenario


class SaveManagerTests(unittest.TestCase):
    def test_save_round_trip_preserves_review_and_memory(self) -> None:
        engine = GameEngine(load_scenario("nanming"))
        state = engine.new_state()
        state, _ = engine.submit_choice(state, 1)

        temp_root = Path(".tmp") / "save_manager_tests"
        temp_root.mkdir(parents=True, exist_ok=True)
        saves = SaveManager(temp_root)
        saves.save(state, "slot_a")
        loaded = saves.load("slot_a")
        listed = saves.list_saves()

        self.assertEqual(len(loaded.chapter_reviews), 1)
        self.assertEqual(len(loaded.memory_line), 1)
        self.assertEqual(loaded.elapsed_months, 2)
        self.assertEqual(len(listed), 1)
        self.assertEqual(listed[0].name, "slot_a")
        self.assertEqual(listed[0].decisions, 1)

    def test_old_save_shape_still_loads(self) -> None:
        raw = {
            "chapter_index": 0,
            "resources": load_scenario("nanming")["initial_state"]["resources"],
            "flags": [],
            "decisions": [],
            "divergence_score": 0,
            "finished": False,
            "ending": None,
        }

        state = WorldState.from_dict(raw)

        self.assertEqual(state.chapter_reviews, [])
        self.assertEqual(state.memory_line, [])
        self.assertEqual(state.elapsed_months, 0)


if __name__ == "__main__":
    unittest.main()
