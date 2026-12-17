from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AI04Module:
    module_id: str = "AI_04"
    role: str = "comparator"
    description: str = "Comparaison d'états et de sorties"

    def execute(self, payload: object) -> dict:
        return {"module_id": self.module_id, "role": self.role, "payload": payload}
