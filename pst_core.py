import importlib
from pathlib import Path

class PSTUnifiedEngine:
    def __init__(self):
        self.systems = {}
        self.connect_all_systems()

    def connect_all_systems(self):
        base_dir = Path(__file__).resolve().parent
        for item in base_dir.iterdir():
            if item.is_dir() and (item / "__init__.py").exists() and not item.name.startswith((".", "build", "dist", "tests")):
                try:
                    module = importlib.import_module(item.name)
                    self.systems[item.name] = module
                except Exception:
                    pass

    def run(self):
        print(f"PST UNIFIÉ actif — Systèmes connectés : {', '.join(self.systems.keys())}")
        if "PST_GLOBAL_TERMINAL" in self.systems:
            from PST_GLOBAL_TERMINAL.main import main
            main()

def start():
    engine = PSTUnifiedEngine()
    engine.run()

if __name__ == "__main__":
    start()
