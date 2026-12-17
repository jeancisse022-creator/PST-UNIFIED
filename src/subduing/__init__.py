__version__ = "1.0.4"

from pathlib import Path
from . import pst_core
from . import pst_bridge
from . import pst_universal_bridge
from . import run_pst

def get_preset(filename="eragenx.pst"):
    """Retourne le chemin absolu d'un fichier .pst embarqué dans subduing."""
    base = Path(__file__).parent
    if (base / "presets" / filename).exists():
        return str(base / "presets" / filename)
    return str(base / filename)

__all__ = [
    "pst_core",
    "pst_bridge",
    "pst_universal_bridge",
    "run_pst",
    "get_preset",
]
