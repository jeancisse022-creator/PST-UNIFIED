from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List


@dataclass
class BlockTrace:
    block: str
    status: str
    output: Any = None


@dataclass
class PSTCore:
    BLOCKS = ("EXPERIMENT", "OBSERVE", "INTERPRET", "VERIFY", "RESULT")
    symbols: Dict[str, Any] = field(default_factory=dict)
    traces: List[BlockTrace] = field(default_factory=list)

    def set_symbol(self, name: str, value: Any) -> None:
        self.symbols[name] = value

    def get_symbol(self, name: str, default: Any = None) -> Any:
        return self.symbols.get(name, default)

    def run_pipeline(
        self,
        handlers: Dict[str, Callable[["PSTCore", Dict[str, Any]], Any]] | None = None,
        context: Dict[str, Any] | None = None,
    ) -> List[BlockTrace]:
        handlers = handlers or {}
        ctx = dict(context or {})
        self.traces.clear()

        for block in self.BLOCKS:
            handler = handlers.get(block)
            if handler is None:
                self.traces.append(BlockTrace(block=block, status="skipped", output=None))
                continue
            result = handler(self, ctx)
            self.traces.append(BlockTrace(block=block, status="ok", output=result))
            ctx[block.lower()] = result
        return self.traces
