import unittest
import PST_GLOBAL_TERMINAL.main as pst_main

class TestPSTUnifie(unittest.TestCase):
    def test_moteur_charge(self):
        self.assertTrue(hasattr(pst_main, "main"), "La fonction principale main doit exister")

if __name__ == "__main__":
    unittest.main()
