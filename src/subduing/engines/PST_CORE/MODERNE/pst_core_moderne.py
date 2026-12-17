from __future__ import annotations

from PST_CORE.pst_core import PSTCore


class PSTCoreModerne(PSTCore):
    mode = "moderne"

    def validate_blocks(self) -> bool:
        expected = list(self.BLOCKS)
        actual = [t.block for t in self.traces if t.status == "ok"]
        return actual == expected
