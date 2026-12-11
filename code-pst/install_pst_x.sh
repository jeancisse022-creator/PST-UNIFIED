#!/usr/bin/env sh
set -eu
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
TARGET_DIR="${1:-$HOME/.local/share/pst-x-unified}"
BIN_DIR="${2:-$HOME/.local/bin}"
mkdir -p "$TARGET_DIR" "$BIN_DIR"
cp -R "$SCRIPT_DIR/." "$TARGET_DIR/"
cat > "$BIN_DIR/pst-x" <<EOF_BIN
#!/usr/bin/env sh
export PYTHONPATH="$TARGET_DIR\${PYTHONPATH:+:\$PYTHONPATH}"
exec python3 "$TARGET_DIR/PST_GLOBAL_TERMINAL/main.py" "\$@"
EOF_BIN
chmod +x "$BIN_DIR/pst-x"
echo "PST / X (Édition Unifiée 2.0) installé dans : $TARGET_DIR"
echo "Commande disponible : $BIN_DIR/pst-x"
