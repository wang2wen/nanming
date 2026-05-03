from __future__ import annotations

import argparse
import sys

from nanming.engine.game import GameEngine
from nanming.persistence.save_manager import SaveManager
from nanming.scenario.loader import load_scenario


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="南明残局 CLI MVP")
    parser.add_argument("--load", help="读取存档名或路径")
    parser.add_argument("--save-name", default="autosave", help="自动存档名称")
    parser.add_argument("--list-saves", action="store_true", help="列出已有存档")
    args = parser.parse_args(argv)

    saves = SaveManager()
    if args.list_saves:
        listed = saves.list_saves()
        if not listed:
            print("尚无存档。")
            return
        for item in listed:
            status = "已完结" if item.finished else f"第 {item.chapter_index + 1} 章前"
            print(f"{item.name}  {status}  决策 {item.decisions}  {item.saved_at}  {item.path}")
        return

    scenario = load_scenario("nanming")
    engine = GameEngine(scenario)
    state = saves.load(args.load) if args.load else engine.new_state()

    print(f"{scenario['title']}\n{scenario['description']}")
    while not state.finished:
        print(engine.get_briefing(state))
        raw = input("\n输入选项编号，或输入 s 存档、r 复盘、m 记忆线、q 退出：").strip().lower()
        if raw == "q":
            saves.save(state, args.save_name)
            print(f"已保存：saves/{args.save_name}.json")
            return
        if raw == "s":
            saves.save(state, args.save_name)
            print(f"已保存：saves/{args.save_name}.json")
            continue
        if raw == "r":
            print(engine.campaign_recap(state))
            continue
        if raw == "m":
            print(engine.memory_line(state))
            continue
        try:
            state, result = engine.submit_choice(state, int(raw))
        except (ValueError, TypeError) as exc:
            print(f"输入无效：{exc}", file=sys.stderr)
            continue
        print(result)
        saves.save(state, args.save_name)
        if state.finished:
            return

    print(engine.narrative.ending(state))
