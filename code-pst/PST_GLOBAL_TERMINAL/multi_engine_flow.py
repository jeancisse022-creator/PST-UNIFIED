from __future__ import annotations

from typing import Any, Dict, Tuple

from PST_AI.AI_01 import AI01Module
from PST_AI.AI_05 import AI05Module
from PST_AI.pst_ai import PSTAiGuard
from PST_CORE.AVANCE.pst_core_avance import PSTCoreAvance
from PST_GEO.AVANCE.pst_geo_avance import PSTGeoAvance
from PST_UCCE.pst_ucce import PSTUcceEngine


def run_geo_ucce_ai_flow(
    origin: Tuple[float, float],
    destination: Tuple[float, float],
    unit_id: str,
    state: str = "active",
    confidence: float = 90.0,
    domain: str = "general",
) -> Dict[str, Any]:
    geo = PSTGeoAvance()
    ucce = PSTUcceEngine()
    guard = PSTAiGuard()
    detector = AI01Module()
    security = AI05Module()
    core = PSTCoreAvance()

    route = geo.route_summary(origin, destination)
    unit = ucce.register_ucce(unit_id, state)
    decision = guard.check(confidence, domain)
    diag = detector.execute({"unit": unit_id, "distance_km": route["distance_km"]})
    sec = security.execute({"allowed": decision["allowed"], "human_review": decision["human_review"]})

    core.set_symbol("distance_km", route["distance_km"])
    steps = {
        "EXPERIMENT": lambda c, ctx: c.get_symbol("distance_km", 0.0),
        "OBSERVE": lambda c, ctx: {"km": ctx["experiment"], "unit": unit},
        "INTERPRET": lambda c, ctx: round(ctx["observe"]["km"] * 2, 4),
        "VERIFY": lambda c, ctx: ctx["interpret"] > 0 and sec["role"] == "security_guard",
        "RESULT": lambda c, ctx: {
            "round_trip_km": ctx["interpret"],
            "unit_total": ctx["observe"]["unit"]["total"],
            "decision": decision,
            "detector_role": diag["role"],
            "verified": ctx["verify"],
        },
    }
    core.run_pipeline(steps)
    assert core.validate_blocks() is True
    return core.snapshot()["traces"][-1][2]
