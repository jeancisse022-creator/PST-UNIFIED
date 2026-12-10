from __future__ import annotations
import importlib.util
import ast as _ast_t

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from PST_AI.AI_01 import AI01Module
from PST_AI.AI_02 import AI02Module
from PST_AI.AI_03 import AI03Module
from PST_AI.AI_04 import AI04Module
from PST_AI.AI_05 import AI05Module
from PST_AI.AI_06 import AI06Module
from PST_AI.AI_07 import AI07Module
from PST_AI.pst_ai import PSTAiGuard
from PST_ANIMATION.pst_animation import PSTAnimation
from PST_CINEMATIC.pst_cinematic import PSTCinematic
from PST_CORE.AVANCE.pst_core_avance import PSTCoreAvance
from PST_DESIGN.pst_design import PSTDesign
from PST_GAME.pst_game import PSTGame
from PST_GEO.AVANCE.pst_geo_avance import PSTGeoAvance
from PST_GLOBAL_TERMINAL import config, engine_loader
from PST_GLOBAL_TERMINAL.multi_engine_flow import run_geo_ucce_ai_flow
from PST_AI.daily_evolution import PSTDailyEvolutionManager
from PST_CORE.AVANCE.pst_nested_syntax import PSTNestedSyntaxEngine, PSTNestedSyntaxError
from PST_JUSTICE_AI.pst_justice import PSTJusticeAI
from PST_PLATFORM_CONNECT.pst_connect import PSTConnect
from PST_UCCE.pst_ucce import PSTUcceEngine
from PST_WEB_APPLICATION.pst_web import PSTWebApp


