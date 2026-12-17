#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PST DEEP ENGINES UPGRADE
Renforce PST CORE, PST JUSTICE AI, PST GEO/MONDE, PST ANIMATION/GAME,
PST AI/UCCE, PST CONNECT/CSE et l'IA Interpréteur Navigateur.
"""

import os
import re
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW_HTML = os.path.join(BASE_DIR, "workspace_preview", "index.html")


def extract_imb_entities(pst_code):
    """
    Extrait les blocs `imb id="..." { ... }` et leurs paires clé="valeur"
    pour alimenter un registre d'entités structuré par bloc et par identifiant.
    """
    entities = {}
    if not pst_code:
        return entities

    current_block = "OBSERVE"
    imb_pattern = re.compile(r'imb\s+id="([^"]+)"\s*\{([^}]*)\}', re.DOTALL)
    kv_pattern = re.compile(r'([A-Za-z0-9_-]+)\s*=\s*"([^"]*)"')

    for line in pst_code.splitlines():
        s = line.strip()
        for b in ("EXPERIMENT", "OBSERVE", "INTERPRET", "VERIFY", "RESULT"):
            if s.startswith(b + " [") or s == b:
                current_block = b

        for m in imb_pattern.finditer(pst_code):
            imb_id = m.group(1).strip()
            body = m.group(2)
            props = {k.strip(): v.strip() for k, v in kv_pattern.findall(body)}
            entities[imb_id] = {
                "id": imb_id,
                "block": current_block,
                "properties": props,
                "updated_at": datetime.now().isoformat(),
            }
    return entities


def smart_arbitrate_collisions(justice_obj, block_statements_by_block, pst_code=""):
    """
    Arbitrage précis par PST JUSTICE AI :
    Évite les fausses collisions entre sous-blocs imb distincts pour les clés d'action/événement
    ('evt', 'cond', 'act', 'out', 'mot-speed', 'rtm', 'btt-icon', 'btt-fg', 'btt-shortcut'),
    tout en résolvant les vrais conflits de configuration/état entre blocs.
    """
    non_colliding_multi_keys = {
        "evt", "cond", "act", "out", "mot-speed", "mot-acc", "rtm",
        "btt-icon", "btt-fg", "btt-shortcut", "btt-tx-vis", "objm-rise"
    }
    authority = {"VERIFY": 5, "RESULT": 4, "INTERPRET": 3, "OBSERVE": 2, "EXPERIMENT": 1}
    seen = {}
    resolved = []

    ordered = sorted(
        block_statements_by_block.items(),
        key=lambda item: authority.get(item[0], 0),
        reverse=True,
    )

    for b_name, stmts in ordered:
        for k, v in stmts:
            if k in non_colliding_multi_keys:
                continue
            if k in seen and seen[k]["value"] != v:
                win = seen[k]
                rec = {
                    "timestamp": datetime.now().isoformat(),
                    "syntax": k,
                    "winner_block": win["block"],
                    "winner_value": win["value"],
                    "overridden_block": b_name,
                    "overridden_value": v,
                    "verdict": "SOVEREIGN_BLOCK_PRIORITY",
                    "reason": f"Arbitrage PST Justice sur '{k}' : {win['block']} ('{win['value']}') prime sur {b_name} ('{v}').",
                }
                resolved.append(rec)
                if hasattr(justice_obj, "resolved_conflicts"):
                    justice_obj.resolved_conflicts.append(rec)
            elif k not in seen:
                seen[k] = {"block": b_name, "value": v}

    return resolved


def render_clean_workspace_html(ai_instance, parsed_blocks, execution_summary, preview_html_path=PREVIEW_HTML):
    """
    Génère l'aperçu HTML propre sans aucun élément de jeu, avec :
    - le résumé réel du bloc RESULT,
    - les exécutions typées des moteurs,
    - les entités `imb` indexées,
    - les arbitrages de PST JUSTICE AI.
    """
    os.makedirs(os.path.dirname(preview_html_path), exist_ok=True)
    source_code = ai_instance._get_current_source() if hasattr(ai_instance, "_get_current_source") else ""
    safe_source = (
        source_code.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    state = execution_summary.get("state", "VERIFIED-EXECUTABLE")
    reg_count = len(ai_instance.syntax_catalog) if hasattr(ai_instance, "syntax_catalog") else 0
    sim_dict = ai_instance.sim_state.to_dict() if hasattr(ai_instance, "sim_state") else {}
    entities = extract_imb_entities(source_code)

    result_pairs = parsed_blocks.get("RESULT", []) if isinstance(parsed_blocks, dict) else []
    if result_pairs:
        result_text = " • ".join([f"<b>{k}</b>={v}" for k, v in result_pairs])
    else:
        meta = sim_dict.get("meta", {})
        result_text = f"<b>Projet</b>={meta.get('project', 'PST')} • <b>État</b>={state}"

    recent_exec = sim_dict.get("recent_executions", [])[-30:]
    exec_rows = []
    for e in reversed(recent_exec):
        eng = e.get("engine", "PST_CORE")
        syn = e.get("syntax", "")
        path_s = e.get("state_path", "")
        prev_v = e.get("previous_value")
        new_v = e.get("new_value")
        exec_rows.append(
            f"<li><b>[{eng}]</b> <code>{syn}</code> → <code>{path_s}</code> : "
            f"<span class='old'>{prev_v}</span> ⇒ <span class='new'>{new_v}</span></li>"
        )
    exec_html = "\n".join(exec_rows) or "<li>Aucune exécution enregistrée</li>"

    ent_rows = []
    for eid, edata in entities.items():
        props_str = ", ".join([f"{k}={v}" for k, v in list(edata.get("properties", {}).items())[:6]])
        ent_rows.append(f"<li><b>{eid}</b> <em>({edata.get('block')})</em> : {props_str}</li>")
    entities_html = "\n".join(ent_rows) or "<li>Aucune entité imb détectée</li>"

    notifs = (ai_instance.notifications or [])[-30:]
    notif_rows = [
        f"<li><b>[{n.get('code', 'INFO')}]</b> {n.get('message', '')}</li>"
        for n in reversed(notifs)
    ]
    notifs_html = "\n".join(notif_rows) or "<li>Aucune notification</li>"

    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{sim_dict.get("meta", {}).get("project", "ERAGENX MONTRÉAL 4D")} - Moteurs PST</title>
<style>
  body {{ margin:0; font-family:system-ui,-apple-system,sans-serif; background:#050d1a; color:#e6f7ff; }}
  header {{ padding:14px 18px; background:#08182e; border-bottom:1px solid #163a63; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; }}
  .title {{ font-size:18px; font-weight:800; color:#00e5ff; }}
  .badge {{ padding:4px 10px; border-radius:999px; font-size:12px; font-weight:700; background:#0e2a47; border:1px solid #00e676; color:#00e676; }}
  .result-box {{ margin:12px 14px 0 14px; padding:10px 14px; border-radius:8px; background:#091d36; border-left:4px solid #00e676; font-size:13px; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; padding:14px; }}
  @media(max-width:900px){{ .grid {{ grid-template-columns:1fr; }} }}
  .card {{ background:#0b192e; border:1px solid #183b66; border-radius:12px; padding:14px; }}
  .card h3 {{ margin:0 0 10px 0; font-size:14px; color:#00e5ff; }}
  ul {{ max-height:300px; overflow:auto; padding-left:18px; margin:0; font-size:12px; line-height:1.55; color:#cde7ff; }}
  .old {{ color:#90a4ae; text-decoration:line-through; }}
  .new {{ color:#00e676; font-weight:700; }}
  textarea {{ width:100%; height:210px; background:#030a14; color:#7ef9ff; border:1px solid #1b4370; border-radius:8px; padding:10px; font-family:monospace; font-size:12px; }}
  button {{ margin-top:8px; width:100%; padding:10px; border:none; border-radius:8px; background:#00e5ff; color:#04101c; font-weight:800; cursor:pointer; }}
</style>
</head>
<body>
<header>
  <div>
    <div class="title">{sim_dict.get("meta", {}).get("project", "ERAGENX MONTRÉAL 4D")}</div>
    <div style="font-size:12px;color:#9cc7f5;">Moteurs PST Natifs • Registre: {reg_count} syntaxes • Entités imb: {len(entities)}</div>
  </div>
  <span class="badge">{state}</span>
</header>

<div class="result-box">
  <b>AI RESULT [PST] :</b> {result_text}
</div>

<div class="grid">
  <div class="card">
    <h3>Mutations d'État Réelles (Moteurs PST)</h3>
    <ul>{exec_html}</ul>
  </div>
  <div class="card">
    <h3>Entités Structurées (Blocs <code>imb</code>)</h3>
    <ul>{entities_html}</ul>
  </div>
  <div class="card">
    <h3>Arbitrages PST JUSTICE AI & Journal</h3>
    <ul>{notifs_html}</ul>
  </div>
  <div class="card">
    <h3>Éditeur Source PST (Exécution en Chaîne)</h3>
    <textarea id="pstSource">{safe_source}</textarea>
    <button onclick="execChain()">EXÉCUTER SUR TOUS LES MOTEURS PST</button>
    <div id="srvMsg" style="margin-top:6px;font-size:12px;color:#00e676;"></div>
  </div>
</div>

<script>
async function execChain() {{
  const code = document.getElementById('pstSource').value;
  const r = await fetch('/api/execute', {{
    method: 'POST',
    headers: {{ 'Content-Type': 'application/json' }},
    body: JSON.stringify({{ code }})
  }});
  const d = await r.json();
  document.getElementById('srvMsg').textContent = d.ok
    ? 'Exécuté : ' + d.state + ' (actualisation...)'
    : 'Erreur : ' + d.error;
  if (d.ok) setTimeout(() => location.reload(), 350);
}}
</script>
</body>
</html>"""
    with open(preview_html_path, "w", encoding="utf-8") as f:
        f.write(html)
    return preview_html_path


