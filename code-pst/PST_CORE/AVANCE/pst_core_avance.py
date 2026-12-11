from __future__ import annotations

from typing import Any, Dict, List
from PST_CORE.MODERNE.pst_core_moderne import PSTCoreModerne
from PST_PLATFORM_CONNECT.c11_compiler import PSTC11Compiler


class PSTCoreAvance(PSTCoreModerne):
    mode = "avance"

    def run_c11_step(
        self,
        body_c: str,
        includes: List[str] | None = None,
        compiler: PSTC11Compiler | None = None,
    ) -> Dict[str, Any]:
        c11 = compiler or PSTC11Compiler()
        source = c11.render_main(body_c=body_c, includes=includes)
        return c11.compile_and_run(source)

    def snapshot(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "symbols": dict(self.symbols),
            "traces": [(t.block, t.status, t.output) for t in self.traces],
        }
