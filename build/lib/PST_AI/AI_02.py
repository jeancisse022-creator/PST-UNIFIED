from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AI02Module:
    module_id: str = "AI_02"
    role: str = "analyzer"
    description: str = "Analyse structurelle et diagnostique"

    def execute(self, payload: object) -> dict:
        return {"module_id": self.module_id, "role": self.role, "payload": payload}
