from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class PSTJusticeAI:
    require_human_review: bool = True

    def evaluate_case(self, case_id: str, summary: str) -> Dict[str, object]:
        return {
            "case_id": case_id,
            "summary": summary,
            "decision": "pending_human_review" if self.require_human_review else "advisory",
            "human_review": self.require_human_review,
        }
