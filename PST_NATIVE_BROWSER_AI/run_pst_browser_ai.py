#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import webbrowser
from engines.pst_browser_ai import PSTNativeBrowserAI, PREVIEW_HTML

if __name__ == "__main__":
    ai = PSTNativeBrowserAI()
    ai.start_autonomous_evolution_loop()

    # Programme de test complet intégrant les 5 blocs et les imbrications personnalisées
    sample_pst = """
    EXPERIMENT [
        nm="ERAGENX WORKSPACE NATIF"
        obj="video"
        tp="application-intelligente"
        vers="2.0"
        Ql="pro"
        grm="X"
    ]
    OBSERVE [
        pro-wlp-cl="cyan"
        fg-obj="voitures"
        Luxicolor="silver"
        interspace="4prc"
    ]
    INTERPRET [
        wst="100prc"
        larg="80prc"
        h="60prc"
        pos="Cnt"
        move="glissement-fluide"
        during="2snd"
        btt-action="open"
        btt-target="workspace-stream"
    ]
    VERIFY [
        auth="verified"
        prm="authorized"
        obli="respect-grammaire-pst"
    ]
    RESULT [
        Pst="Workspace PST 2.0 prêt et synchronisé avec le navigateur"
        stt="operational"
    ]
    """

    print("=== DÉMARRAGE DE L'IA INTERPRÉTEUR NAVIGATEUR PST 2.0 ===")
    ai.parse_and_execute(sample_pst)
    print(f"\n✅ Aperçu Workspace généré : {PREVIEW_HTML}")
    print("🔄 Mise à jour autonome active (1 seconde / approfondissement 1 minute)...")
