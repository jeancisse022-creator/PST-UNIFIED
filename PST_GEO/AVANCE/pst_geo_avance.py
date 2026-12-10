from __future__ import annotations

from typing import Dict, Tuple
from PST_GEO.MODERNE.pst_geo_moderne import PSTGeoModerne


class PSTGeoAvance(PSTGeoModerne):
    mode = "geo_avance"

    def route_summary(
        self, origin: Tuple[float, float], destination: Tuple[float, float]
    ) -> Dict[str, object]:
        dist = self.haversine_km(origin[0], origin[1], destination[0], destination[1])
        return {
            "mode": self.mode,
            "origin": self.normalize(*origin),
            "destination": self.normalize(*destination),
            "distance_km": round(dist, 3),
        }
