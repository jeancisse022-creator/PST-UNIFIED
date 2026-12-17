#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PST JUSTICE AI (Édition Souveraine, Autonome & Native PST)
Autorité supérieure d'arbitrage et de résolution des conflits entre PST CORE,
les moteurs spécialisés (PST GEO, PST CONNECT, PST-X AI, PST-CSE) et les 5 IA de blocs.
"""

import os
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRECEDENTS_FILE = os.path.join(BASE_DIR, "knowledge", "pst_justice_precedents.json")

BLOCK_AUTHORITY = {
    "VERIFY": 5,
    "RESULT": 4,
    "INTERPRET": 3,
    "OBSERVE": 2,
    "EXPERIMENT": 1,
}

NATIVE_PST_DOMAINS = {
    "geo": ("fg-", "crcl", "ovl", "reg", "hex", "ang", "sph", "env-", "sky-", "sun-", "moon-", "wea-", "plant-", "wat-", "pos", "left", "right", "top", "dwn", "Cnt"),
    "ui": ("btt", "btn", "layout", "ui-", "field-", "ling", "tx", "tt", "Ecran", "Nav", "Navzone", "wlp", "Luxicolor", "flw-", "enj-"),
    "motion": ("mot-", "objm-", "an-", "frm-", "skl-", "cam-", "rt", "rtm", "move", "during"),
    "system": ("Syst-", "ws-", "rqst-", "rsp-", "net", "srv", "prt", "auth", "prm", "sec", "enc", "dec", "log", "sav-"),
    "life_ai": ("phy-", "npc-", "ply-", "dia-", "emo-", "exp-", "story-", "war-", "soc-", "ai", "mdl", "dcd"),
}


class PSTJusticeArbitrator:
    def __init__(self, registry_semantics=None, foreign_map=None):
        self.registry_semantics = registry_semantics or {}
        self.foreign_map = foreign_map or {}
        self.resolved_conflicts = []
        self.unresolved_issues = []
        self.precedents = {}
        self._load_precedents()

    def _load_precedents(self):
        if os.path.exists(PRECEDENTS_FILE):
            try:
                with open(PRECEDENTS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        self.precedents = data.get("precedents", {})
            except Exception:
                self.precedents = {}

    def _save_precedents(self):
        os.makedirs(os.path.dirname(PRECEDENTS_FILE), exist_ok=True)
        payload = {
            "engine": "PST_JUSTICE_AI",
            "mode": "SOVEREIGN_AUTONOMOUS_NATIVE",
            "updated_at": datetime.now().isoformat(),
            "precedents_count": len(self.precedents),
            "precedents": self.precedents,
        }
        with open(PRECEDENTS_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    def detect_native_domain(self, syntax_name):
        for domain, prefixes in NATIVE_PST_DOMAINS.items():
            for p in prefixes:
                if syntax_name == p or syntax_name.startswith(p):
                    return domain
        return "core"

    def _record_precedent(self, key, verdict, rule, semantic, native_order):
        self.precedents[key] = {
            "verdict": verdict,
            "rule": rule,
            "semantic": semantic,
            "native_order": native_order,
            "updated_at": datetime.now().isoformat(),
        }
        self._save_precedents()

    def arbitrate_syntax(self, syntax_name, value=None, core_proposal=None, engine_proposals=None):
        """
        Arbitrage souverain d'une syntaxe PST :
        1. Jurisprudences mémorisées si compatibles
        2. Registre officiel PST natif (priorité sur un rejet partiel de moteur)
        3. Décomposition native de segments PST connus
        4. Consensus ou arbitrage entre moteurs spécialisés
        """
        engine_proposals = engine_proposals or []
        domain = self.detect_native_domain(syntax_name)

        # 1. Registre officiel PST : autorité native absolue
        if syntax_name in self.registry_semantics:
            desc = self.registry_semantics[syntax_name]
            order = (
                core_proposal.get("native_order")
                if isinstance(core_proposal, dict) and core_proposal.get("native_order")
                else f"[PST-JUSTICE:{domain.upper()}] Exécution native souveraine de '{syntax_name}' -> '{value}'"
            )
            conflict = None
            if core_proposal is None or engine_proposals:
                conflict = {
                    "timestamp": datetime.now().isoformat(),
                    "syntax": syntax_name,
                    "domain": domain,
                    "verdict": "SOVEREIGN_NATIVE_OVERRIDE",
                    "reason": f"Arbitrage natif PST Justice ({domain}) : '{syntax_name}' validé selon le registre officiel malgré un désaccord ou rejet de moteur."
                }
                self.resolved_conflicts.append(conflict)
                self._record_precedent(syntax_name, conflict["verdict"], "OFFICIAL_REGISTRY", f"{syntax_name} ({desc})", order)

            return {
                "syntax": syntax_name,
                "value": value,
                "segments": [(syntax_name, desc)],
                "semantic": f"{syntax_name} ({desc})",
                "native_order": order,
                "domain": domain,
                "arbitrated_by": "PST_JUSTICE_AI_SOVEREIGN",
            }, conflict

        # 2. Décomposition native autonome par segments connus
        parts = syntax_name.split("-")
        if len(parts) > 1 and all(p in self.registry_semantics for p in parts):
            desc_parts = [(p, self.registry_semantics[p]) for p in parts]
            sem = " + ".join([f"{p} ({d})" for p, d in desc_parts])
            order = f"[PST-JUSTICE:{domain.upper()}] Composition native synthétisée pour '{syntax_name}' = '{value}'"
            conflict = {
                "timestamp": datetime.now().isoformat(),
                "syntax": syntax_name,
                "domain": domain,
                "verdict": "AUTONOMOUS_COMPOSITION_RESOLVED",
                "reason": f"Tous les segments natifs de '{syntax_name}' sont valides ; l'IA Justice autorise la composition."
            }
            self.resolved_conflicts.append(conflict)
            self._record_precedent(syntax_name, conflict["verdict"], "NATIVE_SEGMENTS", sem, order)
            return {
                "syntax": syntax_name,
                "value": value,
                "segments": desc_parts,
                "semantic": sem,
                "native_order": order,
                "domain": domain,
                "arbitrated_by": "PST_JUSTICE_AI_SOVEREIGN",
            }, conflict

        # 3. Jurisprudence antérieure autonome
        if syntax_name in self.precedents and core_proposal is None:
            prev = self.precedents[syntax_name]
            conflict = {
                "timestamp": datetime.now().isoformat(),
                "syntax": syntax_name,
                "domain": domain,
                "verdict": "PRECEDENT_JURISPRUDENCE_APPLIED",
                "reason": f"Application de la jurisprudence PST Justice enregistrée ({prev.get('rule')})."
            }
            self.resolved_conflicts.append(conflict)
            return {
                "syntax": syntax_name,
                "value": value,
                "segments": [(syntax_name, prev.get("semantic", "Jurisprudence PST"))],
                "semantic": prev.get("semantic", syntax_name),
                "native_order": prev.get("native_order", f"[PST-JUSTICE] '{syntax_name}' -> '{value}'"),
                "domain": domain,
                "arbitrated_by": "PST_JUSTICE_AI_SOVEREIGN",
            }, conflict

        # 4. Arbitrage entre moteurs spécialisés
        valid_engine_orders = [p for p in engine_proposals if isinstance(p, dict) and p.get("native_order")]
        if core_proposal is None and valid_engine_orders:
            chosen = valid_engine_orders[0]
            conflict = {
                "timestamp": datetime.now().isoformat(),
                "syntax": syntax_name,
                "domain": domain,
                "verdict": "ENGINE_CONFLICT_ARBITRATED",
                "reason": f"PST CORE n'a pas tranché '{syntax_name}' ; l'IA Justice retient la résolution du moteur spécialisé ({domain})."
            }
            self.resolved_conflicts.append(conflict)
            return {
                "syntax": syntax_name,
                "value": value,
                "segments": chosen.get("segments", [(syntax_name, "Arbitré par moteur")]),
                "semantic": chosen.get("semantic", syntax_name),
                "native_order": chosen["native_order"],
                "domain": domain,
                "arbitrated_by": "PST_JUSTICE_AI_SOVEREIGN",
            }, conflict

        if isinstance(core_proposal, dict) and core_proposal.get("native_order"):
            core_proposal["domain"] = domain
            core_proposal["arbitrated_by"] = "PST_JUSTICE_AI_SOVEREIGN"
            return core_proposal, None

        issue = {
            "timestamp": datetime.now().isoformat(),
            "syntax": syntax_name,
            "domain": domain,
            "value": value,
            "verdict": "UNRESOLVED_NATIVE_VIOLATION",
        }
        self.unresolved_issues.append(issue)
        return None, None

    def arbitrate_block_collisions(self, block_statements_by_block):
        """
        Détecte et tranche les conflits de valeurs pour une même clé entre les 5 blocs PST.
        La plus haute autorité de bloc gagne (VERIFY > RESULT > INTERPRET > OBSERVE > EXPERIMENT).
        """
        seen_keys = {}
        block_conflicts = []

        ordered_blocks = sorted(
            block_statements_by_block.items(),
            key=lambda item: BLOCK_AUTHORITY.get(item[0], 0),
            reverse=True
        )

        for b_name, stmts in ordered_blocks:
            for k, v in stmts:
                if k in seen_keys and seen_keys[k]["value"] != v:
                    winner = seen_keys[k]
                    c = {
                        "timestamp": datetime.now().isoformat(),
                        "syntax": k,
                        "winner_block": winner["block"],
                        "winner_value": winner["value"],
                        "overridden_block": b_name,
                        "overridden_value": v,
                        "verdict": "BLOCK_COLLISION_RESOLVED",
                        "reason": f"Conflit sur '{k}' entre {winner['block']} ('{winner['value']}') et {b_name} ('{v}') : priorité à {winner['block']}."
                    }
                    block_conflicts.append(c)
                    self.resolved_conflicts.append(c)
                elif k not in seen_keys:
                    seen_keys[k] = {"block": b_name, "value": v}

        return block_conflicts

    def arbitrate_pipeline(self, verify_passed, notifications):
        """
        Décision finale souveraine de l'IA Justice :
        - Bloque uniquement sur les violations réelles (unités px/% interdites, syntaxes étrangères PST-SYN-002).
        - Lève les blocages injustifiés liés aux rejets partiels de PST CORE lorsque l'IA Justice a résolu les conflits.
        """
        hard_violations = [
            n for n in notifications
            if n.get("level") == "ERROR" and n.get("code") in ("PST-SYN-002", "PST-VAL-001")
        ]
        soft_core_rejects = [
            n for n in notifications
            if n.get("level") == "ERROR" and n.get("code") == "PST-SYN-001"
        ]

        if hard_violations:
            final_passed = False
        elif not verify_passed and len(soft_core_rejects) > 0 and len(self.resolved_conflicts) > 0:
            final_passed = True
        else:
            final_passed = bool(verify_passed)

        return {
            "passed": final_passed,
            "sovereign": True,
            "hard_violations_count": len(hard_violations),
            "resolved_conflicts_count": len(self.resolved_conflicts),
            "unresolved_issues_count": len(self.unresolved_issues),
            "resolved_conflicts": self.resolved_conflicts,
            "unresolved_issues": self.unresolved_issues,
        }
