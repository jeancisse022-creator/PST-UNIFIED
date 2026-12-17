from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class PSTAnimation:
    fps: int = 60

    def frame_duration_ms(self) -> float:
        return round(1000.0 / max(1, self.fps), 3)

    def timeline_info(self, frames: int) -> Dict[str, object]:
        return {
            "fps": self.fps,
            "frames": frames,
            "duration_sec": round(frames / max(1, self.fps), 3),
        }
