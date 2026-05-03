from __future__ import annotations

from copy import deepcopy

from nanming.engine.memory import MemoryBuilder
from nanming.engine.models import DecisionRecord, WorldState
from nanming.narrative.generator import NarrativeGenerator
from nanming.rules.adjudicator import Adjudicator


class GameEngine:
    def __init__(self, scenario: dict) -> None:
        self.scenario = scenario
        self.adjudicator = Adjudicator()
        self.narrative = NarrativeGenerator()
        self.memory = MemoryBuilder()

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
        before_resources = deepcopy(state.resources)
        before_flags = list(state.flags)
        next_state = self.adjudicator.apply_choice(state, chapter, choice)
        record = next_state.decisions[-1]
        self._record_chapter_memory(
            next_state,
            chapter,
            choice,
            record,
            before_resources,
            before_flags,
        )
        review_text = self.narrative.chapter_review(next_state.chapter_reviews[-1])
        if self.current_chapter(next_state) is None:
            self.finish(next_state)
            return next_state, self.narrative.decision_result(record) + review_text + self.narrative.ending(next_state)
        return next_state, self.narrative.decision_result(record) + review_text

    def finish(self, state: WorldState) -> None:
        if not state.finished:
            state.ending = self.adjudicator.evaluate_ending(state, self.scenario)
            state.finished = True

    def campaign_recap(self, state: WorldState) -> str:
        return self.narrative.campaign_recap(state)

    def memory_line(self, state: WorldState) -> str:
        return self.narrative.memory_line(state)

    def _record_chapter_memory(
        self,
        state: WorldState,
        chapter: dict,
        choice: dict,
        record: DecisionRecord,
        before_resources: dict,
        before_flags: list[str],
    ) -> None:
        next_chapter = self.current_chapter(state)
        next_time = "结局" if next_chapter is None else next_chapter.get("current_time") or next_chapter.get("date", "")
        review = self.memory.build_chapter_review(
            chapter=chapter,
            choice=choice,
            record=record,
            before_resources=before_resources,
            after_resources=state.resources,
            before_flags=before_flags,
            next_time=next_time,
        )
        state.chapter_reviews.append(review)
        state.memory_line.append(self.memory.build_memory_entry(review))
        state.elapsed_months += review.time_spent_months
