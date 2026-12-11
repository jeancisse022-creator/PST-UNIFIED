from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class PSTGame:
    engine: str = "pst_game"
    state: Dict[str, object] = field(default_factory=lambda: {"tick": 0, "running": True})

    def step(self, dt: float = 1.0) -> Dict[str, object]:
        self.state["tick"] = int(self.state.get("tick", 0)) + 1
        self.state["last_dt"] = dt
        return dict(self.state)
