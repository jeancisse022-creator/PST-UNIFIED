import unittest
from pst_core import PSTUnifiedEngine

class TestPSTUnifiedEngine(unittest.TestCase):
    def setUp(self):
        self.engine = PSTUnifiedEngine()

    def test_engine_initialization(self):
        self.assertIsInstance(self.engine.systems, dict)
        self.assertGreater(len(self.engine.systems), 0, "Aucun système PST n'a été chargé.")

    def test_core_systems_present(self):
        expected = ["PST_CORE", "PST_GLOBAL_TERMINAL", "DICTIONNAIRE_UNIFIE"]
        for name in expected:
            self.assertIn(name, self.engine.systems, f"Module critique manquant : {name}")

if __name__ == "__main__":
    unittest.main()
