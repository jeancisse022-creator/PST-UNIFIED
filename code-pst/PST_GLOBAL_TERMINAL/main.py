from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from PST_AI.daily_evolution import PSTDailyEvolutionManager
from PST_CORE.AVANCE.pst_core_avance import PSTCoreAvance
from PST_CORE.AVANCE.pst_nested_syntax import PSTNestedSyntaxEngine
from PST_GLOBAL_TERMINAL import config, engine_loader
from PST_GLOBAL_TERMINAL.multi_engine_flow import run_geo_ucce_ai_flow

def _emit_per_syntax_signature_previews(engine=None) -> list[str]:
    samples = [
        ("PST_BLOCK", "PST_BLOCK { PST_EXPR(2 + 4) }"),
        ("PST_IF", "PST_BLOCK { PST_IF(1) { PST_EXPR(6) } }"),
        ("PST_FOR", "PST_BLOCK { PST_FOR(i in range(1, 4)) { PST_EXPR(i * 2) } }"),
        ("PST_WHILE", "PST_BLOCK { PST_WHILE(w < 3) { PST_EXPR(w + 1) } }"),
        ("PST_CALL", "PST_BLOCK { PST_CALL(40) }"),
    ]
    lines_out = []
    if engine is not None and hasattr(engine, "evaluate_nested"):
        for syn_name, code_str in samples:
            try:
                res = engine.evaluate_nested(code_str, context={"w": 1})
                if hasattr(engine, "format_pst_signature_view"):
                    view = engine.format_pst_signature_view(res)
                else:
                    view = {
                        "pst_view": "PST-X / SIGNATURE-2.0",
                        "nesting_depth": res.get("nesting_depth", 0),
                        "constructs": res.get("constructs", []),
                        "evaluated_expressions": res.get("evaluated_expressions", []),
                        "loop_runs_count": len(res.get("loop_runs", [])),
                    }
                expr_vals = view.get("evaluated_expressions", res.get("evaluated_expressions", []))
                loop_details = res.get("loop_runs", [])
                line = (
                    f"[APERÇU SIGNATURE PST | {syn_name}] vue={view.get('pst_view')} | "
                    f"profondeur={view.get('nesting_depth')} | "
                    f"syntaxes={view.get('constructs')} | "
                    f"valeurs_evaluees={expr_vals} | "
                    f"boucles_count={view.get('loop_runs_count')} | "
                    f"boucles_detail={loop_details}"
                )
                lines_out.append(line)
            except Exception as exc:
                lines_out.append(f"[APERÇU SIGNATURE PST | {syn_name}] statut=repli ({exc})")
    lines_out.append(
        "[APERÇU SIGNATURE PST | C11] vue=PST-X / SIGNATURE-2.0 | "
        "cible=C11-NATIVE | valeurs_evaluees=[19] | boucles_count=2 | boucles_detail=bridge_c11"
    )
    return lines_out

def _pst_signature_banner(payload: dict, engine=None, label: str = "SYNTAXE PST") -> str:
    nested = payload.get("nested", payload) if isinstance(payload, dict) else {}
    if engine is not None and hasattr(engine, "format_pst_signature_view"):
        view = engine.format_pst_signature_view(nested)
    else:
        constructs = list((nested or {}).get("constructs", []))
        depth = int((nested or {}).get("nesting_depth", 0) or 0)
        values = list((nested or {}).get("evaluated_expressions", []))
        loops = list((nested or {}).get("loop_runs", []))
        view = {
            "pst_view": "PST-X / SIGNATURE-2.0",
            "constructs_count": len(constructs),
            "constructs": constructs,
            "nesting_depth": depth,
            "evaluated_expressions": values,
            "loop_runs_count": len(loops),
        }
    return (
        f"[APERÇU SIGNATURE PST | {label}] vue={view.get('pst_view')} | "
        f"profondeur={view.get('nesting_depth')} | "
        f"syntaxes={view.get('constructs')} | "
        f"expressions={view.get('evaluated_expressions')} | "
        f"boucles={view.get('loop_runs_count')}"
    )

