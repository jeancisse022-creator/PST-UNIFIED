from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AI05Module:
    module_id: str = "AI_05"
    role: str = "security_guard"
    description: str = "Sécurité et garde-fous"

    def execute(self, payload: object) -> dict:
        return {"module_id": self.module_id, "role": self.role, "payload": payload}
