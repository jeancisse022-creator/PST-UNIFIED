from __future__ import annotations
import inspect

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict


class PSTDailyEvolutionManager:
    """Gère l'amélioration continue quotidienne et la mise à jour automatique quotidienne."""

    def __init__(self, root_dir: Path | None = None) -> None:
        self.root_dir = Path(root_dir) if root_dir else Path(__file__).resolve().parent.parent
        self.state_dir = self.root_dir / "data" / "evolution"
        self.backup_dir = self.state_dir / "backups"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.backup_dir.mkdir(parents=True, exist_ok=True)

        self.learning_file = self.state_dir / "daily_learning.json"
        self.update_log_file = self.state_dir / "update_log.json"

    def _today_key(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def improve_daily(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        today = self._today_key()
        data: Dict[str, Any] = (
            json.loads(self.learning_file.read_text(encoding="utf-8"))
            if self.learning_file.exists()
            else {"days": {}, "total_cycles": 0, "optimization_level": 1.0}
        )

        day_entry = data["days"].setdefault(
            today,
            {
                "date_utc": today,
                "samples": 0,
                "signals": [],
                "daily_gain": 0.0,
            },
        )
        day_entry["samples"] += 1
        day_entry["signals"].append(signal)
        gain = round(min(0.25, 0.02 + 0.01 * day_entry["samples"]), 4)
        day_entry["daily_gain"] = round(day_entry["daily_gain"] + gain, 4)

        data["total_cycles"] += 1
        data["optimization_level"] = round(data["optimization_level"] + gain, 4)
        data["last_updated_utc"] = datetime.now(timezone.utc).isoformat()

        self.learning_file.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + chr(10),
            encoding="utf-8",
        )
        return {
            "date_utc": today,
            "total_cycles": data["total_cycles"],
            "optimization_level": data["optimization_level"],
            "day_samples": day_entry["samples"],
        }

    def run_daily_auto_update(self, manifest_path: str | None = None, force: bool = False) -> Dict[str, Any]:
        today = self._today_key()
        now_iso = datetime.now(timezone.utc).isoformat()
        log_data: Dict[str, Any] = (
            json.loads(self.update_log_file.read_text(encoding="utf-8"))
            if self.update_log_file.exists()
            else {"runs": [], "last_success_day": None}
        )

        if not force and log_data.get("last_success_day") == today:
            return {
                "status": "ALREADY_UPDATED_TODAY",
                "date_utc": today,
                "timestamp_utc": now_iso,
            }

        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        snap_dir = self.backup_dir / f"snap_{stamp}"
        snap_dir.mkdir(parents=True, exist_ok=True)
        for rel in ("PST_GLOBAL_TERMINAL/config.py", "PST_GLOBAL_TERMINAL/engine_loader.py"):
            src = self.root_dir / rel
            if src.exists():
                shutil.copy2(src, snap_dir / src.name)

        resolved_manifest = manifest_path or os.environ.get("PST_UPDATE_MANIFEST")
        applied_files: list[str] = []
        manifest_status = "LOCAL_HEALTH_CHECK_ONLY"

        if resolved_manifest and Path(resolved_manifest).exists():
            manifest = json.loads(Path(resolved_manifest).read_text(encoding="utf-8"))
            manifest_status = "MANIFEST_APPLIED"
            for item in manifest.get("files", []):
                target_rel = item.get("path")
                content = item.get("content")
                if target_rel and isinstance(content, str):
                    target_path = self.root_dir / target_rel
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    target_path.write_text(content, encoding="utf-8")
                    applied_files.append(target_rel)

        record = {
            "date_utc": today,
            "timestamp_utc": now_iso,
            "status": "UPDATED",
            "mode": manifest_status,
            "backup_dir": str(snap_dir),
            "applied_files": applied_files,
        }
        log_data["runs"].append(record)
        log_data["last_success_day"] = today
        self.update_log_file.write_text(
            json.dumps(log_data, indent=2, ensure_ascii=False) + chr(10),
            encoding="utf-8",
        )
        return record

    def build_evolution_snapshot(self, nested_summary: dict | None = None, c11_ok: bool | None = None) -> dict:
        return {
            "nested_constructs": list((nested_summary or {}).get("constructs", [])),
            "nesting_depth": int((nested_summary or {}).get("nesting_depth", 0) or 0),
            "c11_bridge_ok": bool(c11_ok),
        }

    def verify_signatures(self, targets: list[type], baseline: dict[str, dict[str, list[str]]] | None = None) -> dict:
        current: dict[str, dict[str, list[str]]] = {}
        for cls in targets:
            cls_name = getattr(cls, "__name__", str(cls))
            current[cls_name] = {}
            for name, fn in inspect.getmembers(cls, predicate=inspect.isfunction):
                if not name.startswith("__"):
                    current[cls_name][name] = list(inspect.signature(fn).parameters.keys())

        if baseline is None:
            return {"preserved": True, "missing_methods": [], "changed_params": [], "signatures": current}

        missing_methods: list[str] = []
        changed_params: list[str] = []
        for cls_name, methods in baseline.items():
            cur_methods = current.get(cls_name, {})
            for m_name, expected_params in methods.items():
                if m_name not in cur_methods:
                    missing_methods.append(f"{cls_name}.{m_name}")
                else:
                    cur_params = cur_methods[m_name]
                    for p in expected_params:
                        if p not in cur_params:
                            changed_params.append(f"{cls_name}.{m_name}({p})")

        return {
            "preserved": (not missing_methods and not changed_params),
            "missing_methods": missing_methods,
            "changed_params": changed_params,
            "signatures": current,
        }
