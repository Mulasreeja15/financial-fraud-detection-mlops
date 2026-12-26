from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit
import os

ROOT = Path(__file__).resolve().parent
ROUTES = {"": "spaces/dashboard.html", "browser.json": "artifacts/browser.json"}
PUBLIC = {"spaces/dashboard.html", "benchmark.json", "capacity.json", "contributions.json", "controls.js", "score.js", "artifacts/browser.json"}

def allowed(name):
    return name in PUBLIC


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def translate_path(self, path):
        name = unquote(urlsplit(path).path).lstrip("/")
        name = ROUTES.get(name, name)
        candidate = (ROOT / name).resolve()
        if ROOT not in candidate.parents or not candidate.is_file() or not allowed(name):
            return str(ROOT / ".not-served")
        return str(candidate)

    def list_directory(self, path):
        self.send_error(404)
        return None

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

if __name__ == "__main__":
    Handler.extensions_map.update({".mjs": "text/javascript", ".wasm": "application/wasm", ".json": "application/json"})
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "7860"))), Handler).serve_forever()
