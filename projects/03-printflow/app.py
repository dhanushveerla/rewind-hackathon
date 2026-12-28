"""Serve a local RE:WIND project workspace. Requires Python 3.10 or newer."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

if sys.version_info < (3, 10):
    raise SystemExit(
        f"Python 3.10 or newer is required (detected {sys.version_info.major}.{sys.version_info.minor})."
    )

from engine import run

ROOT = Path(__file__).resolve().parent
MAX_UPLOAD_BYTES = 2_000_000

ASSETS = {
    "/": ("index.html", "text/html"),
    "/guide": ("guide.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
    "/quick.json": ("quick.json", "application/json"),
    "/sample.json": ("sample.json", "application/json"),
    "/config.json": ("config.json", "application/json"),
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Silence noisy favicon logs while keeping real request/error info readable.
        if args and "/favicon.ico" in str(args[0]):
            return
        super().log_message(format, *args)

    def send(self, code, body, media_type="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", f"{media_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if path not in ASSETS:
            self.send(404, json.dumps({"error": f"Not found: {path}"}).encode())
            return
        name, media_type = ASSETS[path]
        target = ROOT / name
        if not target.is_file():
            self.send(404, json.dumps({"error": f"Missing asset: {name}"}).encode())
            return
        self.send(200, target.read_bytes(), media_type)

    def do_POST(self):
        path = urlsplit(self.path).path
        if path != "/run":
            self.send(404, json.dumps({"error": f"Not found: {path}"}).encode())
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_UPLOAD_BYTES:
                raise ValueError("Choose a JSON file between 1 byte and 2 MB.")
            raw = self.rfile.read(length)
            batch = json.loads(raw.decode("utf-8"))
            if not isinstance(batch, dict):
                raise ValueError("Input JSON must be an object (starting with '{').")
            value = run(batch)
            self.send(200, json.dumps(value, ensure_ascii=False).encode("utf-8"))
        except UnicodeDecodeError:
            self.send(400, json.dumps({"error": "File must be UTF-8 encoded JSON."}).encode("utf-8"))
        except json.JSONDecodeError as err:
            self.send(400, json.dumps({"error": f"Invalid JSON: {err.msg} (line {err.lineno}, column {err.colno})."}).encode("utf-8"))
        except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError) as err:
            self.send(400, json.dumps({"error": str(err)}).encode("utf-8"))


if __name__ == "__main__":
    raw_port = os.getenv("REWIND_PORT", "0").strip() or "0"
    try:
        port = int(raw_port)
    except ValueError:
        raise SystemExit(f"REWIND_PORT must be a number (got {raw_port!r}).")

    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as err:
        raise SystemExit(
            f"Could not start server on 127.0.0.1:{port}: {err}. "
            "Close the other process or unset REWIND_PORT to pick a free port."
        )

    print(f"Open http://127.0.0.1:{server.server_port}", flush=True)
    print("Keep this terminal open while working. Press Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.", flush=True)
    finally:
        server.server_close()
