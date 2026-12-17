import re
import sys
from pathlib import Path

def parse_and_run_pst(file_path):
    code = Path(file_path).read_text(encoding="utf-8")
    # Nettoyage des commentaires /* ... */
    clean_code = re.sub(r"/\*.*?\*/", "", code, flags=re.DOTALL)

    # Extraction des 5 blocs fondamentaux
    blocks = dict(re.findall(r"\b(EXPERIMENT|OBSERVE|INTERPRET|VERIFY|RESULT)\s*\[(.*?)\]", clean_code, flags=re.DOTALL))
    
    env = {"Pst": []}
    validations = []

    for block_name in ["EXPERIMENT", "OBSERVE", "INTERPRET", "VERIFY", "RESULT"]:
        content = blocks.get(block_name, "")
        for line in [l.strip() for l in content.splitlines() if l.strip()]:
            if "=" in line and not any(op in line for op in ["==", ">=", "<=", "!="]):
                k, v = [x.strip() for x in line.split("=", 1)]
                val = v.strip('"') if v.startswith('"') else int(v) if v.isdigit() else v
                if k == "Pst":
                    env["Pst"].append(val)
                else:
                    env[k] = val
            elif ">" in line or "<" in line:
                ok = eval(line, {}, env)
                validations.append((block_name, line, ok))

    print("\n=== EXÉCUTION PST UNIFIÉ 2.0 ===")
    print(f"Projet : {env.get('nm')} ({env.get('obj')} - {env.get('vs')})")
    for blk, cond, ok in validations:
        print(f"[{blk}] Condition '{cond}' -> {'VALIDÉE' if ok else 'ÉCHEC'}")
    print("\n--- RÉSULTAT (RESULT) ---")
    for msg in env["Pst"]:
        print(f"> {msg}")

    # Génération de l'aperçu web HTML si obj == "site web professionnel"
    if all(v[2] for v in validations):
        bg = "#0a192f" if env.get("wlp-cl") == "night-blue" else "#111"
        accent = "#00ffff" if env.get("tt-ling-embc-cl") == "cyan" else "#fff"
        html = f"""<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"><title>{env.get('Tx')}</title>
<style>
body {{ background: {bg}; color: {env.get('luxiwlp', 'white')}; font-family: sans-serif; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100vh; margin: 0; text-align: center; }}
h1 {{ color: {accent}; font-size: 2.5rem; letter-spacing: 2px; border-bottom: 2px solid {accent}; padding-bottom: 10px; }}
p {{ font-size: 1.2rem; opacity: 0.9; margin: 8px 0; }}
.badge {{ margin-top: 20px; padding: 6px 14px; border: 1px solid {accent}; color: {accent}; border-radius: 20px; font-size: 0.85rem; }}
</style></head>
<body>
<h1>{env.get('Tx')}</h1>
{''.join(f'<p>{m}</p>' for m in env['Pst'])}
<div class="badge">Mode: {env.get('md')} | Qualité: {env.get('Ql')} | Capacité: {env.get('capa')}</div>
</body></html>"""
        Path("apercu_eragenx.html").write_text(html, encoding="utf-8")
        print("\n[APERÇU GÉNÉRÉ] Fichier 'apercu_eragenx.html' créé avec succès !")

if __name__ == "__main__":
    parse_and_run_pst(sys.argv[1] if len(sys.argv) > 1 else "eragenx.pst")

def main():
    import sys
    parse_and_run_pst(sys.argv[1] if len(sys.argv) > 1 else "eragenx.pst")
