from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from nanming.scenario.loader import load_scenario
from nanming.tools.data_validator import ScenarioValidator


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Nanming scenario data")
    parser.add_argument("--scenario", default="nanming")
    args = parser.parse_args()

    result = ScenarioValidator().validate(load_scenario(args.scenario))
    if result.ok:
        print("Scenario data OK")
        return 0

    print("Scenario data errors:", file=sys.stderr)
    for error in result.errors:
        print(f"- {error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