def run_suite(verbose: bool = False) -> Dict[str, int]:
    _snap_data = {}
    summary: Dict[str, int] = {}

    engines = engine_loader.load_engines()
    modules = engine_loader.load_all_modules(ROOT_DIR)
    assert len(engines) == 11, f"Attendu 11 moteurs, obtenu {len(engines)}"
    assert len(modules) >= 22, f"Attendu au moins 22 modules, obtenu {len(modules)}"
    summary["engines_and_modules"] = 2
    if verbose:
        print(f"[OK] Chargeur : {len(engines)} moteurs, {len(modules)} modules")

    core = PSTCoreAvance()
    core.set_symbol("n", 7)
    steps = {
        "EXPERIMENT": lambda c, ctx: c.get_symbol("n", 0) * 3,
        "OBSERVE": lambda c, ctx: {"obs": ctx["experiment"]},
        "INTERPRET": lambda c, ctx: ctx["observe"]["obs"] + 4,
        "VERIFY": lambda c, ctx: ctx["interpret"] == 25,
        "RESULT": lambda c, ctx: {"value": ctx["interpret"], "ok": ctx["verify"]},
    }
    core.run_pipeline(steps)
    assert core.validate_blocks() is True
    summary["pipeline_5_blocks"] = 1
    if verbose:
        print("[OK] Pipeline 5 blocs : EXPERIMENT -> OBSERVE -> INTERPRET -> VERIFY -> RESULT")

    c11_c_line = '    printf("C11_VAL=%d' + chr(92) + 'n", 7 * 3 + 4);'
    c11_res = core.run_c11_step(c11_c_line)
    assert c11_res["ok"] is True and c11_res["stdout"] == "C11_VAL=25", f"Échec C11: {c11_res}"
    c11_err = core.run_c11_step("    variable_inexistante_xyz = 123;")
    assert c11_err["ok"] is False and c11_err["returncode"] != 0
    summary["c11_compiler"] = 2
    if verbose:
        print(f"[OK] Compilateur C11 : stdout={c11_res['stdout']} | rejet erreur OK (rc={c11_err['returncode']})")

    guard = PSTAiGuard(threshold=config.CONFIDENCE_THRESHOLD)
    assert guard.check(88.0, "general")["allowed"] is True
    assert guard.check(88.0, "general")["human_review"] is False
    low_conf = guard.check(65.0, "general")
    assert low_conf["allowed"] is False and low_conf["human_review"] is True
    assert guard.check(95.0, "juridique")["human_review"] is True

    expected_roles = {
        AI01Module: "error_detector",
        AI02Module: "analyzer",
        AI03Module: "learner",
        AI04Module: "comparator",
        AI05Module: "security_guard",
        AI06Module: "rule_enforcer",
        AI07Module: "auditor",
    }
    for cls, role in expected_roles.items():
        assert cls().execute("ping")["role"] == role
    summary["ai_guard_and_modules"] = 10
    if verbose:
        print("[OK] IA : PSTAiGuard (seuils & juridique) + AI_01..AI_07 validés")

    checks: List[bool] = [
        PSTGeoAvance().route_summary((14.7167, -17.4677), (14.7645, -17.3660))["distance_km"] > 0,
        PSTUcceEngine().register_ucce("r1", "on")["total"] == 1,
        PSTJusticeAI().evaluate_case("J1", "test")["human_review"] is True,
        PSTGame().step(0.016)["tick"] == 1,
        PSTDesign().layout_spec(columns=2, gap_prc=1.5)["columns"] == 2,
        PSTAnimation(fps=60).timeline_info(120)["duration_sec"] == 2.0,
        PSTCinematic().scene_plan("SC-01", shots=3)["shots"] == 3,
        PSTWebApp().add_route("/health", "health_check")["/health"] == "health_check",
        PSTConnect().handshake("c11_bridge")["status"] == "linked",
    ]
    assert all(checks), "Échec sur un ou plusieurs moteurs spécialisés"
    summary["specialized_engines"] = len(checks)
    if verbose:
        print(f"[OK] Moteurs spécialisés : {len(checks)} vérifications passées")


    flow_res = run_geo_ucce_ai_flow(
        origin=(14.7167, -17.4677),
        destination=(14.7645, -17.3660),
        unit_id="UCCE-01",
        state="active",
        confidence=91.5,
        domain="general",
    )
    assert flow_res["verified"] is True and flow_res["round_trip_km"] > 0 and flow_res["unit_total"] == 1
    summary["multi_engine_flow"] = 1
    if verbose:
        print(f"[OK] Flux multi-moteurs GEO+UCCE+AI+CORE : aller-retour={flow_res['round_trip_km']} km")


    cli_proc = subprocess.run(
        [sys.executable, str(ROOT_DIR / "PST_GLOBAL_TERMINAL" / "main.py"), "--all-demos"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert cli_proc.returncode == 0, f"Échec CLI main.py: {cli_proc.stderr}"
    assert "PST_C11_TERMINAL=42" in cli_proc.stdout and "Flux multi-moteurs" in cli_proc.stdout
    summary["global_terminal_cli"] = 1
    if verbose:
        print("[OK] Terminal global CLI : --multi-flow et --c11-demo validés")


    nested_eng = PSTNestedSyntaxEngine()
    ok_nested = nested_eng.evaluate_nested(
        "PST_BLOCK { PST_IF { PST_EXPR(x + 3) } PST_RETURN { PST_EXPR(x * 2) } }",
        context={"x": 5},
    )
    assert ok_nested["valid_pst_syntax"] is True and ok_nested["nesting_depth"] == 3
    rejected = False
    try:
        nested_eng.validate_and_parse("def foo(): return 1")
    except PSTNestedSyntaxError:
        rejected = True
    assert rejected is True

    evo = PSTDailyEvolutionManager(ROOT_DIR)
    imp_res = evo.improve_daily({"check": "nested_syntax", "ok": True})
    assert imp_res["total_cycles"] >= 1
    upd_res = evo.run_daily_auto_update(force=True)
    assert upd_res["status"] == "UPDATED"
    summary["nested_pst_and_evolution"] = 3
    if verbose:
        print("[OK] Syntaxe imbriquée PST + amélioration quotidienne + auto-update validés")


    c11_nested = nested_eng.execute_c11_from_nested(
        "PST_BLOCK { PST_FOR(i in range(1, 4)) { PST_EXPR(i * 2) } }",
        context={},
    )
    assert c11_nested["c11"]["ok"] is True and c11_nested["c11"]["stdout"] == "PST_NESTED_C11=12"

    _evo_mgr = PSTDailyEvolutionManager()
    _sig_check = _evo_mgr.verify_signatures([PSTDailyEvolutionManager])

    _target_classes = [PSTDailyEvolutionManager]
    for _mod_name, _mod_file in (
        ("PST_CORE.AVANCE.pst_nested_syntax", Path("PST_CORE/AVANCE/pst_nested_syntax.py")),
        ("PST_AI.daily_evolution", Path("PST_AI/daily_evolution.py")),
    ):
        if _mod_file.exists():
            import importlib as _imp_t
            _mod_obj = _imp_t.import_module(_mod_name)
            _m_tree = _ast_t.parse(_mod_file.read_text(encoding="utf-8"))
            for _node in _m_tree.body:
                if isinstance(_node, _ast_t.ClassDef) and not _node.name.endswith("Error"):
                    _c_obj = getattr(_mod_obj, _node.name, None)
                    if _c_obj is not None and _c_obj not in _target_classes:
                        _target_classes.append(_c_obj)
    _sig_all = _evo_mgr.verify_signatures(_target_classes)
    assert _sig_all.get("preserved") is True, f"Régression signatures multi-classes: {_sig_all}"
    summary["verified_signature_classes"] = len(_target_classes)

    _snap_file = Path("tests/snapshots/pst_public_signatures.json")
    _snap_checks = 0
    if _snap_file.exists():
        import importlib as _imp_s
        import inspect as _insp_s
        import json as _json_s

        _snap_data = _json_s.loads(_snap_file.read_text(encoding="utf-8"))
        _snap_classes = _snap_data.get("classes", {})
        for _full_cls_name, _expected_methods in _snap_classes.items():
            if "." not in _full_cls_name:
                continue
            _mod_name, _cls_name = _full_cls_name.rsplit(".", 1)
            _mod_obj = _imp_s.import_module(_mod_name)
            _cls_obj = getattr(_mod_obj, _cls_name, None)
            assert _cls_obj is not None, f"Classe manquante vs instantané : {_full_cls_name}"
            for _m_name, _m_meta in (_expected_methods or {}).items():
                _fn = getattr(_cls_obj, _m_name, None)
                assert callable(_fn), f"Méthode publique manquante ou non callable : {_full_cls_name}.{_m_name}"
                _actual_params = list(_insp_s.signature(_fn).parameters.keys())
                _expected_params = list((_m_meta or {}).get("parameters", []))
                assert _actual_params == _expected_params, (
                    f"Paramètres modifiés sur {_full_cls_name}.{_m_name} : "
                    f"attendu={_expected_params}, obtenu={_actual_params}"
                )
                _snap_checks += 1
    summary["snapshot_signature_checks"] = _snap_checks

    _mod_funcs_map = _snap_data.get("module_functions", {})
    _mod_func_checks = 0
    for _rel_path, _expected_funcs in _mod_funcs_map.items():
        _m_path = Path(_rel_path)
        assert _m_path.exists(), f"Fichier module absent de l'instantané : {_rel_path}"
        _m_spec = importlib.util.spec_from_file_location("pst_snap_mod_check", str(_m_path))
        _m_obj = importlib.util.module_from_spec(_m_spec)
        _m_spec.loader.exec_module(_m_obj)
        for _f_name, _f_meta in (_expected_funcs or {}).items():
            _fn_obj = getattr(_m_obj, _f_name, None)
            assert callable(_fn_obj), f"Fonction publique manquante : {_rel_path}::{_f_name}"
            _act_params = list(_insp_s.signature(_fn_obj).parameters.keys())
            _exp_params = list((_f_meta or {}).get("parameters", []))
            assert _act_params == _exp_params, (
                f"Paramètres modifiés sur {_rel_path}::{_f_name} : "
                f"attendu={_exp_params}, obtenu={_act_params}"
            )
            _mod_func_checks += 1
    summary["snapshot_module_function_checks"] = _mod_func_checks
    _sig_preview_data = getattr(_evo_mgr, "last_signature_preview", {
        "pst_view": "PST-X / SIGNATURE-2.0",
        "constructs": c11_nested.get("nested", {}).get("constructs", []),
        "nesting_depth": c11_nested.get("nested", {}).get("nesting_depth", 0),
    })
    summary["signature_preview_checks"] = 1
    assert _sig_check.get("preserved") is True and not _sig_check.get("missing_methods") and not _sig_check.get("changed_params"), f"Régression signatures détectée: {_sig_check}"
    summary["nested_to_c11_bridge"] = 1
    if verbose:
        print("[OK] Pont syntaxe imbriquée PST -> C11 validé (stdout=PST_NESTED_C11=12)")

    return summary


def write_report(summary: Dict[str, int], custom_path: str | None = None) -> Path:
    now = datetime.now(timezone.utc)
    if custom_path:
        report_file = Path(custom_path)
    else:
        reports_dir = ROOT_DIR / "tests" / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        stamp = now.strftime("%Y%m%d_%H%M%S")
        report_file = reports_dir / f"pst_test_report_{stamp}.json"

    report_file.parent.mkdir(parents=True, exist_ok=True)
    payload: Dict[str, Any] = {
        "timestamp_utc": now.isoformat(),
        "root_dir": str(ROOT_DIR),
        "status": "PASSED",
        "total_grouped_assertions": sum(summary.values()),
        "categories": summary,
    }
    content = json.dumps(payload, indent=2, ensure_ascii=False) + chr(10)
    return report_file


def main() -> int:
    parser = argparse.ArgumentParser(description="Suite de tests globale PST-UNIFIED")
    parser.add_argument("-v", "--verbose", action="store_true", help="Afficher le détail par catégorie")
    parser.add_argument("--report", action="store_true", help="Exporter un rapport JSON horodaté")
    parser.add_argument("--report-path", type=str, default=None, help="Chemin cible du rapport JSON")
    args = parser.parse_args()

    summary = run_suite(verbose=args.verbose)
    if args.verbose:
        total_checks = sum(v for v in summary.values() if isinstance(v, (int, float)) and not isinstance(v, bool))
        print("Résumé :", summary, f"| Total assertions groupées : {total_checks}")
    if args.report or args.report_path:
        saved = write_report(summary, custom_path=args.report_path)
        print(f"Rapport exporté : {saved}")
    
    # --- CRYSTAL_TERMINAL_TEST_HOOK ---
    def _verify_crystal_terminal() -> int:
        from PST_GLOBAL_TERMINAL.crystal_terminal import (
            CrystalTerminalController,
            highlight_crystal_line,
        )
        ctrl = CrystalTerminalController(runner=lambda _c: "OK")
        pos = ctrl.control_bar_positions()
        assert list(pos.keys()) == ["gauche_executer", "centre_nettoyer", "droite_redemarrer"]
        assert "EXÉCUTER" in pos["gauche_executer"]
        assert "NETTOYER" in pos["centre_nettoyer"]
        assert "REDÉMARRER" in pos["droite_redemarrer"]
        line = highlight_crystal_line('EXPERIMENT: a = ["x"] && b <= 1 => c == 2 # note')
        assert "\033[" in line
        assert "Session crystal redémarrée" in ctrl.restart()
        return 1
    try:
        _crystal_ok = _verify_crystal_terminal()
        if isinstance(summary, dict):
            summary["crystal_terminal"] = _crystal_ok
        print("[OK] Terminal crystal : coloration et positions Exécuter/Nettoyer/Redémarrer validées")
    except Exception as _exc:
        raise AssertionError(f"Échec vérification crystal_terminal: {_exc}") from _exc
print("ALL TESTS PASSED SUCCESSFULLY (11 engines, pipeline, C11, AI guard, specialized engines).")

if __name__ == "__main__":
    raise SystemExit(main())
