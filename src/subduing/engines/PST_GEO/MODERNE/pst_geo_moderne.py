from __future__ import annotations

import math
from typing import Tuple
from PST_GEO.pst_geo import PSTGeo


class PSTGeoModerne(PSTGeo):
    mode = "geo_moderne"

    def haversine_km(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        r_km = 6371.0
        n_lat1, n_lon1 = self.normalize(lat1, lon1)
        n_lat2, n_lon2 = self.normalize(lat2, lon2)
        p1, p2 = math.radians(n_lat1), math.radians(n_lat2)
        dp = math.radians(n_lat2 - n_lat1)
        dl = math.radians(n_lon2 - n_lon1)
        a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        return 2 * r_km * math.asin(math.sqrt(a))
