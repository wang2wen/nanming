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
    args = parser.parse_args(argv)

    scenario = load_scenario("nanming")
    engine = GameEngine(scenario)
    saves = SaveManager()
    state = saves.load(args.load) if args.load else engine.new_state()

    print(f"{scenario['title']}\n{scenario['description']}")
    while not state.finished:
        print(engine.get_briefing(state))
        raw = input("\n输入选项编号，或输入 s 存档、q 退出：").strip().lower()
        if raw == "q":
            saves.save(state, args.save_name)
            print(f"已保存：saves/{args.save_name}.json")
            return
        if raw == "s":
            saves.save(state, args.save_name)
            print(f"已保存：saves/{args.save_name}.json")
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
