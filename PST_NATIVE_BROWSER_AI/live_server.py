#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import json
import socket
import time
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from engines.pst_browser_ai import PSTNativeBrowserAI, BASE_DIR

PST_FILE = os.path.join(BASE_DIR, "app_demo.pst")
PREVIEW_DIR = os.path.join(BASE_DIR, "workspace_preview")
CANDIDATE_PORTS = [8090, 8091, 8092, 8100, 8180, 8888, 9000, 9090, 9100, 0]

AI_INSTANCE = None
LAST_MTIME = 0


class PSTWorkspaceHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PREVIEW_DIR, **kwargs)

    def log_message(self, format, *args):
        pass

    def do_POST(self):
        global LAST_MTIME
        if self.path == "/api/execute":
            try:
                length = int(self.headers.get("Content-Length", 0))
                raw_body = self.rfile.read(length).decode("utf-8")
                payload = json.loads(raw_body)
                pst_code = payload.get("code", "")

                with open(PST_FILE, "w", encoding="utf-8") as pf:
                    pf.write(pst_code)
                LAST_MTIME = os.path.getmtime(PST_FILE)

                result = AI_INSTANCE.parse_and_execute(pst_code)
                response = json.dumps({
                    "ok": True,
                    "state": result.get("state", "UNKNOWN"),
                    "notifications": AI_INSTANCE.notifications
                }).encode("utf-8")

                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(response)))
                self.end_headers()
                self.wfile.write(response)
            except Exception as exc:
                err_resp = json.dumps({"ok": False, "error": str(exc)}).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(err_resp)))
                self.end_headers()
                self.wfile.write(err_resp)
        else:
            self.send_error(404, "Endpoint inconnu")


def is_port_free(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((host, port))
            return True
        except OSError:
            return False


def start_best_server(host="0.0.0.0"):
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    for port in CANDIDATE_PORTS:
        if port == 0:
            server = ThreadingHTTPServer((host, 0), PSTWorkspaceHandler)
            actual_port = server.server_address[1]
            print(f"⚠️  Bascule automatique sur le port dynamique {actual_port}")
            return server, actual_port
        if is_port_free(host, port):
            try:
                server = ThreadingHTTPServer((host, port), PSTWorkspaceHandler)
                print(f"✅ Port {port} disponible : serveur connecté sur http://localhost:{port}")
                return server, port
            except OSError:
                pass
        print(f"⛔ Port {port} indisponible, essai du port suivant...")
    raise RuntimeError("Aucun port disponible.")


def watch_pst_file(ai):
    global LAST_MTIME
    while True:
        if os.path.exists(PST_FILE):
            mtime = os.path.getmtime(PST_FILE)
            if mtime != LAST_MTIME:
                LAST_MTIME = mtime
                print(f"\n🔄 Synchronisation automatique depuis {PST_FILE}...")
                with open(PST_FILE, "r", encoding="utf-8") as f:
                    ai.parse_and_execute(f.read())
        time.sleep(1)


if __name__ == "__main__":
    AI_INSTANCE = PSTNativeBrowserAI()
    AI_INSTANCE.start_autonomous_evolution_loop()

    watcher = threading.Thread(target=watch_pst_file, args=(AI_INSTANCE,), daemon=True)
    watcher.start()

    server, active_port = start_best_server("0.0.0.0")
    print(f"🚀 Workspace PST Natif + Éditeur Live actifs sur le port {active_port}")
    try:
        server.serve_forever()
    finally:
        server.server_close()
