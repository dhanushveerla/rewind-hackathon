"""Serve a local competition project. Supports Python 3.10 and newer."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os

from engine import run

ROOT = Path(__file__).resolve().parent
ASSETS = {
    '/': ('index.html', 'text/html'),
    '/guide': ('guide.html', 'text/html'),
    '/app.js': ('app.js', 'text/javascript'),
    '/style.css': ('style.css', 'text/css'),
    '/quick.json': ('quick.json', 'application/json'),
    '/sample.json': ('sample.json', 'application/json'),
    '/config.json': ('config.json', 'application/json'),
}

class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, media_type='application/json'):
        self.send_response(code)
        self.send_header('Content-Type', media_type+'; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path not in ASSETS:
            return self.send_error(404)
        name, media_type = ASSETS[self.path]
        self.send(200, (ROOT/name).read_bytes(), media_type)

    def do_POST(self):
        if self.path != '/run':
            return self.send_error(404)
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 2000000:
                raise ValueError('Choose a JSON file under 2 MB.')
            batch = json.loads(self.rfile.read(length))
            value = run(batch)
            self.send(200, json.dumps(value, ensure_ascii=False).encode())
        except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError) as err:
            self.send(400, json.dumps({'error': str(err)}).encode())

if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', int(os.getenv('REWIND_PORT','0'))), Handler)
    print(f'Open http://127.0.0.1:{server.server_port}', flush=True)
    server.serve_forever()
