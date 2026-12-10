from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class PSTCinematic:
    channel: str = "cinema"

    def scene_plan(self, scene_id: str, shots: int = 1) -> Dict[str, object]:
        return {"channel": self.channel, "scene_id": scene_id, "shots": max(1, shots)}
