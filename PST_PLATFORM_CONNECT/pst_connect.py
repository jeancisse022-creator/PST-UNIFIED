from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class PSTConnect:
    status: str = "linked"

    def handshake(self, target: str) -> Dict[str, str]:
        return {"target": target, "status": self.status}
