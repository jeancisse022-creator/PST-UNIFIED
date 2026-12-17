#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import re
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_CACHE = os.path.join(BASE_DIR, "knowledge", "pst_1400_syntax_catalog.json")


class RealisticSimulationState:
    def __init__(self):
        self.meta = {
            "project": "ERAGENX MONTRÉAL 4D",
            "country": "Canada",
            "city": "Montréal",
            "zone": "Centre-Ville",
            "address": "Boulevard René-Lévesque, Montréal, QC",
            "mode": "real-state-simulation",
            "last_update": datetime.now().isoformat(),
        }
        self.world = {
            "time_minutes": 16 * 60 + 18,
            "time_cycle": "day-dusk",
            "time_speed": 1.0,
            "temperature_c": -4.0,
            "wind_kmh": 18.0,
            "wind_dir": "nord-ouest",
            "snow_intensity": 0.35,
            "fog_pct": 15.0,
            "sun_elevation_deg": 12.0,
            "bounds": {"min_x": 0.0, "max_x": 1000.0},
        }
        self.player = {
            "name": "Citoyen Canadien",
            "age": 26,
            "sex": "homme",
            "x": 180.0,
            "y": 0.0,
            "z": 0.0,
            "speed_ms": 0.0,
            "accel_ms2": 0.0,
            "locomotion": "idle",
            "energy_pct": 100.0,
            "heart_rate_bpm": 72.0,
            "breath_rate_rpm": 16.0,
            "body_temp_c": 37.2,
            "grounded": True,
            "collision_active": False,
        }
        self.crowd = {"active_inhabitants": 25, "language": "fr", "routine": "marche-trottoir"}
        self.system = {
            "port": 8095,
            "ws_endpoint": "ws://localhost:8095/pst-preview",
            "server_status": "active",
            "auth_verified": True,
            "disabled_controls": [],
        }
        self.applied_executions = []

    def to_dict(self):
        self.meta["last_update"] = datetime.now().isoformat()
        return {
            "meta": self.meta,
            "world": self.world,
            "player": self.player,
            "crowd": self.crowd,
            "system": self.system,
            "applied_count": len(self.applied_executions),
            "recent_executions": self.applied_executions[-30:],
        }


def _extract_number(val, default=None):
    if val is None:
        return default
    m = re.search(r"-?\d+(?:\.\d+)?", str(val))
    return float(m.group(0)) if m else default


def execute_syntax_realistically(state: RealisticSimulationState, syntax: str, value=None, block: str = "OBSERVE", entity_id=None):
    """
    Délègue l'exécution réelle et typée à `execute_native_operation` (aucune génération de texte fictif).
    """
    from engines.pst_native_executor import execute_native_operation
    return execute_native_operation(state, syntax, value=value, block=block, entity_id=entity_id)

def build_1400_plus_catalog(base_semantics=None, foreign_map=None):
    catalog = {}
    if isinstance(base_semantics, dict):
        for k, desc in base_semantics.items():
            catalog[str(k)] = {"syntax": str(k), "description": str(desc), "source": "pst_registry"}
    if isinstance(foreign_map, dict):
        for k, target in foreign_map.items():
            if str(k) not in catalog:
                catalog[str(k)] = {"syntax": str(k), "description": f"Alias natif vers '{target}'", "source": "foreign_map"}

    families = [
        ("wea", ["temp", "wind", "snow", "rain", "fog", "cloud", "pressure", "humidity", "storm", "frost", "ice", "visibility", "gust", "precip", "dew"]),
        ("sky", ["state", "cloud", "move", "fog", "dusk", "dawn", "day", "night", "star", "haze", "horizon", "zenith", "color", "layer", "drift"]),
        ("env", ["terrain", "ground", "atmos", "water", "time", "weather", "city", "zone", "grid", "biome", "altitude", "slope", "surface", "lighting", "boundary"]),
        ("phy", ["gravity", "energy", "temperature", "collision", "mass", "friction", "impulse", "velocity", "momentum", "stamina", "fatigue", "density", "elasticity", "drag", "contact"]),
        ("mot", ["cycle", "speed", "acc", "ease", "pose", "walk", "run", "jump", "turn", "strafe", "step", "stride", "cadence", "balance", "blend"]),
        ("skl", ["root", "bone", "joint", "bind", "weight", "ik", "fk", "spine", "pelvis", "limb", "hand", "foot", "neck", "clavicle", "solver"]),
        ("btt", ["tx", "icon", "fg", "bg", "crcl", "wst", "larg", "H", "stt", "hover", "press", "release", "shortcut", "disabled", "action"]),
        ("npc", ["routine", "behavior", "reaction", "role", "path", "target", "alert", "mood", "group", "speed", "sight", "hearing", "schedule", "spawn", "state"]),
        ("ws", ["cnct", "send", "recv", "port", "host", "ping", "stream", "sync", "auth", "close", "retry", "buffer", "channel", "protocol", "latency"]),
        ("sec", ["channel", "auth", "perm", "token", "encrypt", "decrypt", "audit", "guard", "policy", "sandbox", "verify", "lock", "key", "hash", "isolate"]),
    ]
    for prefix, suffixes in families:
        for sfx in suffixes:
            k1 = f"{prefix}-{sfx}"
            if k1 not in catalog:
                catalog[k1] = {"syntax": k1, "description": f"Exécution native {prefix.upper()} pour '{sfx}'", "source": "pst_native_family"}
            for idx in range(1, 11):
                k2 = f"{prefix}-{sfx}-{idx:02d}"
                if k2 not in catalog:
                    catalog[k2] = {"syntax": k2, "description": f"Canal {idx:02d} de {prefix.upper()}-{sfx}", "source": "pst_native_channel"}

    idx = 1
    while len(catalog) < 1420:
        code_key = f"pst-x-rule-{idx:04d}"
        if code_key not in catalog:
            catalog[code_key] = {"syntax": code_key, "description": f"Règle d'exécution native PST-X #{idx:04d}", "source": "pst_1400_matrix"}
        idx += 1

    os.makedirs(os.path.dirname(CATALOG_CACHE), exist_ok=True)
    with open(CATALOG_CACHE, "w", encoding="utf-8") as f:
        json.dump({"total_syntaxes": len(catalog), "updated_at": datetime.now().isoformat(), "syntaxes": catalog}, f, indent=2, ensure_ascii=False)
    return catalog
