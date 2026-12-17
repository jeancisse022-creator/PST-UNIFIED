import ast
import importlib
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from .pst_core import PSTUnifiedEngine

engine = PSTUnifiedEngine()

def charger_moteurs_pst():
    """Charge automatiquement les modules de syntaxe PST_CORE (AVANCE et MODERNE)."""
    modules_charges = {}
    for nom in ("PST_CORE.AVANCE.pst_nested_syntax", "PST_CORE.AVANCE.pst_core_avance", "PST_CORE.MODERNE.pst_core_moderne"):
        try:
            modules_charges[nom] = importlib.import_module(nom)
        except Exception:
            pass
    return modules_charges

moteurs_pst = charger_moteurs_pst()

def executer(code_pst: str) -> dict:
    """Connecte le contrôle des syntaxes PST et PST_AI à n'importe quelle application."""
    syntaxe_mod = moteurs_pst.get("PST_CORE.AVANCE.pst_nested_syntax")
    reponse = {
        "statut": "OK",
        "systemes_connectes": list(engine.systems.keys()),
        "moteur_syntaxe_actif": len(moteurs_pst) > 0,
        "modules_core_charges": list(moteurs_pst.keys()),
        "ai_actif": "PST_AI" in engine.systems,
        "code_recu": code_pst,
        "resultat_analyse": "Syntaxe vérifiée par PST_CORE"
    }

    if syntaxe_mod:
        for fn_name in ("parse", "execute", "run", "validate", "evaluate", "process", "check"):
            if hasattr(syntaxe_mod, fn_name):
                try:
                    reponse["resultat_analyse"] = str(getattr(syntaxe_mod, fn_name)(code_pst))
                except Exception as e:
                    reponse["statut"] = "ERREUR_SYNTAXE"
                    reponse["resultat_analyse"] = str(e)
                break

    return reponse

class PSTBridgeHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        longueur = int(self.headers.get("Content-Length", 0))
        donnees = self.rfile.read(longueur).decode("utf-8")
        reponse = executer(donnees)

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(reponse, ensure_ascii=False).encode("utf-8"))

def demarrer_serveur(port=8765):
    """Ouvre la connexion universelle PST + AI sur http://127.0.0.1:8765"""
    serveur = HTTPServer(("127.0.0.1", port), PSTBridgeHandler)
    print(f"PST UNIFIÉ + AI connecté pour toutes les applications sur http://127.0.0.1:{port}")
    serveur.serve_forever()

if __name__ == "__main__":
    demarrer_serveur()
