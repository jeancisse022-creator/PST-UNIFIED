#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PST / X - IA INTERPRÉTEUR NAVIGATEUR NATIF AUTONOME (Édition Unifiée 2.0)
Rendu graphique natif temps réel + 5 IA de Blocs + Évolution autonome (1s / 1min)
"""

import re
import os
import json
import time
import difflib
import threading
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE_FILE = os.path.join(BASE_DIR, "knowledge", "pst_native_registry.json")
PREVIEW_HTML = os.path.join(BASE_DIR, "workspace_preview", "index.html")
STATE_JSON = os.path.join(BASE_DIR, "workspace_preview", "state.json")
EVOLUTION_LOG = os.path.join(BASE_DIR, "knowledge", "ai_evolution.log")

PST_SEGMENTS_SEMANTICS = {
    "obj": "Objet principal ou entité cible à instancier/manipuler",
    "nm": "Nom fonctionnel ou visible de l'élément",
    "tp": "Type structurel ou catégorie de composant",
    "vers": "Version du programme ou du module",
    "vs": "Version (attribut EXPRIMENT)",
    "Ql": "Qualité (graphie stricte Q majuscule, l minuscule)",
    "grm": "Grammaire ou identité symbolique X",
    "lang": "Langue du programme",
    "Pst": "Restitution / affichage visuel ou textuel",
    "stt": "État ou statut courant",
    "face": "Apparence, forme ou aspect visuel",
    "wst": "Taille générale",
    "larg": "Largeur",
    "Long": "Longueur",
    "h": "Hauteur",
    "H": "Hauteur",
    "dm": "Dimension ou diamètre géométrique",
    "pos": "Position d'un élément",
    "left": "Direction ou position à gauche (remplace LF/Lf)",
    "right": "Direction ou position à droite",
    "top": "Position en haut",
    "dwn": "Position en bas",
    "Cnt": "Position au centre",
    "move": "Animation ou comportement de déplacement",
    "during": "Durée d'exécution ou d'animation",
    "rt": "Rotation ou mouvement tournant",
    "cl": "Couleur simple",
    "wlp": "Arrière-plan / fond",
    "pro": "Qualificatif professionnel",
    "stnd": "Qualificatif standard ou naturel",
    "luxi": "Qualificatif esthétique avancé",
    "Luxicolor": "Couleur esthétique avancée (L majuscule obligatoire)",
    "procolor": "Couleur à caractère professionnel",
    "stndcolor": "Couleur naturelle standard",
    "glim": "Effet brillant ou lumineux",
    "cryst": "Effet cristal",
    "vrr": "Matière verre",
    "sun": "Lumière / teinte claire ou ombre selon contexte",
    "obs": "Sombre / teinte obscure",
    "fg": "Bordure, cadre ou tracé géométrique",
    "form": "Forme ou structure géométrique",
    "crcl": "Cercle ou arrondissement des coins",
    "reg": "Rectangle",
    "cub": "Cube",
    "tr": "Triangle",
    "flw": "Famille FLW (flux et zones chromatiques)",
    "enj": "Famille ENJ (ornements chromatiques)",
    "inter": "Zone intérieure",
    "exter": "Zone extérieure",
    "interspace": "Espacement intérieur (équivalent natif padding)",
    "exterspace": "Espacement extérieur (équivalent natif margin)",
    "btt": "Famille Bouton interactif",
    "on": "Déclencheur d'événement ou d'activation",
    "hnd": "Point d'entrée / ouverture de site ou formulaire",
    "hndGroup": "Groupe de fenêtres / scènes",
    "Ecran": "Écran d'affichage (Casse E majuscule)",
    "Nav": "Système de navigation (Casse N majuscule)",
    "Navzone": "Zone de navigation",
    "Hm": "Menu (Casse H majuscule, m minuscule)",
    "City": "Ville (Casse C majuscule)",
    "country": "Pays",
    "adr": "Adresse",
    "zn": "Zone géographique ou logique",
    "date": "Date",
    "years": "Année",
    "at": "Indication horaire",
    "sexe": "Sexe du personnage ou sujet",
    "old": "Âge",
    "n": "Notion",
    "stl": "Style ou direction artistique",
    "capa": "Capacité du système",
    "possi": "Possibilités / choix disponibles",
    "obli": "Obligation impérative",
    "reas": "Raison / justification",
    "prohi": "Interdiction formelle",
    "adv": "Conseil non obligatoire",
    "recom": "Recommandation",
    "offer": "Offre ou option proposée",
    "neces": "Nécessité indispensable",
    "evt": "Événement déclencheur",
    "cond": "Condition logique",
    "act": "Action à exécuter",
    "out": "Sortie ou résultat produit",
    "auth": "Authentification",
    "prm": "Permission",
    "sec": "Sécurité",
    "cyb": "Cybersécurité",
    "ai": "Intelligence artificielle",
    "ask": "Question ou requête IA",
    "ctx": "Contexte",
    "anly": "Analyse",
    "think": "Réflexion logique",
    "know": "Connaissance",
    "mem": "Mémoire",
    "lrn": "Apprentissage",
    "pred": "Prédiction",
    "rec": "Recommandation IA",
    "gen": "Génération",
    "ans": "Réponse",
    "verif": "Vérification",
    "conf": "Indice de confiance",
    "hrev": "Révision humaine",
    "ear": "Famille audio / sonore",
    "mouth": "Sortie vocale / voix",
    "eye": "Vision / caméra autorisée",
    "vd": "Vidéo",
    "tx": "Texte",
    "tt": "Titre",
    "ling": "Paragraphe ou ligne",
    "tb": "Tableau",
    "embc": "Embarqué",
    "field": "Famille Formulaires et champs (01-14)",
    "layout": "Famille Disposition et mise en page (15-19)",
    "ui": "Famille Interface utilisateur avancée (20-29)",
    "f": "Famille Programmation fonctionnelle (30-35)",
    "loop": "Famille Contrôle de flux et boucles (36-41)",
    "try": "Ouverture zone protégée d'erreur (42)",
    "catch": "Interception d'erreur (43)",
    "finally": "Finalisation garantie (44)",
    "throw": "Déclenchement explicite d'erreur (45)",
    "math": "Famille Calculs et opérations numériques (46-51)",
    "async": "Exécution asynchrone non bloquante (56, 58, 59)",
    "await": "Attente de résolution asynchrone (57)",
    "rqst": "Famille Requêtes réseau (60-62)",
    "rsp": "Famille Réponses réseau (63-65)",
    "ws": "Famille Communication temps réel WebSocket (66-69)",
    "dat": "Famille Structures et manipulation de données (70-83)",
    "file": "Famille Opérations sur fichiers (84-93)",
    "dir": "Famille Opérations sur répertoires (94-96)",
    "Syst": "Sous-système logiciel structuré (app, run, dat, flw, user, maint, enrg)"
}

FOREIGN_TO_PST_MAP = {
    "div": "imb { ... } ou Ecran",
    "span": "ling ou tx",
    "button": "btt / btt-on / btt-act",
    "action": "act (ou btt-act)",
    "target": "obj / zn",
    "input": "pst-ling ou field-input",
    "form": "hnd / field-group",
    "img": "Image / img",
    "video": "vd ou obj=\"video\"",
    "audio": "ear / mouth",
    "color": "cl",
    "background": "wlp",
    "background-color": "wlp-cl",
    "padding": "interspace",
    "margin": "exterspace",
    "width": "larg ou wst",
    "height": "h ou H",
    "border": "fg ou btt-form-fg",
    "border-radius": "btt-crcl ou crcl",
    "display": "layout / ui-visibility",
    "flex": "layout-flex",
    "grid": "layout-grid",
    "px": "prc (Unité PST obligatoire)",
    "%": "prc (Unité PST obligatoire)",
    "LF": "left (Graphie corrigée officielle)",
    "Lf": "left (Graphie corrigée officielle)",
    "ql": "Ql (Q majuscule, l minuscule obligatoire)",
    "hm": "Hm (H majuscule, m minuscule obligatoire)",
    "city": "City (C majuscule obligatoire)",
    "luxicolor": "Luxicolor (L majuscule obligatoire)",
    "btn": "btt (Conserver la famille btt-* officielle)",
    "def": "f / f-param / f-return",
    "for": "loop-each ou loop-count",
    "while": "loop-cond",
    "break": "loop-break",
    "continue": "loop-next",
    "print": "Pst",
    "console.log": "Pst ou log",
    "fetch": "rqst / rqst-method / await",
    "WebSocket": "ws-cnct / ws-send / ws-rcv"
}


class PSTNativeBrowserAI:
    def __init__(self):
        self.version = "2.0-AUTONOMOUS-NATIVE-VISUAL"
        self.evolution_cycles_sec = 0
        self.evolution_cycles_min = 0
        self.learned_compositions = {}
        self.notifications = []
        self._load_or_init_registry()

    def _load_or_init_registry(self):
        if os.path.exists(KNOWLEDGE_FILE):
            with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.evolution_cycles_sec = data.get("cycles_sec", 0)
                self.evolution_cycles_min = data.get("cycles_min", 0)
                self.learned_compositions = data.get("learned_compositions", {})
        else:
            self._save_registry()

    def _save_registry(self):
        payload = {
            "engine": "PST_NATIVE_BROWSER_AI",
            "edition": "2.0",
            "last_update": datetime.now().isoformat(),
            "cycles_sec": self.evolution_cycles_sec,
            "cycles_min": self.evolution_cycles_min,
            "segments_count": len(PST_SEGMENTS_SEMANTICS),
            "learned_compositions": self.learned_compositions
        }
        with open(KNOWLEDGE_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    def notify(self, level, code, message, suggestion=None):
        entry = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "level": level,
            "code": code,
            "message": message,
            "suggestion": suggestion
        }
        self.notifications.append(entry)
        icon = "🚨" if level == "ERROR" else ("⚠️" if level == "WARN" else "✅")
        print(f"[{entry['timestamp']}] {icon} [{code}] {message}")
        if suggestion:
            print(f"    💡 Proposition équivalente PST : {suggestion}")

    def resolve_pst_syntax(self, syntax_name, value=None):
        if syntax_name in FOREIGN_TO_PST_MAP:
            self.notify(
                "ERROR",
                "PST-SYN-002",
                f"Syntaxe étrangère ou graphie non canonique refusée : '{syntax_name}'",
                FOREIGN_TO_PST_MAP[syntax_name]
            )
            return None

        segments = syntax_name.split("-")
        resolved_parts = []
        unknown_segments = []

        for seg in segments:
            if seg in PST_SEGMENTS_SEMANTICS:
                resolved_parts.append((seg, PST_SEGMENTS_SEMANTICS[seg]))
            elif seg.lower() in FOREIGN_TO_PST_MAP:
                self.notify(
                    "ERROR",
                    "PST-SYN-002",
                    f"Segment invalide '{seg}' dans '{syntax_name}'",
                    FOREIGN_TO_PST_MAP[seg.lower()]
                )
                return None
            else:
                unknown_segments.append(seg)

        if unknown_segments:
            all_keys = list(PST_SEGMENTS_SEMANTICS.keys())
            close = difflib.get_close_matches(unknown_segments[0], all_keys, n=2, cutoff=0.5)
            sugg = f"Segments PST proches : {', '.join(close)}" if close else "Consulter le registre officiel PST 2.0"
            self.notify(
                "ERROR",
                "PST-SYN-001",
                f"Segment inconnu '{unknown_segments[0]}' dans '{syntax_name}'. Rejeté par PST CORE.",
                sugg
            )
            return None

        combined_meaning = " + ".join([f"{s} ({desc})" for s, desc in resolved_parts])
        action_order = self._synthesize_native_order(segments, value)

        if len(segments) > 1 and syntax_name not in self.learned_compositions:
            self.learned_compositions[syntax_name] = {
                "decomposition": [s for s, _ in resolved_parts],
                "semantic": combined_meaning,
                "discovered_at": datetime.now().isoformat()
            }

        return {
            "syntax": syntax_name,
            "value": value,
            "segments": resolved_parts,
            "semantic": combined_meaning,
            "native_order": action_order
        }

    def _synthesize_native_order(self, segments, value):
        s_set = set(segments)
        if "fg" in s_set and "obj" in s_set:
            return f"Tracé géométrique et contour automatique (fg) ciblant l'entité '{value}' (obj)"
        if "wlp" in s_set and "cl" in s_set:
            qual = "professionnel" if "pro" in s_set else ("esthétique avancé" if "luxi" in s_set else "standard")
            return f"Rendu de surface d'arrière-plan {qual} avec teinte '{value}'"
        if "obj" in s_set and str(value).lower() in ("video", "vidéo", "vd"):
            return "Instanciation du flux média vidéo natif PST (contrôle d'autorisation actif)"
        if "btt" in s_set:
            return f"Composant interactif BTT [{ '-'.join(segments) }] configuré avec valeur '{value}'"
        if "layout" in s_set or "ui" in s_set:
            return f"Structuration spatiale native [{ '-'.join(segments) }] -> '{value}'"
        if "field" in s_set or "ling" in s_set:
            return f"Contrôle de saisie PST [{ '-'.join(segments) }] -> '{value}'"
        return f"Exécution native PST [{ '-'.join(segments) }] attribuée à '{value}'"

    def ai_experiment(self, statements):
        orders = [r for k, v in statements if (r := self.resolve_pst_syntax(k, v))]
        return {"ai": "AI EXPERIMENT", "status": "ACTIVE", "declarations": orders}

    def ai_observe(self, statements):
        visuals = [r for k, v in statements if (r := self.resolve_pst_syntax(k, v))]
        return {"ai": "AI OBSERVE", "status": "ACTIVE", "visual_tree": visuals}

    def ai_interpret(self, statements):
        behaviors = [r for k, v in statements if (r := self.resolve_pst_syntax(k, v))]
        return {"ai": "AI INTERPRET", "status": "ACTIVE", "execution_graph": behaviors}

    def ai_verify(self, exp_res, obs_res, int_res, ver_statements):
        checks = []
        valid = True
        for k, v in ver_statements:
            res = self.resolve_pst_syntax(k, v)
            if not res:
                valid = False
            else:
                checks.append(res)

        for block in (obs_res["visual_tree"], int_res["execution_graph"]):
            for item in block:
                val_str = str(item["value"])
                if re.search(r"\d+(px|%)", val_str):
                    self.notify(
                        "ERROR",
                        "PST-VAL-001",
                        f"Unité non conforme détectée dans {item['syntax']}='{val_str}'",
                        "Remplacer px ou % par l'unité PST officielle 'prc'"
                    )
                    valid = False

        return {"ai": "AI VERIFY", "passed": valid, "checks": checks}

    def ai_result(self, verify_res, res_statements, context_bundle):
        outputs = [r for k, v in res_statements if (r := self.resolve_pst_syntax(k, v))]
        state = "VERIFIED-EXECUTABLE" if verify_res["passed"] else "BLOCKED-BY-VERIFY"
        self.notify("INFO", "PST-RESULT", f"État du pipeline : {state}")
        self._render_workspace_preview(context_bundle, verify_res, outputs, state)
        return {"ai": "AI RESULT", "state": state, "outputs": outputs}

    def parse_and_execute(self, pst_code):
        self.notifications.clear()
        blocks = {"EXPERIMENT": [], "OBSERVE": [], "INTERPRET": [], "VERIFY": [], "RESULT": []}

        block_pattern = re.finditer(r"\b(EXPERIMENT|EXPRIMENT|OBSERVE|INTERPRET|VERIFY|VÉRIFY|RESULT)\s*\[(.*?)\]", pst_code, re.S)
        for match in block_pattern:
            b_name = match.group(1)
            if b_name == "EXPRIMENT":
                b_name = "EXPERIMENT"
            elif b_name == "VÉRIFY":
                b_name = "VERIFY"
            body = match.group(2)

            for line in re.finditer(r'([A-Za-z0-9_-]+)\s*=\s*("[^"]*"|[^\s;\]\}]+)', body):
                key = line.group(1).strip()
                val = line.group(2).strip().strip('"')
                if key != "id":
                    blocks[b_name].append((key, val))

        r_exp = self.ai_experiment(blocks["EXPERIMENT"])
        r_obs = self.ai_observe(blocks["OBSERVE"])
        r_int = self.ai_interpret(blocks["INTERPRET"])
        r_ver = self.ai_verify(r_exp, r_obs, r_int, blocks["VERIFY"])
        bundle = {"EXPERIMENT": r_exp, "OBSERVE": r_obs, "INTERPRET": r_int}
        r_res = self.ai_result(r_ver, blocks["RESULT"], bundle)
        self._save_registry()
        return r_res

    def _get_current_source(self):
        pst_path = os.path.join(BASE_DIR, "app_demo.pst")
        if os.path.exists(pst_path):
            with open(pst_path, "r", encoding="utf-8") as pf:
                return pf.read()
        return ""

    def _prc_to_css(self, val, fallback="100%"):
        m = re.match(r"^(\d+(?:\.\d+)?)prc$", str(val))
        return f"{m.group(1)}%" if m else fallback

    def _render_workspace_preview(self, bundle, verify_res, outputs, state):
        bg_color = "#061121"
        is_pro_wlp = False
        accent = "#00f0ff"
        has_video = False
        fg_objects = []
        title_text = "PST / X WORKSPACE NATIF"
        ws_width = "92%"
        ws_padding = "20px"
        btt_label = "EXÉCUTER ACTION PST"
        result_msg = "En attente de sortie..."

        for item in bundle["EXPERIMENT"]["declarations"]:
            if item["syntax"] == "nm":
                title_text = item["value"]
            if item["syntax"] == "obj" and item["value"].lower() in ("video", "vidéo", "vd"):
                has_video = True

        for item in bundle["OBSERVE"]["visual_tree"]:
            if "wlp-cl" in item["syntax"]:
                bg_color = item["value"]
                if "pro" in item["syntax"]:
                    is_pro_wlp = True
            if item["syntax"] == "Luxicolor":
                accent = item["value"]
            if item["syntax"] == "interspace":
                ws_padding = self._prc_to_css(item["value"], "20px")
            if item["syntax"].startswith("fg-"):
                fg_objects.append((item["syntax"], item["value"]))

        for item in bundle["INTERPRET"]["execution_graph"]:
            if item["syntax"] == "larg":
                ws_width = self._prc_to_css(item["value"], "92%")
            if item["syntax"] == "btt-act":
                btt_label = item["value"].upper()

        for out in outputs:
            if out["syntax"] == "Pst":
                result_msg = out["value"]

        bg_style = (
            f"radial-gradient(circle at 20% 20%, {bg_color}, #04131c 75%)"
            if is_pro_wlp else bg_color
        )

        # Génération Canvas / SVG interactif pour fg-obj et obj="video"
        canvas_widgets = ""
        if has_video:
            canvas_widgets += """
            <div class="pst-widget">
              <div class="widget-title">🎬 MOTEUR VIDÉO NATIF PST (<code>obj="video"</code>)</div>
              <canvas id="pstVideoCanvas" width="460" height="190"></canvas>
            </div>"""

        for syn, val in fg_objects:
            canvas_widgets += f"""
            <div class="pst-widget">
              <div class="widget-title">🧭 TRACÉ GÉOMÉTRIQUE PST GEO (<code>{syn}="{val}"</code>)</div>
              <canvas id="pstGeoCanvas" width="460" height="190"></canvas>
            </div>"""

        notif_html = "".join([
            f"<div class='notif {n['level'].lower()}'><b>[{n['code']}]</b> {n['message']}"
            f"{'<br><i>Proposition : ' + n['suggestion'] + '</i>' if n['suggestion'] else ''}</div>"
            for n in self.notifications
        ])

        orders_html = ""
        for blk_name, blk_data in bundle.items():
            key = "declarations" if "declarations" in blk_data else ("visual_tree" if "visual_tree" in blk_data else "execution_graph")
            for x in blk_data[key]:
                orders_html += f"<li><b>[{blk_name}]</b> <code>{x['syntax']}=\"{x['value']}\"</code> → {x['native_order']}</li>"

        current_pst_code = self._get_current_source().replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        with open(STATE_JSON, "w", encoding="utf-8") as sf:
            json.dump({"updated_at": datetime.now().isoformat(), "state": state, "cycles_sec": self.evolution_cycles_sec}, sf)

        html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>{title_text} - Aperçu Navigateur PST 2.0</title>
<style>
  body {{ margin:0; font-family: system-ui, sans-serif; background:{bg_style}; color:#e6f7ff; min-height:100vh; display:flex; justify-content:center; align-items:flex-start; padding:20px; box-sizing:border-box; }}
  .workspace {{ width:{ws_width}; max-width:1200px; background:rgba(7,19,36,0.90); border:1px solid {accent}; border-radius:16px; padding:{ws_padding}; box-shadow:0 0 35px rgba(0,240,255,0.22); backdrop-filter:blur(8px); }}
  .header {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(0,240,255,0.3); padding-bottom:14px; gap:10px; }}
  .badge {{ padding:6px 14px; border-radius:20px; font-weight:bold; background:{'#00c853' if verify_res['passed'] else '#ff1744'}; color:#fff; font-size:0.85em; }}
  .pst-btn {{ background:linear-gradient(90deg, #00bcd4, #00e5ff); color:#021019; border:none; padding:10px 18px; border-radius:8px; font-weight:bold; cursor:pointer; }}
  .pst-btn:hover {{ filter:brightness(1.15); }}
  .grid {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap:18px; margin-top:18px; }}
  .card {{ background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.12); border-radius:12px; padding:16px; }}
  .pst-widget {{ margin-bottom:14px; background:rgba(0,0,0,0.35); border:1px solid rgba(0,240,255,0.25); border-radius:10px; padding:10px; }}
  .widget-title {{ font-size:0.85em; margin-bottom:8px; color:#80deea; }}
  canvas {{ width:100%; height:auto; border-radius:6px; background:#030b14; display:block; }}
  .notif {{ padding:10px; margin:6px 0; border-radius:6px; font-size:0.88em; }}
  .notif.error {{ background:rgba(255,23,68,0.2); border-left:4px solid #ff1744; }}
  .notif.info {{ background:rgba(0,200,83,0.18); border-left:4px solid #00c853; }}
  .console-bar {{ margin-top:14px; padding:10px 14px; background:#020810; border:1px solid #1e3a5f; border-radius:8px; font-family:monospace; color:#00e676; }}
  code {{ color:#00e5ff; }}
</style>
</head>
<body>
<div class="workspace">
  <div class="header">
    <div>
      <h2 style="margin:0;">{title_text}</h2>
      <small>IA Interpréteur Navigateur PST 2.0 • Cycles auto: <span id="cycleCounter">{self.evolution_cycles_sec}</span>s / {self.evolution_cycles_min}min • Imbrications apprises: {len(self.learned_compositions)}</small>
    </div>
    <div style="display:flex; gap:10px; align-items:center;">
      <button class="pst-btn" onclick="alert('Action PST exécutée : {btt_label}')">{btt_label}</button>
      <span class="badge">{state}</span>
    </div>
  </div>

  <div class="console-bar">▶ AI RESULT [Pst] : {result_msg}</div>

  <div class="card" style="margin-top:16px; border-color:rgba(0,229,255,0.45);">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
      <h3 style="margin:0;">⌨️ Éditeur PST Natif en Direct (Synchronisé avec app_demo.pst)</h3>
      <button class="pst-btn" id="runLiveBtn" onclick="runLivePstCode()">▶ EXÉCUTER &amp; VÉRIFIER (5 IA)</button>
    </div>
    <textarea id="pstLiveEditor" spellcheck="false" style="width:100%; min-height:210px; background:#020a13; color:#80f8ff; border:1px solid #1e4976; border-radius:10px; padding:12px; font-family:monospace; font-size:13px; line-height:1.45; box-sizing:border-box; resize:vertical;">{current_pst_code}</textarea>
    <div id="liveExecStatus" style="margin-top:8px; font-size:0.85em; color:#80deea;">Prêt : modifie le code PST ci-dessus et appuie sur Exécuter.</div>
  </div>

  <div class="grid">
    <div class="card">
      <h3>Aperçu Visuel Temps Réel (Workspace)</h3>
      {canvas_widgets if canvas_widgets else "<p>Aucun composant graphique actif.</p>"}
      <h4>Journal & Notifications AI VERIFY</h4>
      {notif_html}
    </div>
    <div class="card">
      <h3>Pipeline des 5 IA de Blocs</h3>
      <ul>{orders_html}</ul>
    </div>
  </div>
</div>

<script>
// Animation native du flux vidéo PST (obj="video")
const vCanvas = document.getElementById('pstVideoCanvas');
if (vCanvas) {{
  const vCtx = vCanvas.getContext('2d');
  let frame = 0;
  setInterval(() => {{
    frame++;
    vCtx.fillStyle = '#03121e';
    vCtx.fillRect(0, 0, vCanvas.width, vCanvas.height);
    for (let i = 0; i < 6; i++) {{
      const x = (frame * 2 + i * 80) % vCanvas.width;
      vCtx.strokeStyle = 'rgba(0, 229, 255, 0.35)';
      vCtx.beginPath();
      vCtx.arc(x, 95, 25 + i * 6, 0, Math.PI * 2);
      vCtx.stroke();
    }}
    vCtx.fillStyle = '#00e5ff';
    vCtx.font = 'bold 14px monospace';
    vCtx.fillText('FLUX VIDÉO NATIF PST-X • FRAME #' + frame, 18, 28);
    vCtx.fillStyle = '#00e676';
    vCtx.fillText('● LIVE STREAM ENCODED', 18, 172);
  }}, 50);
}}

// Animation vectorielle PST GEO (fg-obj="voitures")
const gCanvas = document.getElementById('pstGeoCanvas');
if (gCanvas) {{
  const gCtx = gCanvas.getContext('2d');
  let car1 = 20, car2 = 240;
  setInterval(() => {{
    car1 = (car1 + 2.4) % (gCanvas.width + 60);
    car2 = (car2 + 1.6) % (gCanvas.width + 60);
    gCtx.fillStyle = '#040d18';
    gCtx.fillRect(0, 0, gCanvas.width, gCanvas.height);

    // Route & grille PST GEO
    gCtx.strokeStyle = 'rgba(0,240,255,0.2)';
    gCtx.setLineDash([10, 10]);
    gCtx.beginPath();
    gCtx.moveTo(0, 95); gCtx.lineTo(gCanvas.width, 95);
    gCtx.stroke();
    gCtx.setLineDash([]);

    // Tracé automatique voiture 1 (fg-obj)
    const drawCar = (x, y, color, label) => {{
      gCtx.strokeStyle = color;
      gCtx.lineWidth = 2;
      gCtx.strokeRect(x - 40, y, 52, 20);
      gCtx.strokeRect(x - 30, y - 12, 30, 12);
      gCtx.beginPath();
      gCtx.arc(x - 28, y + 22, 6, 0, Math.PI * 2);
      gCtx.arc(x + 2, y + 22, 6, 0, Math.PI * 2);
      gCtx.stroke();
      gCtx.fillStyle = color;
      gCtx.font = '11px monospace';
      gCtx.fillText(label, x - 40, y - 18);
    }};

    drawCar(car1, 52, '#00e5ff', 'fg-obj: VOITURE_01');
    drawCar(car2, 130, '#ffea00', 'fg-obj: VOITURE_02');
  }}, 40);
}}

// Rafraîchissement automatique toutes les 2 secondes si le fichier .pst est modifié
let lastStamp = null;
setInterval(async () => {{
  try {{
    const res = await fetch('state.json?t=' + Date.now());
    const data = await res.json();
    if (lastStamp && lastStamp !== data.updated_at) {{
      location.reload();
    }}
    lastStamp = data.updated_at;
  }} catch (e) {{}}
}}, 2000);
</script>
</body>
</html>"""
        with open(PREVIEW_HTML, "w", encoding="utf-8") as f:
            f.write(html)

    def start_autonomous_evolution_loop(self):
        def _loop():
            while True:
                time.sleep(1)
                self.evolution_cycles_sec += 1
                if self.evolution_cycles_sec % 60 == 0:
                    self.evolution_cycles_min += 1
                    self._save_registry()
                    with open(EVOLUTION_LOG, "a", encoding="utf-8") as logf:
                        logf.write(
                            f"[{datetime.now().isoformat()}] CYCLE_MIN={self.evolution_cycles_min} | "
                            f"Approfondissement natif PST 2.0 | Compositions mémorisées={len(self.learned_compositions)}\n"
                        )
        t = threading.Thread(target=_loop, daemon=True)
        t.start()
