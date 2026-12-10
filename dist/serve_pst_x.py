#!/usr/bin/env python3
import functools
import http.server
import socket
import socketserver
import sys
from pathlib import Path

DIST_DIR = Path("/public/PST-UNIFIED/dist").resolve()
ARCHIVE_NAME = "pst-x-unified-2.0.tar.gz"


def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


class PSTDownloadHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        if self.path.endswith(ARCHIVE_NAME):
            self.send_header("Content-Disposition", f'attachment; filename="{ARCHIVE_NAME}"')
            self.send_header("Content-Type", "application/gzip")
        super().end_headers()


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    archive_path = DIST_DIR / ARCHIVE_NAME
    if not archive_path.exists():
        raise SystemExit(f"Archive introuvable : {archive_path}")

    handler = functools.partial(PSTDownloadHandler, directory=str(DIST_DIR))
    with socketserver.TCPServer(("0.0.0.0", port), handler) as httpd:
        ip = get_local_ip()
        print("=== SERVEUR DE TÉLÉCHARGEMENT PST / X (2.0) ===")
        print(f"Téléchargement direct : http://{ip}:{port}/{ARCHIVE_NAME}")
        print(f"Boucle locale         : http://127.0.0.1:{port}/{ARCHIVE_NAME}")
        print("Arrêt : Ctrl+C")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServeur arrêté.")


if __name__ == "__main__":
    main()
