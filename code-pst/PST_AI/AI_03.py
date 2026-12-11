from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AI03Module:
    module_id: str = "AI_03"
    role: str = "learner"
    description: str = "Apprentissage et adaptation"

    def execute(self, payload: object) -> dict:
        return {"module_id": self.module_id, "role": self.role, "payload": payload}
