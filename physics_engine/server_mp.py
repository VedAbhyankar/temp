"""Multi-worker HTTP workbench wrapper (`--workers N`) isolating A0.49 state in child processes.

Lives in `physics_engine/` so `simulation/` remains strictly single-threaded (A0.49).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from simulation.api import server as base_server


def _dispatch_worker(method: str, path: str, body: bytes) -> tuple[int, str, bytes]:
    return base_server.dispatch_request(method, path, body)


def serve_multiprocess(host: str = "127.0.0.1", port: int = 8765, workers: int = 4) -> None:
    """Serve the local workbench using a process pool of isolated single-threaded workers."""
    pool = ProcessPoolExecutor(max_workers=max(1, int(workers)))

    class _MPHandler(BaseHTTPRequestHandler):
        def _send(self, status: int, ctype: str, payload: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self) -> None:  # noqa: N802
            status, ctype, payload = pool.submit(_dispatch_worker, "GET", self.path, b"").result(timeout=60)
            self._send(status, ctype, payload)

        def do_POST(self) -> None:  # noqa: N802
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._send(400, "application/json", json.dumps({"ok": False, "error": "invalid Content-Length"}).encode())
                return
            if length < 0 or length > base_server.MAX_BODY_BYTES:
                self._send(413, "application/json", json.dumps({"ok": False, "error": "body too large"}).encode())
                return
            body = self.rfile.read(length) if length > 0 else b""
            status, ctype, payload = pool.submit(_dispatch_worker, "POST", self.path, body).result(timeout=120)
            self._send(status, ctype, payload)

    httpd = ThreadingHTTPServer((host, int(port)), _MPHandler)
    try:
        httpd.serve_forever()
    finally:
        httpd.server_close()
        pool.shutdown(wait=False)
