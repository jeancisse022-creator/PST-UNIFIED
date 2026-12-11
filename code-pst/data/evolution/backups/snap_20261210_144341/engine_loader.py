from __future__ import annotations

import importlib
from pathlib import Path
from typing import Dict, List


ENGINE_ROOTS: List[str] = [
    "PST_CORE",
    "PST_GEO",
    "PST_DESIGN",
    "PST_ANIMATION",
    "PST_CINEMATIC",
    "PST_GAME",
    "PST_WEB_APPLICATION",
    "PST_PLATFORM_CONNECT",
    "PST_AI",
    "PST_UCCE",
    "PST_JUSTICE_AI",
]


def discover_modules(base_dir: str | Path = ".") -> List[str]:
    base = Path(base_dir)
    found: List[str] = []
    for root in ENGINE_ROOTS:
        root_path = base / root
        if not root_path.exists():
            continue
        for py_file in sorted(root_path.rglob("*.py")):
            if py_file.name == "__init__.py" or "__pycache__" in py_file.parts:
                continue
            mod_name = ".".join(py_file.relative_to(base).with_suffix("").parts)
            found.append(mod_name)
    return found


def load_all_modules(base_dir: str | Path = ".") -> Dict[str, object]:
    loaded: Dict[str, object] = {}
    for mod_name in discover_modules(base_dir):
        loaded[mod_name] = importlib.import_module(mod_name)
    return loaded


def load_engines() -> List[str]:
    return ENGINE_ROOTS
