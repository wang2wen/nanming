from __future__ import annotations

from nanming.engine.models import DecisionRecord, WorldState


class NarrativeGenerator:
    def chapter_briefing(self, state: WorldState, chapter: dict) -> str:
        resources = state.resources
        lines = [
            f"\n{chapter['title']}  {chapter['date']}",
            "=" * 48,
            chapter["briefing"],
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
        ]
        for index, choice in enumerate(chapter["choices"], start=1):
            lines.append(f"{index}. {choice['title']} - {choice['summary']}")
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
