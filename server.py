import os
import sys
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import api
import api_research

FRONT = os.path.normpath(os.path.join(HERE, "..", "frontend"))
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".js": "application/javascript; charset=utf-8", ".json": "application/json; charset=utf-8"}
MAX_BODY = 100000


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, data, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def json(self, obj, code=200):
        self.reply(code, json.dumps(obj).encode("utf-8"), TYPES[".json"])

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.json(api.health())
        if path == "/api/documents":
            return self.json(api.list_documents())
        if path == "/api/datasets":
            return self.json(api_research.datasets_info())
        if path == "/api/results":
            return self.json(api_research.results())
        rel = "index.html" if path == "/" else path.lstrip("/")
        full = os.path.normpath(os.path.join(FRONT, rel))
        if not full.startswith(FRONT) or not os.path.isfile(full):
            return self.json({"error": "Not found"}, 404)
        with open(full, "rb") as f:
            self.reply(200, f.read(), TYPES.get(os.path.splitext(full)[1], "application/octet-stream"))

    def do_POST(self):
        path = urlparse(self.path).path
        n = int(self.headers.get("Content-Length", 0))
        if n > MAX_BODY:
            return self.json({"error": "Request too large"}, 413)
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
            if path == "/api/ask":
                out = api.ask(body.get("question"), bool(body.get("guard", True)))
            elif path == "/api/scan":
                out = api.scan(body.get("text"))
            elif path == "/api/documents":
                out = api.add_document(body.get("text"))
            elif path == "/api/documents/delete":
                out = api.delete_document(body.get("id"))
            elif path == "/api/reset":
                out = api.reset()
            elif path == "/api/build-datasets":
                out = api_research.build_datasets()
            elif path == "/api/train":
                out = api_research.train_models()
            elif path == "/api/run-tests":
                out = api_research.run_tests()
            else:
                return self.json({"error": "Not found"}, 404)
            self.json(out)
        except ValueError as e:
            self.json({"error": str(e)}, 400)
        except Exception as e:
            self.json({"error": "Server error: " + str(e)}, 500)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("RAG Security Guard backend running. Open http://localhost:8000 in your browser. Ctrl+C to stop.")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
