#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PST NATIVE EXECUTOR (Exécution Typée & Connaissance Native Profonde)
Remplace les sorties purement textuelles par des opérations d'état structurées,
typées et vérifiées à travers les moteurs natifs PST.
"""

import re
from datetime import datetime

PST_ENGINES_MAP = {
    "geo": "PST_GEO",
    "design": "PST_DESIGN",
    "animation": "PST_ANIMATION",
    "cinematic": "PST_CINEMATIC",
    "game": "PST_GAME",
    "web": "PST_WEB_APPLICATION",
    "connect": "PST_PLATFORM_CONNECT",
    "ai": "PST_AI",
    "ucce": "PST_UCCE",
    "justice": "PST_JUSTICE_AI",
    "core": "PST_CORE",
}

NATIVE_SYNTAX_SPECS = {
    # Géographie, espace & environnement 4D
    "country": ("PST_GEO", "meta", "country", "str"),
    "City": ("PST_GEO", "meta", "city", "str"),
    "zn": ("PST_GEO", "meta", "zone", "str"),
    "adr": ("PST_GEO", "meta", "address", "str"),
    "env-terrain": ("PST_GEO", "world", "terrain", "str"),
    "env-ground": ("PST_GEO", "world", "ground", "str"),
    "env-atmos": ("PST_GEO", "world", "atmosphere", "str"),
    "env-water": ("PST_GEO", "world", "water_body", "str"),
    "env-time": ("PST_GEO", "world", "time_cycle", "str"),
    "env-weather": ("PST_GEO", "world", "weather_mode", "str"),
    "time-cycle": ("PST_GEO", "world", "time_cycle", "str"),
    "time-speed": ("PST_GEO", "world", "time_speed", "float_pos"),
    "sky-state": ("PST_GEO", "world", "sky_state", "str"),
    "sky-cloud": ("PST_GEO", "world", "sky_cloud", "str"),
    "sky-cloud-move": ("PST_ANIMATION", "world", "sky_cloud_drift", "str"),
    "sky-fog": ("PST_GEO", "world", "fog_prc", "prc_or_float"),
    "sun-position": ("PST_CINEMATIC", "world", "sun_position", "str"),
    "sun-intensity": ("PST_CINEMATIC", "world", "sun_intensity_prc", "prc_or_float"),
    "sun-shadow": ("PST_CINEMATIC", "world", "sun_shadow", "str"),
    "wea-snow": ("PST_GEO", "world", "snow_state", "str"),
    "wea-wind": ("PST_GEO", "world", "wind_spec", "str"),
    "wea-temperature": ("PST_GEO", "world", "temperature_c", "float"),
    "fx-particle": ("PST_ANIMATION", "world", "particle_fx", "str"),

    # Design, visuel & HUD natif PST
    "wlp-cl": ("PST_DESIGN", "ui", "wallpaper_color", "str"),
    "Luxicolor": ("PST_DESIGN", "ui", "luxicolor", "str"),
    "flw-exter-top-cl": ("PST_DESIGN", "ui", "flow_exter_top_color", "str"),
    "flw-exter-cnt-cl": ("PST_DESIGN", "ui", "flow_exter_cnt_color", "str"),
    "flw-inter-cnt-cl": ("PST_DESIGN", "ui", "flow_inter_cnt_color", "str"),
    "fg-cub": ("PST_GEO", "geometry", "fg_cube", "str"),
    "mat-type": ("PST_DESIGN", "materials", "material_type", "str"),
    "mat-texture": ("PST_DESIGN", "materials", "material_texture", "str"),
    "mat-rough": ("PST_DESIGN", "materials", "roughness_prc", "prc_or_float"),
    "layout": ("PST_WEB_APPLICATION", "ui", "layout_mode", "str"),
    "layout-gap": ("PST_WEB_APPLICATION", "ui", "layout_gap_prc", "prc_or_float"),
    "btt-stt": ("PST_WEB_APPLICATION", "ui", "button_state", "str"),
    "btt-disabled": ("PST_WEB_APPLICATION", "ui", "disabled_control", "list_append"),

    # Anatomie, biométrie, locomotion & physique
    "rtm": ("PST_AI", "player", "heart_rate_bpm", "float_range_40_220"),
    "phy-temperature": ("PST_AI", "player", "body_temp_c", "float_range_33_42"),
    "phy-energy": ("PST_AI", "player", "energy_prc", "prc_or_float"),
    "phy-gravity": ("PST_GAME", "world", "gravity_ms2", "float"),
    "phy-collision": ("PST_GAME", "physics", "collision_mode", "str"),
    "mot-speed": ("PST_ANIMATION", "player", "speed_ms", "float_pos"),
    "mot-acc": ("PST_ANIMATION", "player", "accel_ms2", "float"),
    "mot-cycle": ("PST_ANIMATION", "player", "motion_cycle", "str"),
    "mot-ease": ("PST_ANIMATION", "player", "motion_ease", "str"),
    "mot-pose": ("PST_ANIMATION", "player", "motion_pose", "str"),
    "objm-rise": ("PST_ANIMATION", "player", "rise_delta_m", "float"),
    "objm-fall": ("PST_ANIMATION", "player", "fall_target", "str"),
    "skl-root": ("PST_ANIMATION", "skeleton", "root_bone", "str"),
    "skl-bone": ("PST_ANIMATION", "skeleton", "bones", "str"),
    "skl-joint": ("PST_ANIMATION", "skeleton", "joints", "str"),
    "skl-ik": ("PST_ANIMATION", "skeleton", "ik_solver", "str"),

    # Foule, social & système/réseau
    "npc-routine": ("PST_AI", "crowd", "routine", "str"),
    "npc-behavior": ("PST_AI", "crowd", "behavior", "str"),
    "npc-reaction": ("PST_AI", "crowd", "reaction", "str"),
    "dia-language": ("PST_UCCE", "crowd", "language", "str"),
    "soc-culture": ("PST_UCCE", "crowd", "culture", "str"),
    "soc-community": ("PST_UCCE", "crowd", "community", "str"),
    "prt": ("PST_PLATFORM_CONNECT", "system", "port", "int"),
    "ws-cnct": ("PST_PLATFORM_CONNECT", "system", "ws_endpoint", "str"),
    "srv": ("PST_PLATFORM_CONNECT", "system", "service_name", "str"),
    "auth": ("PST_JUSTICE_AI", "system", "auth_status", "str"),
    "prm": ("PST_JUSTICE_AI", "system", "permission", "str"),
    "sec": ("PST_JUSTICE_AI", "system", "security_mode", "str"),
}


def _parse_number(raw):
    if raw is None:
        return None
    m = re.search(r"-?\d+(?:\.\d+)?", str(raw))
    if not m:
        return None
    txt = m.group(0)
    return float(txt) if "." in txt else int(txt)


def cast_native_value(value, value_type):
    raw_str = "" if value is None else str(value).strip()
    num = _parse_number(raw_str)

    if value_type == "int":
        return int(num) if num is not None else 0
    if value_type == "float":
        return float(num) if num is not None else 0.0
    if value_type == "float_pos":
        return max(0.0, float(num)) if num is not None else 0.0
    if value_type == "prc_or_float":
        if num is None:
            return raw_str
        return max(0.0, min(100.0, float(num)))
    if value_type == "float_range_40_220":
        return max(40.0, min(220.0, float(num))) if num is not None else 72.0
    if value_type == "float_range_33_42":
        return max(33.0, min(42.0, float(num))) if num is not None else 37.2
    if value_type == "list_append":
        return raw_str
    return raw_str


def infer_native_engine(syntax_name):
    s = str(syntax_name).strip()
    if s in NATIVE_SYNTAX_SPECS:
        return NATIVE_SYNTAX_SPECS[s][0]
    prefix_map = [
        (("fg-", "crcl", "ovl", "reg", "hex", "ang", "sph", "env-", "sky-", "wea-", "plant-", "wat-", "pos", "left", "right", "top", "dwn", "Cnt", "country", "City", "zn", "adr"), "PST_GEO"),
        (("wlp", "Luxicolor", "flw-", "enj-", "mat-", "cl", "stl"), "PST_DESIGN"),
        (("mot-", "objm-", "an-", "frm-", "skl-", "cam-", "move", "during"), "PST_ANIMATION"),
        (("lgt-", "sky-state", "sun-", "moon-"), "PST_CINEMATIC"),
        (("phy-", "rtm", "obj"), "PST_GAME"),
        (("btt", "btn", "layout", "ui-", "field-", "ling", "tx", "tt", "Ecran", "Nav", "Navzone"), "PST_WEB_APPLICATION"),
        (("ws-", "rqst-", "rsp-", "net", "srv", "prt", "cnct"), "PST_PLATFORM_CONNECT"),
        (("npc-", "ply-", "ai", "mdl", "dcd", "exp-", "face", "ch-"), "PST_AI"),
        (("dia-", "soc-", "lang"), "PST_UCCE"),
        (("auth", "prm", "sec", "obli", "prohi"), "PST_JUSTICE_AI"),
    ]
    for prefixes, eng in prefix_map:
        for p in prefixes:
            if s == p or s.startswith(p):
                return eng
    return "PST_CORE"


def execute_native_operation(sim_state, syntax_name, value=None, block="OBSERVE", entity_id=None):
    """
    Exécute réellement une opération typée sur l'état structuré de `sim_state`.
    Retourne un dictionnaire d'exécution structuré (pas un simple texte).
    """
    s = str(syntax_name).strip()
    engine = infer_native_engine(s)

    if not hasattr(sim_state, "entities"):
        sim_state.entities = {}
    if not hasattr(sim_state, "ui"):
        sim_state.ui = {}
    if not hasattr(sim_state, "materials"):
        sim_state.materials = {}
    if not hasattr(sim_state, "geometry"):
        sim_state.geometry = {}
    if not hasattr(sim_state, "skeleton"):
        sim_state.skeleton = {}
    if not hasattr(sim_state, "physics"):
        sim_state.physics = {}

    if s in NATIVE_SYNTAX_SPECS:
        eng_spec, bucket, attr_name, vtype = NATIVE_SYNTAX_SPECS[s]
        engine = eng_spec or engine
        typed_val = cast_native_value(value, vtype)

        target_container = getattr(sim_state, bucket, None)
        if not isinstance(target_container, dict):
            target_container = {}
            setattr(sim_state, bucket, target_container)

        prev_val = target_container.get(attr_name)

        if vtype == "list_append":
            lst = target_container.get(attr_name)
            if not isinstance(lst, list):
                lst = []
            if typed_val and typed_val not in lst:
                lst.append(typed_val)
            target_container[attr_name] = lst
            new_val = list(lst)
        else:
            target_container[attr_name] = typed_val
            new_val = typed_val

        # Effets dynamiques couplés réels
        if s == "mot-speed" and isinstance(typed_val, (int, float)):
            sim_state.player["locomotion"] = "run" if typed_val >= 10.0 else ("walk" if typed_val > 0 else "idle")
            sim_state.player["x"] = round(min(sim_state.world["bounds"]["max_x"], float(sim_state.player.get("x", 0.0)) + float(typed_val) * 0.5), 3)
        elif s == "objm-rise" and isinstance(typed_val, (int, float)):
            sim_state.player["y"] = round(float(sim_state.player.get("y", 0.0)) + float(typed_val), 3)
            sim_state.player["grounded"] = False
        elif s == "objm-fall":
            sim_state.player["y"] = 0.0
            sim_state.player["grounded"] = True

        if entity_id:
            ent = sim_state.entities.setdefault(entity_id, {"id": entity_id, "block": block, "props": {}})
            ent["block"] = block
            ent["props"][s] = new_val

        op_record = {
            "executed": True,
            "timestamp": datetime.now().isoformat(),
            "block": block,
            "entity_id": entity_id,
            "engine": engine,
            "syntax": s,
            "state_path": f"{bucket}.{attr_name}",
            "value_type": vtype,
            "previous_value": prev_val,
            "new_value": new_val,
            "effect": f"{engine} :: {bucket}.{attr_name} = {new_val!r} (depuis {prev_val!r})",
        }
    else:
        if entity_id:
            ent = sim_state.entities.setdefault(entity_id, {"id": entity_id, "block": block, "props": {}})
            prev_val = ent["props"].get(s)
            ent["props"][s] = value
            path_str = f"entities.{entity_id}.props.{s}"
        else:
            prev_val = sim_state.system.get(s)
            sim_state.system[s] = value
            path_str = f"system.{s}"

        op_record = {
            "executed": True,
            "timestamp": datetime.now().isoformat(),
            "block": block,
            "entity_id": entity_id,
            "engine": engine,
            "syntax": s,
            "state_path": path_str,
            "value_type": type(value).__name__,
            "previous_value": prev_val,
            "new_value": value,
            "effect": f"{engine} :: {path_str} = {value!r}",
        }

    sim_state.applied_executions.append(op_record)
    return op_record
