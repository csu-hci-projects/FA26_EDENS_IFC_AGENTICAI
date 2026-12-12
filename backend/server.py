"""Loopback-only, single-process rehearsal server."""
import argparse
import os
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from backend.study import ROOT, RecruitmentUnavailable, Study


def read_research_key(keyfile):
    """Read the local key from the first line; later lines may contain notes."""
    lines = keyfile.read_text().splitlines()
    token = lines[0].strip() if lines else ''
    if len(token) < 32:
        raise ValueError('The first line of the research access key file must contain at least 32 characters.')
    return token


def serve(port=8000, database=None, research=False, materials="auto"):
    os.umask(0o077)
    database = database or ROOT / 'results/prototype.sqlite3'
    Path(database).parent.mkdir(parents=True, exist_ok=True)
    selected = ROOT / "data/private/selected_cases.json"
    use_selected = materials == "selected" or (materials == "auto" and selected.exists())
    study = Study(database, selected if use_selected else None)
    Path(database).chmod(0o600)
    research_token = None
    if research:
        private = ROOT / 'data/private'
        private.mkdir(parents=True, exist_ok=True, mode=0o700)
        private.chmod(0o700)
        keyfile = private / 'research-access.key'
        if not keyfile.exists():
            fd = os.open(keyfile, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'w') as stream:
                stream.write(secrets.token_urlsafe(32))
        keyfile.chmod(0o600)
        research_token = read_research_key(keyfile)

    class Handler(BaseHTTPRequestHandler):
        def send(self, status, body, mime='application/json'):
            data = json.dumps(body).encode() if mime == 'application/json' else body
            self.send_response(status)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = urlparse(self.path).path
            try:
                if path == '/api/config':
                    self.send(200, study.config())
                elif path == '/api/demo':
                    self.send(200, study.demo())
                elif path == '/api/recruitment':
                    supplied = self.headers.get('Authorization', '')
                    if not research_token or not secrets.compare_digest(supplied, 'Bearer ' + research_token):
                        self.send(401, {'error': 'Researcher access key required.'})
                    else:
                        self.send(200, study.recruitment())
                elif path == '/api/research':
                    supplied = self.headers.get('Authorization', '')
                    if not research_token:
                        self.send(401, {'error': 'Research access is disabled on this server. Restart it with --research, then reload this page.'})
                    elif not secrets.compare_digest(supplied, 'Bearer ' + research_token):
                        self.send(401, {'error': 'Research key not recognized. Use the key on the first line of data/private/research-access.key.'})
                    else:
                        library = ROOT / 'data/annotations/library.json'
                        if not library.exists():
                            self.send(404, {'error': 'Import annotation workbooks first.'})
                        else:
                            self.send(200, json.loads(library.read_text()))
                elif path in ('/', '/research', '/app.js', '/research.js', '/style.css'):
                    name = {'/': 'index.html', '/research': 'research.html', '/app.js': 'app.js', '/research.js': 'research.js', '/style.css': 'style.css'}[path]
                    mime = 'text/javascript' if path.endswith('.js') else 'text/css' if path.endswith('.css') else 'text/html'
                    self.send(200, (ROOT / 'frontend' / name).read_bytes(), mime)
                elif path.startswith('/api/sessions/'):
                    parts = path.strip('/').split('/')
                    if len(parts) == 3:
                        self.send(200, study.get(parts[2]))
                    elif len(parts) == 4 and parts[3] == 'export':
                        supplied = self.headers.get('Authorization', '')
                        if not research_token or not secrets.compare_digest(supplied, 'Bearer ' + research_token):
                            self.send(401, {'error': 'Scored exports require --research and your local researcher key.'})
                        else:
                            self.send(200, study.export(parts[2]))
                    else:
                        self.send(404, {'error': 'Not found'})
                else:
                    self.send(404, {'error': 'Not found'})
            except (ValueError, KeyError) as error:
                self.send(400, {'error': str(error)})

        def do_POST(self):
            try:
                origin = self.headers.get('Origin')
                if origin and origin not in (f'http://127.0.0.1:{port}', f'http://localhost:{port}'):
                    self.send(403, {'error': 'Local requests only'})
                    return
                length = int(self.headers.get('Content-Length', 0))
                if not 0 < length <= 16384:
                    raise ValueError('Invalid request size.')
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict):
                    raise ValueError('Expected a JSON object.')
                parts = urlparse(self.path).path.strip('/').split('/')
                if parts == ['api', 'recruitment']:
                    supplied = self.headers.get('Authorization', '')
                    if not research_token or not secrets.compare_digest(supplied, 'Bearer ' + research_token):
                        self.send(401, {'error': 'Researcher access key required.'})
                        return
                    result = study.update_recruitment(payload.get('session_ids'), payload.get('excluded'))
                elif parts == ['api', 'sessions']:
                    result = study.create(background=payload.get('background'), consent=payload.get('consent'))
                elif len(parts) == 4 and parts[:2] == ['api', 'sessions']:
                    result = study.act(parts[2], parts[3], payload)
                else:
                    self.send(404, {'error': 'Not found'})
                    return
                self.send(200, result)
            except RecruitmentUnavailable as error:
                self.send(409, {'error': str(error)})
            except (ValueError, KeyError, TypeError) as error:
                self.send(400, {'error': str(error)})

        def log_message(self, *args):
            pass  # Session tokens should not appear in access logs.

    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    print(f'IFC study prototype: http://127.0.0.1:{port}', flush=True)
    server.serve_forever()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--database')
    parser.add_argument('--research', action='store_true', help='Enable key-protected researcher views, exports, and recruitment controls')
    parser.add_argument("--materials", choices=("auto", "selected", "demo"), default="auto")
    args = parser.parse_args()
    serve(args.port, args.database, args.research, args.materials)
