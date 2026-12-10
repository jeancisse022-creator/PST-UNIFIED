from __future__ import annotations

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict


@dataclass
class C11BuildResult:
    ok: bool
    gcc_available: bool
    returncode: int
    stdout: str
    stderr: str
    c_path: str
    bin_path: str


@dataclass
class PSTC11Compiler:
    std: str = "c11"
    gcc_bin: str = "gcc"

    def is_available(self) -> bool:
        return shutil.which(self.gcc_bin) is not None

    def render_main(self, body_c: str, includes: list[str] | None = None) -> str:
        inc_list = includes if includes is not None else ["<stdio.h>"]
        inc_lines = "\n".join(f"#include {h}" for h in inc_list)
        return f"""{inc_lines}

int main(void) {{
{body_c}
    return 0;
}}
"""

    def _run_ai_guard(self, c_source: str) -> tuple[bool, str]:
        for mod_name in ("PST_AI.ai_guard", "PST_AI.guard", "PST_AI"):
            try:
                mod = __import__(mod_name, fromlist=["PSTAiGuard"])
                guard_cls = getattr(mod, "PSTAiGuard", None)
                if guard_cls is None:
                    continue
                guard = guard_cls()
                for meth in ("validate_code", "check_code", "audit_code", "guard_text"):
                    fn = getattr(guard, meth, None)
                    if callable(fn):
                        res = fn(c_source)
                        if isinstance(res, dict) and (res.get("allowed") is False or res.get("ok") is False):
                            return False, str(res.get("reason") or res.get("stderr") or "Bloqué par PSTAiGuard")
                        if res is False:
                            return False, "Bloqué par PSTAiGuard"
            except Exception:
                continue
        return self._run_ai_guard(c_source)

    def audit_c11_source(self, c_source: str) -> tuple[bool, str]:
        blocked = ("system(", "popen(", "execve(", "execl(", "execvp(", "fork(", "remove(", "unlink(")
        for token in blocked:
            if token in c_source:
                return False, f"PSTAiGuard C11 : appel interdit détecté ({token})"
        return True, ""

    def compile_and_run(
        self, c_source: str, work_dir: str | Path | None = None, timeout: int = 10
    ) -> Dict[str, object]:
        gcc_ok = self.is_available()
        cleanup_ctx = None
        if work_dir is not None:
            out_dir = Path(work_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
        else:
            cleanup_ctx = tempfile.TemporaryDirectory(prefix="pst_c11_")
            out_dir = Path(cleanup_ctx.name)

        c_path = out_dir / "program.c"
        bin_path = out_dir / "program.out"
        allowed, reason = self.audit_c11_source(c_source)
        if not allowed:
            return {
                "ok": False,
                "gcc_available": gcc_ok,
                "returncode": 1,
                "stdout": "",
                "stderr": reason,
                "c_path": str(c_path),
                "bin_path": str(bin_path),
            }
        c_path.write_text(c_source, encoding="utf-8")

        if not gcc_ok:
            return {
                "ok": False,
                "gcc_available": False,
                "returncode": -1,
                "stdout": "",
                "stderr": f"{self.gcc_bin} introuvable dans PATH",
                "c_path": str(c_path),
                "bin_path": str(bin_path),
            }

        compile_cmd = [
            self.gcc_bin,
            f"-std={self.std}",
            "-Wall",
            "-Wextra",
            str(c_path),
            "-o",
            str(bin_path),
        ]
        proc_compile = subprocess.run(
            compile_cmd, capture_output=True, text=True, timeout=timeout
        )
        if proc_compile.returncode != 0:
            return {
                "ok": False,
                "gcc_available": True,
                "returncode": proc_compile.returncode,
                "stdout": proc_compile.stdout,
                "stderr": proc_compile.stderr,
                "c_path": str(c_path),
                "bin_path": str(bin_path),
            }

        if not Path(bin_path).exists():
            return {"ok": False, "gcc_available": True, "returncode": 1, "stdout": proc_compile.stdout, "stderr": f"Binaire absent après compilation: {bin_path} | gcc_stderr={proc_compile.stderr}", "c_path": str(c_path), "bin_path": str(bin_path)}
        proc_run = subprocess.run(
            [str(bin_path)], capture_output=True, text=True, timeout=timeout
        )
        result = {
            "ok": proc_run.returncode == 0,
            "gcc_available": True,
            "returncode": proc_run.returncode,
            "stdout": proc_run.stdout.strip(),
            "stderr": proc_run.stderr.strip(),
            "c_path": str(c_path),
            "bin_path": str(bin_path),
        }
        if cleanup_ctx is not None:
            cleanup_ctx.cleanup()
        return result
