from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass
class PSTUcceEngine:
    registry: Dict[str, Any] = field(default_factory=dict)

    def register_ucce(self, key: str, value: Any) -> Dict[str, Any]:
        self.registry[key] = value
        return {"registered": key, "total": len(self.registry)}
