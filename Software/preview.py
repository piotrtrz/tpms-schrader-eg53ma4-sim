"""Serve only the current offline demo, including after edits to index.html."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


PAGE = Path(__file__).resolve().parent / "web" / "index.html"


class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path not in ("/", "/index.html"):
            self.send_error(404)
            return
        page = PAGE.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8734), Preview) as server:
        print("TPMS Studio B3.3 · http://127.0.0.1:8734/", flush=True)
        server.serve_forever()
