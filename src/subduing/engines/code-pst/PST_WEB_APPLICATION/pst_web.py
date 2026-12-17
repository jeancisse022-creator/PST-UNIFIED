from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class PSTWebApp:
    framework: str = "pst_web"
    routes: Dict[str, str] = field(default_factory=dict)

    def add_route(self, path: str, handler_name: str) -> Dict[str, str]:
        self.routes[path] = handler_name
        return dict(self.routes)
