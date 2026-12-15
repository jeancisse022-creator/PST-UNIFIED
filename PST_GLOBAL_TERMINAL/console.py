#!/usr/bin/env python3
from __future__ import annotations

import json
import shlex
import sys
from pathlib import Path
from typing import List

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from PST_AI.daily_evolution import PSTDailyEvolutionManager
from PST_CORE.AVANCE.pst_core_avance import PSTCoreAvance
from PST_CORE.AVANCE.pst_nested_syntax import PSTNestedSyntaxEngine
from PST_GLOBAL_TERMINAL import config, engine_loader
from PST_GLOBAL_TERMINAL.crystal_terminal import (
    CrystalTerminalController,
    highlight_crystal_source,
)
from PST_GLOBAL_TERMINAL.multi_engine_flow import run_geo_ucce_ai_flow


class PSTInteractiveConsole:
    """Console interactive PST / X (Édition Unifiée 2.0) avec mode crystal."""

    def __init__(self, root_dir: Path = ROOT_DIR) -> None:
        self.root_dir = root_dir
        self.crystal = CrystalTerminalController(runner=self._eval_pst_snippet)
        self.nested_engine = PSTNestedSyntaxEngine()
        self.evo_manager = PSTDailyEvolutionManager(self.root_dir)
        self.engines = engine_loader.load_engines()
        self.modules = engine_loader.load_all_modules(self.root_dir)
        self.history: List[str] = []

    def _eval_pst_snippet(self, code: str) -> str:
        stripped = code.strip()
        if not stripped:
            return ""
        if "PST_BLOCK" in stripped or "PST_IF" in stripped or "PST_FOR" in stripped or "PST_WHILE" in stripped:
            res = self.nested_engine.evaluate_nested(stripped, context={"base": 4, "w": 1})
            return json.dumps(res, ensure_ascii=False)
        if stripped.startswith("C11:"):
            c_stmt = stripped.split(":", 1)[1].strip()
            c11_res = PSTCoreAvance().run_c11_step(c_stmt)
            return json.dumps(c11_res, ensure_ascii=False)
        return f"OK · Bloc/expression PST / X analysé ({len(stripped.splitlines())} ligne(s))"

    def banner(self) -> str:
        sys_name = getattr(config, "SYSTEM_NAME", "PST / X - ÉDITION UNIFIÉE")
        sys_ver = getattr(config, "SYSTEM_VERSION", "2.0")
        engine_count = len(self.engines) if isinstance(self.engines, dict) else len(list(self.engines))
        return (
            f"{self.crystal.render_toolbar()}\n"
            f"{sys_name} ({sys_ver}) · {engine_count} moteurs · {len(self.modules)} modules\n"
            "Commandes : :help | :engines | :run <code ou multi-ligne> | :nested <expr> | :c11 <code_c> | :clear | :restart | :quit"
        )

    def print_help(self) -> None:
        print(
            "Commandes disponibles dans la console PST / X :\n"
            "  :help              Affiche cette aide\n"
            "  :engines           Liste les 11 moteurs actifs et les modules dynamiques\n"
            "  :run               Entre en saisie multi-lignes (terminer par une ligne contenant uniquement '.')\n"
            "  :nested <syntaxe>  Évalue une syntaxe imbriquée PST (ex: :nested PST_BLOCK { PST_EXPR(2 + 4) })\n"
            "  :c11 <instruction> Compile et exécute une instruction C11 via PSTCoreAvance\n"
            "  :clear             Efface l'écran et réaffiche la barre crystal\n"
            "  :restart           Redémarre la session crystal et vide le tampon\n"
            "  :quit / :exit      Quitte la console"
        )

    def handle_command(self, line: str) -> bool:
        """Traite une commande ':' ; retourne False si la boucle doit s'arrêter."""
        cmd = line.strip()
        if cmd in (":quit", ":exit"):
            return False
        if cmd == ":help":
            self.print_help()
            return True
        if cmd == ":engines":
            names = list(self.engines.keys()) if isinstance(self.engines, dict) else [str(e) for e in self.engines]
            print(f"Moteurs ({len(names)}): {', '.join(names)}")
            print(f"Modules dynamiques : {len(self.modules)}")
            return True
        if cmd == ":clear":
            print(self.crystal.clear())
            return True
        if cmd == ":restart":
            print(self.crystal.restart())
            return True
        if cmd.startswith(":nested "):
            expr = cmd[len(":nested "):].strip()
            res = self.nested_engine.evaluate_nested(expr, context={"base": 4, "w": 1})
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return True
        if cmd.startswith(":c11 "):
            stmt = cmd[len(":c11 "):].strip()
            res = PSTCoreAvance().run_c11_step(stmt)
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return True
        if cmd == ":run":
            print("Saisie multi-lignes (ligne '.' seule pour exécuter) :")
            buf: List[str] = []
            while True:
                try:
                    sub = input("... ")
                except EOFError:
                    break
                if sub.strip() == ".":
                    break
                buf.append(sub)
            block = "\n".join(buf)
            if block.strip():
                self.history.append(block)
                print(self.crystal.execute(block))
            return True

        print(f"Commande inconnue : {shlex.quote(cmd)} (tapez :help)")
        return True

    def repl(self) -> int:
        print(self.banner())
        while True:
            try:
                line = input("pst-x> ")
            except (EOFError, KeyboardInterrupt):
                print("\nFermeture de la console PST / X.")
                return 0
            if not line.strip():
                continue
            if line.lstrip().startswith(":"):
                if not self.handle_command(line):
                    print("À bientôt sur PST / X.")
                    return 0
                continue
            self.history.append(line)
            print(highlight_crystal_source(line))
            print(self._eval_pst_snippet(line))


def main() -> int:
    return PSTInteractiveConsole().repl()


if __name__ == "__main__":
    raise SystemExit(main())


# --- HOOK AUTOMATIQUE PST_NATIVE_BROWSER_AI ---
def launch_pst_browser_ai(target=None):
    import subprocess, sys
    cmd = [sys.executable, "PST_NATIVE_BROWSER_AI/bridge_console.py"]
    if target:
        cmd.append(target)
    return subprocess.run(cmd, check=False)
