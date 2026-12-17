#!/bin/bash
python3 -c '
import re
from pathlib import Path
p = Path("pyproject.toml")
t = p.read_text()
m = re.search(r"version = \"(\d+)\.(\d+)\.(\d+)\"", t)
v = f"{m.group(1)}.{m.group(2)}.{int(m.group(3))+1}"
p.write_text(re.sub(r"version = \"\d+\.\d+\.\d+\"", f"version = \"{v}\"", t, count=1))
print(f"🚀 Nouvelle version prête : {v}")
'
git add .
git commit -m "Mise à jour en chaîne SUBDUING"
git push origin main
