import unittest
import pst_bridge

class TestPSTUnifie(unittest.TestCase):
    def test_connexion_complete(self):
        res = pst_bridge.executer("TEST PST")
        self.assertEqual(res["statut"], "OK")
        self.assertTrue(res["moteur_syntaxe_actif"])
        self.assertTrue(res["ai_actif"])

if __name__ == "__main__":
    unittest.main()
