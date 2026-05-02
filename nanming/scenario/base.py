from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Scenario(ABC):
    @abstractmethod
    def load(self) -> dict[str, Any]:
        """Return the complete scenario definition."""
