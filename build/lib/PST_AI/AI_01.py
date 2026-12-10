from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AI01Module:
    module_id: str = "AI_01"
    role: str = "error_detector"
    description: str = "Détection d'erreurs et anomalies"

    def execute(self, payload: object) -> dict:
        return {"module_id": self.module_id, "role": self.role, "payload": payload}
