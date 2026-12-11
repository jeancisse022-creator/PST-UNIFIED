from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class PSTDesign:
    unit: str = "prc"

    def layout_spec(self, columns: int = 1, gap_prc: float = 2.0) -> Dict[str, object]:
        return {"unit": self.unit, "columns": max(1, columns), "gap_prc": gap_prc}
