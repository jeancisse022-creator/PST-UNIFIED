#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Passerelle officielle entre PST_GLOBAL_TERMINAL/console.py et PST_NATIVE_BROWSER_AI
Permet d'exécuter un fichier .pst ou un bloc PST directement depuis la console globale.
"""
import os
import sys
from engines.pst_browser_ai import PSTNativeBrowserAI, PREVIEW_HTML


def run_from_console(target=None):
    ai = PSTNativeBrowserAI()
    if target and os.path.isfile(target):
        with open(target, "r", encoding="utf-8") as f:
            source = f.read()
        print(f"📂 Chargement du fichier PST : {target}")
    elif target:
        source = target
    else:
        default_file = os.path.join(os.path.dirname(__file__), "app_demo.pst")
        with open(default_file, "r", encoding="utf-8") as f:
            source = f.read()
        print(f"📂 Chargement du projet par défaut : {default_file}")

    res = ai.parse_and_execute(source)
    print(f"🌐 Aperçu Workspace mis à jour : {PREVIEW_HTML}")
    return res


if __name__ == "__main__":
    arg = " ".join(sys.argv[1:]).strip() if len(sys.argv) > 1 else None
    run_from_console(arg)
