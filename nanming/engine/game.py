from __future__ import annotations

from nanming.engine.models import WorldState
from nanming.narrative.generator import NarrativeGenerator
from nanming.rules.adjudicator import Adjudicator


class GameEngine:
    def __init__(self, scenario: dict) -> None:
        self.scenario = scenario
        self.adjudicator = Adjudicator()
        self.narrative = NarrativeGenerator()

    def new_state(self) -> WorldState:
        return WorldState.from_initial(self.scenario["initial_state"])

    def current_chapter(self, state: WorldState) -> dict | None:
        chapters = self.scenario["chapters"]
        if state.chapter_index >= len(chapters):
            return None
        return chapters[state.chapter_index]

    def get_briefing(self, state: WorldState) -> str:
        chapter = self.current_chapter(state)
        if chapter is None:
            self.finish(state)
            return self.narrative.ending(state)
        return self.narrative.chapter_briefing(state, chapter)

    def submit_choice(self, state: WorldState, choice_number: int) -> tuple[WorldState, str]:
        chapter = self.current_chapter(state)
        if chapter is None:
            self.finish(state)
            return state, self.narrative.ending(state)
        if choice_number < 1 or choice_number > len(chapter["choices"]):
            raise ValueError("选项编号无效")

        choice = chapter["choices"][choice_number - 1]
        next_state = self.adjudicator.apply_choice(state, chapter, choice)
        record = next_state.decisions[-1]
        if self.current_chapter(next_state) is None:
            self.finish(next_state)
            return next_state, self.narrative.decision_result(record) + self.narrative.ending(next_state)
        return next_state, self.narrative.decision_result(record)

    def finish(self, state: WorldState) -> None:
        if not state.finished:
            state.ending = self.adjudicator.evaluate_ending(state, self.scenario)
            state.finished = True
