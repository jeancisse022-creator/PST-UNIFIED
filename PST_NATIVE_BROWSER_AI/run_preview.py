#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import json
import socket
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from engines.pst_browser_ai import PSTNativeBrowserAI, PREVIEW_HTML, STATE_JSON

PREVIEW_DIR = os.path.join(BASE_DIR, "workspace_preview")
CANDIDATE_PORTS = [8090, 8091, 8092, 8100, 8180, 8888, 9000, 9090, 0]


def resolve_pst_file(arg_path=None):
    candidates = []
    if arg_path:
        candidates.extend([
            arg_path,
            os.path.join(ROOT_DIR, arg_path),
            os.path.join(BASE_DIR, arg_path),
        ])
    candidates.extend([
        os.path.join(ROOT_DIR, "montreal_4d.pst"),
        os.path.join(BASE_DIR, "montreal_4d.pst"),
        os.path.join(BASE_DIR, "app_demo.pst"),
    ])
    for c in candidates:
        if c and os.path.isfile(c):
            return os.path.abspath(c)
    return None


def make_handler(ai_instance, target_pst_path):
    class LivePreviewHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=PREVIEW_DIR, **kwargs)

        def log_message(self, format, *args):
            pass

        def do_POST(self):
            if self.path == "/api/execute":
                try:
                    length = int(self.headers.get("Content-Length", 0))
                    raw = self.rfile.read(length).decode("utf-8")
                    payload = json.loads(raw)
                    code = payload.get("code", "")

                    if target_pst_path:
                        with open(target_pst_path, "w", encoding="utf-8") as f:
                            f.write(code)

                    res = ai_instance.parse_and_execute(code)
                    resp = json.dumps({
                        "ok": True,
                        "state": res.get("state", "UNKNOWN"),
                        "notifications": ai_instance.notifications,
                    }).encode("utf-8")

                    self.send_response(200)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Length", str(len(resp)))
                    self.end_headers()
                    self.wfile.write(resp)
                except Exception as exc:
                    err = json.dumps({"ok": False, "error": str(exc)}).encode("utf-8")
                    self.send_response(500)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Length", str(len(err)))
                    self.end_headers()
                    self.wfile.write(err)
            else:
                self.send_error(404, "Not Found")

    return LivePreviewHandler


def bind_first_free_port(host, handler_cls):
    for port in CANDIDATE_PORTS:
        if port == 0:
            srv = ThreadingHTTPServer((host, 0), handler_cls)
            return srv, srv.server_address[1]
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind((host, port))
            except OSError:
                continue
        try:
            srv = ThreadingHTTPServer((host, port), handler_cls)
            return srv, port
        except OSError:
            continue
    raise RuntimeError("Aucun port disponible pour le serveur d'aperçu.")


def main():
    arg_file = sys.argv[1] if len(sys.argv) > 1 else None
    pst_path = resolve_pst_file(arg_file)
    if not pst_path:
        print("❌ Aucun fichier .pst trouvé.")
        sys.exit(1)

    with open(pst_path, "r", encoding="utf-8") as f:
        pst_code = f.read()

    demo_path = os.path.join(BASE_DIR, "app_demo.pst")
    if os.path.abspath(pst_path) != os.path.abspath(demo_path):
        with open(demo_path, "w", encoding="utf-8") as df:
            df.write(pst_code)

    ai = PSTNativeBrowserAI()
    ai.start_autonomous_evolution_loop()

    print(f"📄 Fichier PST chargé : {pst_path}")
    result = ai.parse_and_execute(pst_code)
    print(f"📌 Résultat pipeline : {result.get('state')}")
    if hasattr(ai, "justice"):
        print(f"⚖️  Conflits arbitrés par PST JUSTICE AI : {len(ai.justice.resolved_conflicts)}")
    print(f"🌐 Fichier HTML d'aperçu généré : {PREVIEW_HTML}")
    print(f"📊 État temps réel : {STATE_JSON}")

    os.makedirs(PREVIEW_DIR, exist_ok=True)
    handler_cls = make_handler(ai, pst_path)
    server, port = bind_first_free_port("0.0.0.0", handler_cls)
    print(f"🚀 Aperçu réel actif sur http://localhost:{port}/index.html (Ctrl+C pour arrêter)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur d'aperçu.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
