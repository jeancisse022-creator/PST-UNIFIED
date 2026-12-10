from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

SENSITIVE_DOMAINS = {"sante", "finance", "securite", "juridique"}


@dataclass
class PSTAiGuard:
    threshold: float = 78.0

    def check(self, confidence_prc: float, domain: str = "general") -> Dict[str, object]:
        hrev = domain.lower() in SENSITIVE_DOMAINS
        allowed = confidence_prc >= 70.0 and not hrev
        human_review = hrev or confidence_prc < self.threshold
        return {
            "domain": domain,
            "confidence_prc": confidence_prc,
            "threshold": self.threshold,
            "allowed": allowed,
            "human_review": human_review,
        }
