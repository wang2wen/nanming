from __future__ import annotations

from nanming.scenario.nanming import NanmingScenario


def load_scenario(name: str = "nanming") -> dict:
    if name != "nanming":
        raise ValueError(f"Unsupported scenario: {name}")
    return NanmingScenario().load()
