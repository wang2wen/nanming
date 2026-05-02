from __future__ import annotations

from nanming.engine.models import DecisionRecord, WorldState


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
