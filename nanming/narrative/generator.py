from __future__ import annotations

from nanming.engine.memory import RESOURCE_LABELS
from nanming.engine.models import ChapterReview, DecisionRecord, MemoryEntry, WorldState


class NarrativeGenerator:
    def chapter_briefing(self, state: WorldState, chapter: dict) -> str:
        resources = state.resources
        lines = [
            f"\n{chapter['title']}  {chapter['date']}",
            "=" * 48,
            chapter["briefing"],
        ]
        self._append_optional_list(lines, "章节目标", chapter.get("objectives"))
        self._append_optional_list(lines, "历史压力", chapter.get("pressures"))
        self._append_optional_list(lines, "待决事项", chapter.get("pending_items"))
        if chapter.get("historical_actual"):
            lines.extend(["", "【历史参照】", chapter["historical_actual"]])

        lines.extend([
            "",
            "【当前态势】",
            f"可战兵力：{resources['military']['combat_ready']}  士气：{resources['military']['morale']}",
            f"粮草：{resources['logistics']['grain_tons']} 吨  白银：{resources['logistics']['silver_taels']} 两",
            (
                "政治："
                f"李定国信任 {resources['political']['li_dingguo_trust']} / "
                f"孙可望敌意 {resources['political']['sun_kewang_hostility']} / "
                f"郑氏协作 {resources['political']['zheng_chenggong_cooperation']}"
            ),
            "",
            "【可选策略】",
        ])
        for index, choice in enumerate(chapter["choices"], start=1):
            lines.append(f"{index}. {choice['title']} - {choice['summary']}")
            for label, key in (
                ("代价", "cost"),
                ("风险", "risk"),
                ("预期后果", "consequence_preview"),
                ("历史参照", "historical_note"),
            ):
                if choice.get(key):
                    lines.append(f"   {label}：{choice[key]}")
        return "\n".join(lines)

    def decision_result(self, record: DecisionRecord) -> str:
        return f"\n【判定】{record.outcome}\n"

    def chapter_review(self, review: ChapterReview) -> str:
        lines = [
            f"\n【章节复盘】{review.chapter_title}",
            f"时间推进：{review.current_time} -> {review.next_time}（耗时 {review.time_spent_months} 个月）",
            f"策略选择：{review.choice_title}",
            f"判定结果：{review.outcome}",
        ]
        if review.resource_changes:
            lines.append("资源变化：" + "；".join(self._format_change(path, delta) for path, delta in review.resource_changes.items()))
        if review.gained_flags:
            lines.append("新增条件：" + "，".join(review.gained_flags))
        if review.historical_actual:
            lines.append(f"历史参照：{review.historical_actual}")
        if review.historical_note:
            lines.append(f"复盘判断：{review.historical_note}")
        lines.append(f"历史偏离：+{review.divergence_delta}")
        return "\n".join(lines)

    def campaign_recap(self, state: WorldState) -> str:
        if not state.chapter_reviews:
            return "\n【章节复盘】尚无已完成章节。"
        lines = [
            "\n【章节复盘】",
            f"已完成章节：{len(state.chapter_reviews)}  累计耗时：{state.elapsed_months} 个月  历史偏离度：{state.divergence_score}",
        ]
        for review in state.chapter_reviews:
            lines.extend([
                "",
                f"{review.chapter_id}. {review.chapter_title} / {review.choice_title}",
                f"   {review.summary}",
            ])
            if review.historical_note:
                lines.append(f"   复盘判断：{review.historical_note}")
        return "\n".join(lines)

    def memory_line(self, state: WorldState) -> str:
        if not state.memory_line:
            return "\n【记忆线】尚无长期记忆。"
        lines = ["\n【记忆线】"]
        for entry in state.memory_line:
            lines.append(self.memory_entry(entry))
        return "\n".join(lines)

    def memory_entry(self, entry: MemoryEntry) -> str:
        tags = f"  标签：{', '.join(entry.tags)}" if entry.tags else ""
        return f"- [{entry.current_time}] {entry.title}（重要度 {entry.importance}）\n  {entry.text}{tags}"

    def ending(self, state: WorldState) -> str:
        if not state.ending:
            return "结局尚未判定。"
        return (
            f"\n{state.ending['name']}\n"
            f"{'=' * 48}\n"
            f"{state.ending['text']}\n\n"
            f"历史偏离度：{state.divergence_score}\n"
            f"关键决策数：{len(state.decisions)}"
        )

    def _append_optional_list(self, lines: list[str], title: str, items: list[str] | None) -> None:
        if not items:
            return
        lines.extend(["", f"【{title}】"])
        for item in items:
            lines.append(f"- {item}")

    def _format_change(self, path: str, delta: int) -> str:
        label = RESOURCE_LABELS.get(path, path)
        sign = "+" if delta > 0 else ""
        return f"{label} {sign}{delta}"
