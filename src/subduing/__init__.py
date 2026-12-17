__version__ = "1.0.5"

from pathlib import Path
from . import pst_core
from . import pst_bridge
from . import pst_universal_bridge
from . import run_pst

BASE_DIR = Path(__file__).parent
ENGINES_DIR = BASE_DIR / "engines"
PRESETS_DIR = BASE_DIR / "presets"
DATA_DIR = BASE_DIR / "data"

def get_preset(filename="eragenx.pst"):
    """Retourne le chemin d'un monde .pst embarqué (ex: gta_5d_2026.pst)."""
    return str(PRESETS_DIR / filename)

def get_data(filename="PST_SYNTAXES_INTEGRALES.json"):
    """Retourne le chemin d'un registre JSON ou moteur JS embarqué."""
    return str(DATA_DIR / filename)

def list_engines():
    """Liste tous les moteurs PST et AI embarqués dans SUBDUING."""
    return [d.name for d in ENGINES_DIR.iterdir() if d.is_dir() and not d.name.startswith("__")]

__all__ = [
    "pst_core",
    "pst_bridge",
    "pst_universal_bridge",
    "run_pst",
    "get_preset",
    "get_data",
    "list_engines",
    "ENGINES_DIR",
    "PRESETS_DIR",
    "DATA_DIR",
]
