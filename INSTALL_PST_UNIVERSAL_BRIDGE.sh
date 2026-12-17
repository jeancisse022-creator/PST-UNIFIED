#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
TARGET_ROOT="${PST_ROOT:-${1:-$PWD}}"
TARGET_ROOT="$(mkdir -p "$TARGET_ROOT" && cd "$TARGET_ROOT" && pwd)"
if [[ "$TARGET_ROOT" == "$SCRIPT_DIR" ]]; then
  echo "ERREUR : le dossier du pack ne doit pas être le dossier du projet PST." >&2
  echo "Usage : bash '$SCRIPT_DIR/INSTALL_PST_UNIVERSAL_BRIDGE.sh' /chemin/vers/projet-PST" >&2
  exit 2
fi
if [[ ! -f "$TARGET_ROOT/pst.py" && ! -f "$TARGET_ROOT/PST_Registre_Syntaxes_v0_2.json" && ! -d "$TARGET_ROOT/PST_NATIVE_BROWSER_AI" ]]; then
  echo "AVERTISSEMENT : aucun pst.py / registre PST repéré à la racine cible." >&2
  echo "Le Bridge sera installé dans ce dossier, mais vérifie bien le chemin cible." >&2
fi
STAMP="$(date +%Y%m%d_%H%M%S)"
BACKUP="$TARGET_ROOT/.pst_backups/bridge_3.3.0_$STAMP"
mkdir -p "$TARGET_ROOT/PST_NATIVE_BROWSER_AI/engines" "$TARGET_ROOT/PST_NATIVE_BROWSER_AI/examples" "$TARGET_ROOT/PST_NATIVE_BROWSER_AI/game"
copy_one(){
  local src="$1" dst="$2" rel="$3"
  if [[ ! -f "$src" ]]; then echo "Fichier du pack manquant : $src" >&2; exit 3; fi
  if [[ -e "$dst" ]]; then
    mkdir -p "$BACKUP/$(dirname "$rel")"
    cp -p "$dst" "$BACKUP/$rel"
  fi
  mkdir -p "$(dirname "$dst")"
  cp "$src" "$dst"
}
copy_one "$SCRIPT_DIR/PST_NATIVE_BROWSER_AI/engines/pst_universal_bridge.py" "$TARGET_ROOT/PST_NATIVE_BROWSER_AI/engines/pst_universal_bridge.py" "PST_NATIVE_BROWSER_AI/engines/pst_universal_bridge.py"
copy_one "$SCRIPT_DIR/PST_NATIVE_BROWSER_AI/engines/pst_universal_world.js" "$TARGET_ROOT/PST_NATIVE_BROWSER_AI/engines/pst_universal_world.js" "PST_NATIVE_BROWSER_AI/engines/pst_universal_world.js"
copy_one "$SCRIPT_DIR/PST_NATIVE_BROWSER_AI/game/pst_manga_quest.html" "$TARGET_ROOT/PST_NATIVE_BROWSER_AI/game/pst_manga_quest.html" "PST_NATIVE_BROWSER_AI/game/pst_manga_quest.html"
copy_one "$SCRIPT_DIR/PST_NATIVE_BROWSER_AI/game/pst_manga_quest.js" "$TARGET_ROOT/PST_NATIVE_BROWSER_AI/game/pst_manga_quest.js" "PST_NATIVE_BROWSER_AI/game/pst_manga_quest.js"
copy_one "$SCRIPT_DIR/PST_NATIVE_BROWSER_AI/examples/PST_DEMO_CARTOON.pst" "$TARGET_ROOT/PST_NATIVE_BROWSER_AI/examples/PST_DEMO_CARTOON.pst" "PST_NATIVE_BROWSER_AI/examples/PST_DEMO_CARTOON.pst"
copy_one "$SCRIPT_DIR/PST_NATIVE_BROWSER_AI/examples/PST_MANGA_QUEST_DEMO.pst" "$TARGET_ROOT/PST_NATIVE_BROWSER_AI/examples/PST_MANGA_QUEST_DEMO.pst" "PST_NATIVE_BROWSER_AI/examples/PST_MANGA_QUEST_DEMO.pst"
copy_one "$SCRIPT_DIR/LANCER_PST_UNIVERSAL_BRIDGE.sh" "$TARGET_ROOT/LANCER_PST_UNIVERSAL_BRIDGE.sh" "LANCER_PST_UNIVERSAL_BRIDGE.sh"
chmod +x "$TARGET_ROOT/LANCER_PST_UNIVERSAL_BRIDGE.sh"
echo
printf 'PST Universal Bridge 3.3.0 + Manga Quest installé dans : %s\n' "$TARGET_ROOT"
printf 'Sauvegardes des fichiers remplacés : %s\n' "$BACKUP"
echo "Fichiers du Bridge installés :"
echo "  - PST_NATIVE_BROWSER_AI/engines/pst_universal_bridge.py"
echo "  - PST_NATIVE_BROWSER_AI/engines/pst_universal_world.js"
echo "  - PST_NATIVE_BROWSER_AI/game/pst_manga_quest.html"
echo "  - PST_NATIVE_BROWSER_AI/game/pst_manga_quest.js"
echo "  - PST_NATIVE_BROWSER_AI/examples/PST_MANGA_QUEST_DEMO.pst"
echo "  - LANCER_PST_UNIVERSAL_BRIDGE.sh"
echo "Aucun pst.py, moteur CORE/GEO/CSE/CONNECT/AI/DEFENSE ou outil de mise à jour externe n'est remplacé."
