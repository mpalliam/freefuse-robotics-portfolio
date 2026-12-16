"""Minimal local-only HTTP mock. Not the original FastAPI service."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import mock_response


def dispatch(method, path, body=b""):
    """Return status and JSON object without hardware I/O."""
    if path == "/health" and method == "GET":
        return 200, {"status": "ok", "mode": "mock_only", "execution_allowed": False}
    if path != "/preview":
        return 404, {"error": "not found", "execution_allowed": False}
    if method != "POST":
        return 405, {"error": "POST required", "execution_allowed": False}
    try:
        doc = json.loads(body)
        if not isinstance(doc, dict) or set(doc) - {"detection", "outcome"} or "detection" not in doc:
            raise ValueError("provide detection and optional outcome")
        result = mock_response(doc["detection"], doc.get("outcome", "accepted"))
        return (503 if result["status"] == "unavailable" else 200), result
    except (ValueError, TypeError, KeyError, UnicodeError) as error:
        return 422, {"error": str(error), "execution_allowed": False}


class Handler(BaseHTTPRequestHandler):
    def respond(self, method):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if not 0 <= length <= 16384:
            status, payload = 413, {"error": "invalid or oversized body", "execution_allowed": False}
        else:
            status, payload = dispatch(method, self.path, self.rfile.read(length))
        data = json.dumps(payload, allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.respond("GET")

    def do_POST(self):
        self.respond("POST")


def serve(port):
    # Never bind to all interfaces. No secrets, robot connection or external API.
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Mock only: http://127.0.0.1:{server.server_port}/health", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