def build_engine_reports(ai_instance):
    """
    Construit un rapport structuré par moteur PST à partir des mutations réelles
    enregistrées dans `sim_state.applied_executions` et de l'état courant.
    """
    engine_names = [
        "PST_CORE",
        "PST_GEO",
        "PST_DESIGN",
        "PST_ANIMATION",
        "PST_CINEMATIC",
        "PST_GAME",
        "PST_WEB_APPLICATION",
        "PST_PLATFORM_CONNECT",
        "PST_AI",
        "PST_UCCE",
        "PST_JUSTICE_AI",
    ]
    reports = {
        name: {
            "engine": name,
            "operations_count": 0,
            "syntaxes": [],
            "last_operations": [],
        }
        for name in engine_names
    }

    sim_state = getattr(ai_instance, "sim_state", None)
    executions = getattr(sim_state, "applied_executions", []) if sim_state else []

    for op in executions:
        eng = op.get("engine", "PST_CORE")
        if eng not in reports:
            reports[eng] = {
                "engine": eng,
                "operations_count": 0,
                "syntaxes": [],
                "last_operations": [],
            }
        entry = reports[eng]
        entry["operations_count"] += 1
        syn = op.get("syntax")
        if syn and syn not in entry["syntaxes"]:
            entry["syntaxes"].append(syn)
        entry["last_operations"].append(op)

    for eng, entry in reports.items():
        entry["last_operations"] = entry["last_operations"][-10:]

    return reports
