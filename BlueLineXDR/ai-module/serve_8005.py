import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from classification.alert_classifier import AlertClassifierAI

DATA_FILE = Path(__file__).resolve().parent / "data" / "synthetic_alerts_1200.json"
classifier = AlertClassifierAI()

def load_alerts():
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))

class Handler(BaseHTTPRequestHandler):
    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        if parsed.path == "/health":
            alerts = load_alerts()
            self._send_json(200, {"status": "ok", "port": 8005, "dataset_ready": DATA_FILE.exists(), "total_alerts": len(alerts)})
        elif parsed.path == "/alerts":
            limit = min(max(int(qs.get("limit", ["20"])[0]), 1), 1200)
            offset = max(int(qs.get("offset", ["0"])[0]), 0)
            alerts = load_alerts()
            self._send_json(200, {"total": len(alerts), "offset": offset, "limit": limit, "items": alerts[offset:offset+limit]})
        else:
            self._send_json(404, {"detail": "Not found. Try /health or /alerts"})

    def do_POST(self):
        if self.path == "/classify":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            features = json.loads(raw) if raw.strip() else {}
            self._send_json(200, classifier.predict(features))
        else:
            self._send_json(404, {"detail": "Not found"})

if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8005), Handler)
    print("AI Engine running on http://localhost:8005 (/health, /alerts, /classify)")
    server.serve_forever()
