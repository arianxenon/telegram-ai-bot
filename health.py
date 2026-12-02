"""Tiny HTTP server so free hosts (Render, etc.) keep the service alive.

Hosts that expose a web port require the app to bind to $PORT and answer
requests. A keep-alive pinger can then hit this endpoint every few minutes.
"""

from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 (stdlib naming)
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"OK - bot is alive")

    def log_message(self, *args) -> None:
        pass  # keep logs clean


def start_health_server(port: int) -> HTTPServer:
    server = HTTPServer(("0.0.0.0", port), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server
