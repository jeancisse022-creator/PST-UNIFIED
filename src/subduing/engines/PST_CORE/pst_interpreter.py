import re
import sys
from pathlib import Path

def parse_value(raw: str):
    raw = raw.strip().rstrip(",")
    if raw.startswith('"') and raw.endswith('"'):
        return raw[1:-1]
    if re.fullmatch(r"\d+(\.\d+)?prc", raw):
        return float(raw[:-3])
    if re.fullmatch(r"\d+(\.\d+)?snd", raw):
        return float(raw[:-3])
    if raw.isdigit():
        return int(raw)
    return raw

class PSTInterpreter:
    def __init__(self):
        self.vars = {"capa": 100}
        self.imb_blocks = {}
        self.outputs = []
        self.checks = []

    def execute_file(self, path: str):
        text = Path(path).read_text(encoding="utf-8")
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
        sections = dict(re.findall(r"\b(EXPERIMENT|OBSERVE|INTERPRET|VERIFY|RESULT)\s*\[(.*?)\]", text, flags=re.DOTALL))

        for sec_name in ["EXPERIMENT", "OBSERVE", "INTERPRET", "VERIFY", "RESULT"]:
            body = sections.get(sec_name, "")
            # Extraction des blocs imbriqués imb = "type" id = "nom"{ ... }
            def extract_imb(match):
                imb_type, imb_id, inner = match.group(1), match.group(2), match.group(3)
                props = {}
                for line in inner.splitlines():
                    line = line.strip().rstrip(",")
                    if ":" in line:
                        k, v = [x.strip() for x in line.split(":", 1)]
                        val = parse_value(v)
                        props[k] = val
                        self.vars[k] = val
                self.imb_blocks[f"{imb_type}:{imb_id}"] = props
                return ""

            remainder = re.sub(r'imb\s*=\s*"([^"]+)"\s*id\s*=\s*"([^"]+)"\s*\{(.*?)\}', extract_imb, body, flags=re.DOTALL)

            for line in [l.strip() for l in remainder.splitlines() if l.strip()]:
                if sec_name == "VERIFY":
                    expr = re.sub(r"(\d+(?:\.\d+)?)(?:prc|snd)", r"\1", line)
                    for k in sorted(self.vars.keys(), key=len, reverse=True):
                        if "-" in k and k in expr:
                            safe_k = k.replace("-", "_")
                            expr = expr.replace(k, safe_k)
                    safe_env = {k.replace("-", "_"): v for k, v in self.vars.items() if isinstance(v, (int, float))}
                    ok = bool(eval(expr, {"__builtins__": {}}, safe_env))
                    self.checks.append((line, ok))
                elif "=" in line:
                    k, v = [x.strip() for x in line.split("=", 1)]
                    val = parse_value(v)
                    if k == "Pst":
                        self.outputs.append(val)
                    else:
                        self.vars[k] = val

        self.render_terminal()

    def render_terminal(self):
        C = "\033[96m"
        B = "\033[44;97m"
        G = "\033[92m"
        R = "\033[91m"
        W = "\033[97m"
        E = "\033[0m"

        print(f"\n{B}  ★ {self.vars.get('nm', 'PST APP')} | {self.vars.get('obj', '')} ({self.vars.get('Ql', '')}) ★  {E}")
        print(f"{C}{'─' * 56}{E}")
        print(f"{W}Entités 3D & Systèmes chargés ({len(self.imb_blocks)}) :{E}")
        for key, props in self.imb_blocks.items():
            print(f"  {C}◆ {key}{E} -> {len(props)} attributs actifs")

        print(f"\n{W}Vérifications (VERIFY) :{E}")
        for cond, ok in self.checks:
            status = f"{G}[OK]{E}" if ok else f"{R}[ÉCHEC]{E}"
            print(f"  {status} {cond}")

        print(f"\n{C}{'═' * 56}{E}")
        for msg in self.outputs:
            print(f"  {C}▶{E} {W}{msg}{E}")
        print(f"{C}{'═' * 56}{E}\n")

if __name__ == "__main__":
    interpreter = PSTInterpreter()
    interpreter.execute_file(sys.argv[1] if len(sys.argv) > 1 else "eragenx_3d.pst")
