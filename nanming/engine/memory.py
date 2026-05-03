from __future__ import annotations

from typing import Any

from nanming.engine.models import ChapterReview, DecisionRecord, MemoryEntry


RESOURCE_LABELS = {
    "military.total_troops": "总兵力",
    "military.combat_ready": "可战兵力",
    "military.morale": "士气",
    "logistics.grain_tons": "粮草",
    "logistics.silver_taels": "白银",
    "political.court_trust": "朝廷信任",
    "political.li_dingguo_trust": "李定国信任",
    "political.sun_kewang_hostility": "孙可望敌意",
    "political.zheng_chenggong_cooperation": "郑氏协作",
}


class MemoryBuilder:
    def build_chapter_review(
        self,
        chapter: dict[str, Any],
        choice: dict[str, Any],
        record: DecisionRecord,
        before_resources: dict[str, Any],
        after_resources: dict[str, Any],
        before_flags: list[str],
        next_time: str,
    ) -> ChapterReview:
        resource_changes = self._resource_changes(before_resources, after_resources)
        gained_flags = record.rule_trace.get("flags_added") or [
            flag for flag in record.deltas.get("flags", []) if flag not in before_flags
        ]
        blocked = bool(record.rule_trace.get("blocked", record.outcome.startswith("方案被搁置")))
        divergence_delta = 0 if blocked else int(
            record.rule_trace.get("divergence_delta", record.deltas.get("divergence", 0))
        )
        current_time = chapter.get("current_time") or chapter.get("date", "")
        summary = self._summary(chapter, choice, record, resource_changes, gained_flags, blocked)

        return ChapterReview(
            chapter_id=chapter["id"],
            chapter_title=chapter["title"],
            choice_id=choice["id"],
            choice_title=choice["title"],
            outcome=record.outcome,
            current_time=current_time,
            next_time=next_time,
            time_spent_months=record.duration_months or int(choice.get("duration_months", 1)),
            historical_actual=chapter.get("historical_actual", ""),
            historical_note=choice.get("historical_note", ""),
            divergence_delta=divergence_delta,
            resource_changes=resource_changes,
            gained_flags=gained_flags,
            blocked=blocked,
            summary=summary,
        )

    def build_memory_entry(self, review: ChapterReview) -> MemoryEntry:
        tags = [review.choice_id, *review.gained_flags]
        if review.blocked:
            tags.append("blocked")

        text = review.summary
        if review.historical_note:
            text = f"{text} 复盘要点：{review.historical_note}"

        return MemoryEntry(
            chapter_id=review.chapter_id,
            current_time=review.current_time,
            kind="chapter_decision",
            title=f"{review.chapter_title}：{review.choice_title}",
            text=text,
            tags=tags,
            importance=self._importance(review),
        )

    def _resource_changes(self, before: dict[str, Any], after: dict[str, Any]) -> dict[str, int]:
        changes: dict[str, int] = {}
        for path in RESOURCE_LABELS:
            before_value = self._get_path(before, path)
            after_value = self._get_path(after, path)
            if before_value is None or after_value is None:
                continue
            delta = int(after_value) - int(before_value)
            if delta:
                changes[path] = delta
        return changes

    def _summary(
        self,
        chapter: dict[str, Any],
        choice: dict[str, Any],
        record: DecisionRecord,
        resource_changes: dict[str, int],
        gained_flags: list[str],
        blocked: bool,
    ) -> str:
        status = "被搁置" if blocked else "已执行"
        parts = [f"{chapter['title']}选择“{choice['title']}”{status}：{record.outcome}"]
        if resource_changes:
            parts.append("主要变化：" + "，".join(self._format_change(path, delta) for path, delta in resource_changes.items()))
        if gained_flags:
            parts.append("形成条件：" + "，".join(gained_flags))
        return " ".join(parts)

    def _format_change(self, path: str, delta: int) -> str:
        label = RESOURCE_LABELS.get(path, path)
        sign = "+" if delta > 0 else ""
        return f"{label}{sign}{delta}"

    def _importance(self, review: ChapterReview) -> int:
        if review.blocked:
            return 2
        if review.divergence_delta >= 7 or {"li_zheng_channel", "sun_contained"} & set(review.gained_flags):
            return 3
        return 1

    def _get_path(self, source: dict[str, Any], path: str) -> Any:
        current: Any = source
        for part in path.split("."):
            if not isinstance(current, dict) or part not in current:
                return None
            current = current[part]
        return current
