#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ENGINE="$ROOT/PST_NATIVE_BROWSER_AI/engines/pst_universal_bridge.py"
DEMO="$ROOT/PST_NATIVE_BROWSER_AI/examples/PST_MANGA_QUEST_DEMO.pst"
if [[ ! -f "$ENGINE" ]]; then echo "Moteur introuvable : $ENGINE" >&2; exit 2; fi
if [[ $# -gt 0 && -f "$1" ]]; then
  PST_FILE="$(cd -- "$(dirname -- "$1")" && pwd)/$(basename -- "$1")"
  shift
else
  PST_FILE="$DEMO"
fi
if [[ ! -f "$PST_FILE" ]]; then echo "Fichier .pst introuvable : $PST_FILE" >&2; exit 2; fi
cd "$ROOT"
PYTHON_BIN="${PYTHON:-python3}"
exec "$PYTHON_BIN" "$ENGINE" --file "$PST_FILE" --serve --watch --open-game "$@"
