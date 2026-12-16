#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import json
import socket
import time
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

try:
    from engines.pst_browser_ai import PSTNativeBrowserAI, PREVIEW_HTML
except Exception:
    PSTNativeBrowserAI = None
    PREVIEW_HTML = os.path.join(BASE_DIR, "workspace_preview", "index.html")

PREVIEW_DIR = os.path.join(BASE_DIR, "workspace_preview")
CANDIDATE_PORTS = [8080, 8090, 8091, 8092, 8100, 8180, 8888, 9000, 0]

AI_INSTANCE = None
TARGET_PST_FILE = os.path.join(ROOT_DIR, "montreal_4d.pst")
LAST_MTIME = 0


def resolve_target_pst():
    candidates = [
        os.path.join(ROOT_DIR, "montreal_4d.pst"),
        os.path.join(BASE_DIR, "montreal_4d.pst"),
        os.path.join(BASE_DIR, "app_demo.pst"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return os.path.abspath(path)
    return os.path.abspath(candidates[0])


def generate_fallback_preview(pst_code, state="READY"):
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    safe_code = (
        pst_code.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>PST Serveur Aperçu - ERAGENX MONTRÉAL 4D</title>
<style>
  body {{ margin:0; font-family:system-ui,sans-serif; background:#061121; color:#e6f7ff; padding:20px; }}
  .box {{ max-width:1000px; margin:0 auto; background:#0b1d36; border:1px solid #00e5ff; border-radius:12px; padding:20px; }}
  textarea {{ width:100%; min-height:260px; background:#030b14; color:#80f8ff; border:1px solid #1e4976; border-radius:8px; padding:12px; font-family:monospace; box-sizing:border-box; }}
  button {{ margin-top:12px; background:#00e5ff; color:#021019; border:none; padding:10px 18px; border-radius:8px; font-weight:bold; cursor:pointer; }}
</style>
</head>
<body>
<div class="box">
  <h2>Serveur PST / X — Aperçu ({state})</h2>
  <textarea id="editor">{safe_code}</textarea>
  <button onclick="sendCode()">Exécuter sur le serveur</button>
  <p id="msg"></p>
</div>
<script>
async function sendCode() {{
  const code = document.getElementById('editor').value;
  const r = await fetch('/api/execute', {{
    method: 'POST',
    headers: {{ 'Content-Type': 'application/json' }},
    body: JSON.stringify({{ code }})
  }});
  const d = await r.json();
  document.getElementById('msg').textContent = d.ok ? ('État : ' + d.state) : ('Erreur : ' + d.error);
}}
</script>
</body>
</html>"""
    with open(PREVIEW_HTML, "w", encoding="utf-8") as f:
        f.write(html)


def execute_pst_source(pst_code):
    if AI_INSTANCE is not None:
        res = AI_INSTANCE.parse_and_execute(pst_code)
        return res.get("state", "VERIFIED-EXECUTABLE"), AI_INSTANCE.notifications
    generate_fallback_preview(pst_code, state="SERVER-ACTIVE-FALLBACK")
    return "SERVER-ACTIVE-FALLBACK", []


class PSTServerHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PREVIEW_DIR, **kwargs)

    def log_message(self, format, *args):
        pass

    def do_POST(self):
        global LAST_MTIME
        if self.path == "/api/execute":
            try:
                length = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(length).decode("utf-8")
                payload = json.loads(raw)
                code = payload.get("code", "")

                os.makedirs(os.path.dirname(TARGET_PST_FILE), exist_ok=True)
                with open(TARGET_PST_FILE, "w", encoding="utf-8") as f:
                    f.write(code)
                LAST_MTIME = os.path.getmtime(TARGET_PST_FILE)

                state, notifications = execute_pst_source(code)
                body = json.dumps({
                    "ok": True,
                    "state": state,
                    "notifications": notifications,
                }).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except Exception as exc:
                err = json.dumps({"ok": False, "error": str(exc)}).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(err)))
                self.end_headers()
                self.wfile.write(err)
        else:
            self.send_error(404, "Endpoint inconnu")


def bind_first_free_port(host="0.0.0.0"):
    for port in CANDIDATE_PORTS:
        if port == 0:
            srv = ThreadingHTTPServer((host, 0), PSTServerHandler)
            return srv, srv.server_address[1]
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind((host, port))
            except OSError:
                continue
        try:
            srv = ThreadingHTTPServer((host, port), PSTServerHandler)
            return srv, port
        except OSError:
            continue
    raise RuntimeError("Aucun port disponible.")


def watch_file():
    global LAST_MTIME
    while True:
        if os.path.isfile(TARGET_PST_FILE):
            mtime = os.path.getmtime(TARGET_PST_FILE)
            if mtime != LAST_MTIME:
                LAST_MTIME = mtime
                with open(TARGET_PST_FILE, "r", encoding="utf-8") as f:
                    execute_pst_source(f.read())
        time.sleep(1)


def main():
    global AI_INSTANCE, TARGET_PST_FILE, LAST_MTIME
    TARGET_PST_FILE = resolve_target_pst()

    if PSTNativeBrowserAI is not None:
        AI_INSTANCE = PSTNativeBrowserAI()
        if hasattr(AI_INSTANCE, "start_autonomous_evolution_loop"):
            AI_INSTANCE.start_autonomous_evolution_loop()

    if os.path.isfile(TARGET_PST_FILE):
        LAST_MTIME = os.path.getmtime(TARGET_PST_FILE)
        with open(TARGET_PST_FILE, "r", encoding="utf-8") as f:
            state, _ = execute_pst_source(f.read())
        print(f"📄 Chargé : {TARGET_PST_FILE} -> État : {state}")
    else:
        generate_fallback_preview("", state="WAITING-PST")

    threading.Thread(target=watch_file, daemon=True).start()
    server, port = bind_first_free_port("0.0.0.0")
    print(f"🚀 Serveur actif sur http://localhost:{port}/index.html")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Serveur arrêté.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