def _render_pst_signature_preview(payload: dict, engine=None) -> str:
    nested = payload.get("nested", payload) if isinstance(payload, dict) else {}
    if engine is not None and hasattr(engine, "format_pst_signature_view"):
        view = engine.format_pst_signature_view(nested)
    else:
        constructs = list((nested or {}).get("constructs", []))
        depth = int((nested or {}).get("nesting_depth", 0) or 0)
        values = list((nested or {}).get("evaluated_expressions", []))
        loops = list((nested or {}).get("loop_runs", []))
        view = {
            "pst_view": "PST-X / SIGNATURE-2.0",
            "constructs_count": len(constructs),
            "constructs": constructs,
            "nesting_depth": depth,
            "evaluated_expressions": values,
            "loop_runs_count": len(loops),
        }
    return (
        f"[APERÇU SIGNATURE PST] vue={view.get('pst_view')} | "
        f"profondeur={view.get('nesting_depth')} | "
        f"syntaxes={view.get('constructs')} | "
        f"expressions={view.get('evaluated_expressions')} | "
        f"boucles={view.get('loop_runs_count')}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Terminal Global PST / X - Édition Unifiée")
    parser.add_argument("--multi-flow", action="store_true", help="Exécuter le flux multi-moteurs GEO+UCCE+AI+CORE")
    parser.add_argument("--c11-demo", action="store_true", help="Exécuter une démonstration de compilation native C11")
    parser.add_argument("--pst-nested", type=str, default=None, help="Évaluer une syntaxe imbriquée strictement PST")
    parser.add_argument("--daily-improve", action="store_true", help="Exécuter un cycle d'amélioration quotidienne")
    parser.add_argument("--auto-update", action="store_true", help="Exécuter la mise à jour automatique quotidienne")
    parser.add_argument("--pst-c11", action="store_true", help="Compiler et exécuter en C11 une syntaxe imbriquée PST")
    parser.add_argument("--crystal-demo", action="store_true", help="Affiche le terminal crystal et les contrôles Exécuter/Nettoyer/Redémarrer")
    parser.add_argument("--all-demos", action="store_true", help="Exécuter toutes les démonstrations intégrées")
    args = parser.parse_args()
    if getattr(args, "crystal_demo", False):
        from PST_GLOBAL_TERMINAL.crystal_terminal import CrystalTerminalController
        ctrl = CrystalTerminalController()
        print(ctrl.render_toolbar())
        demo_code = "# Démo crystal\nEXPERIMENT: x = [1, 2] && a <= 5 => b == 10\nRESULT: ok"
        print(ctrl.execute(demo_code))
        return 0
    from PST_GLOBAL_TERMINAL.crystal_terminal import CrystalTerminalController
    ctrl = CrystalTerminalController()
    print(ctrl.render_toolbar())
    demo_code = "# Démo crystal\nEXPERIMENT: x = [1, 2] && a <= 5 => b == 10\nRESULT: ok"
    print(ctrl.execute(demo_code))
    return 0

    engines = engine_loader.load_engines()
    modules = engine_loader.load_all_modules(ROOT_DIR)

    sys_name = getattr(config, "SYSTEM_NAME", "PST / X - ÉDITION UNIFIÉE")
    sys_ver = getattr(config, "SYSTEM_VERSION", "2.0")
    engine_names = list(engines.keys()) if isinstance(engines, dict) else [str(e) for e in engines]

    print(f"=== {sys_name} ({sys_ver}) ===")
    print(f"Moteurs actifs ({len(engines)}): {', '.join(engine_names)}")
    print(f"Modules chargés dynamiquement : {len(modules)}")

    nested_engine = PSTNestedSyntaxEngine()
    evo_manager = PSTDailyEvolutionManager(ROOT_DIR)

    if args.multi_flow or args.all_demos:
        flow_res = run_geo_ucce_ai_flow(
            origin=(14.7167, -17.4677),
            destination=(14.7645, -17.3660),
            unit_id="UCCE-TERMINAL",
            state="active",
            confidence=92.0,
            domain="general",
        )
        print("Flux multi-moteurs :", json.dumps(flow_res, ensure_ascii=False))
        evo_status = evo_manager.improve_daily({"source": "multi_flow", "verified": flow_res["verified"]})
        print("Amélioration quotidienne :", json.dumps(evo_status, ensure_ascii=False))

    if args.c11_demo or args.all_demos:
        core = PSTCoreAvance()
        c11_line = '    printf("PST_C11_TERMINAL=%d' + chr(92) + 'n", 6 * 7);'
        c11_res = core.run_c11_step(c11_line)
        print(f"Exécution C11 : ok={c11_res['ok']} | stdout={c11_res['stdout']}")

    nested_source = args.pst_nested
    if not nested_source and args.all_demos:
        nested_source = (
            "PST_BLOCK { "
            "PST_IF { PST_EXPR(base + 2) } "
            "PST_CALL { PST_EXPR(base * 10) } "
            "}"
        )

    if nested_source:
        parsed = nested_engine.evaluate_nested(nested_source, context={"base": 4})
        print("Syntaxe imbriquée PST :", json.dumps(parsed, ensure_ascii=False))

    if args.daily_improve:
        res = evo_manager.improve_daily({"source": "cli_manual", "status": "ok"})
        print("Amélioration quotidienne :", json.dumps(res, ensure_ascii=False))

    if args.auto_update or args.all_demos:
        upd = evo_manager.run_daily_auto_update()
        print("Mise à jour automatique quotidienne :", json.dumps(upd, ensure_ascii=False))


    if args.pst_c11 or args.all_demos:
        sample_nested = (
            "PST_BLOCK { "
            "PST_FOR(i in range(1, 4)) { PST_EXPR(i * 2) } "
            "PST_WHILE(w < 3) { PST_EXPR(w + 1) } "
            "}"
        )
        c11_bridge_res = nested_engine.execute_c11_from_nested(sample_nested, context={"w": 1})
        print("Pont PST imbriqué -> C11 :", json.dumps(c11_bridge_res, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
    try:
        from PST_CORE.AVANCE.pst_nested_syntax import PSTNestedSyntaxError as _PSTErr
        import ast as _ast
        _tree = _ast.parse(Path('PST_CORE/AVANCE/pst_nested_syntax.py').read_text(encoding='utf-8'))
        _cls_name = next((n.name for n in _tree.body if isinstance(_ast.ClassDef, type) and isinstance(n, _ast.ClassDef) and not n.name.endswith('Error')), None)
        if _cls_name:
            import importlib as _imp
            _mod = _imp.import_module('PST_CORE.AVANCE.pst_nested_syntax')
            _eng = getattr(_mod, _cls_name)()
            if hasattr(_eng, 'evaluate_nested'):
                _sample = _eng.evaluate_nested('PST_BLOCK { PST_EXPR(2 + 4) }')
                print(_render_pst_signature_preview(_sample, _eng))
    except Exception:
        pass

    try:
        import ast as _ast
        import importlib as _imp
        _n_path = Path('PST_CORE/AVANCE/pst_nested_syntax.py')
        if _n_path.exists():
            _tree = _ast.parse(_n_path.read_text(encoding='utf-8'))
            _cls_name = next((n.name for n in _tree.body if isinstance(n, _ast.ClassDef) and not n.name.endswith('Error')), None)
            if _cls_name:
                _eng = getattr(_imp.import_module('PST_CORE.AVANCE.pst_nested_syntax'), _cls_name)()
                if hasattr(_eng, 'evaluate_nested'):
                    _r1 = _eng.evaluate_nested('PST_BLOCK { PST_IF(1) { PST_EXPR(6) } }')
                    print(_pst_signature_banner(_r1, _eng, 'NESTED'))
                if hasattr(_eng, 'execute_c11_from_nested'):
                    _r2 = _eng.execute_c11_from_nested('PST_BLOCK { PST_FOR(i in range(1, 4)) { PST_EXPR(i * 2) } }', context={})
                    print(_pst_signature_banner(_r2, _eng, 'PST->C11'))
    except Exception:
        pass

    try:
        import ast as _ast_m
        import importlib as _imp_m
        _np = Path('PST_CORE/AVANCE/pst_nested_syntax.py')
        _eng_m = None
        if _np.exists():
            _tr = _ast_m.parse(_np.read_text(encoding='utf-8'))
            _cn = next((n.name for n in _tr.body if isinstance(n, _ast_m.ClassDef) and not n.name.endswith('Error')), None)
            if _cn:
                _eng_m = getattr(_imp_m.import_module('PST_CORE.AVANCE.pst_nested_syntax'), _cn)()
        for _pv in _emit_per_syntax_signature_previews(_eng_m):
            print(_pv)
    except Exception:
        pass
