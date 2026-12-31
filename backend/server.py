import http.server
import socketserver
import json
import urllib.request
import os
from pathlib import Path

PORT = int(os.environ.get('PORT', 5005))
NVIDIA_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
FRONTEND_DIR = (Path(__file__).resolve().parent.parent / "frontend").resolve()


class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        if self.path == '/api/analyze':
            api_key = os.environ.get('NVIDIA_API_KEY', '').strip()
            if not api_key:
                self.send_response(503)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "NVIDIA_API_KEY is not configured."}).encode())
                return

            content_length = int(self.headers.get('Content-Length', 0))
            if content_length <= 0 or content_length > 2 * 1024 * 1024:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Invalid request body size."}).encode())
                return

            post_data = self.rfile.read(content_length)

            try:
                req = urllib.request.Request(
                    NVIDIA_URL,
                    data=post_data,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    method="POST"
                )

                with urllib.request.urlopen(req, timeout=45) as response:
                    res_data = response.read()
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(res_data)
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self):
        req_path = self.path.split('?', 1)[0]
        if req_path == '/':
            self.path = '/index.html'
            return super().do_GET()

        if not req_path.startswith('/api'):
            candidate = (FRONTEND_DIR / req_path.lstrip('/')).resolve()
            if candidate.is_relative_to(FRONTEND_DIR) and candidate.is_file():
                return super().do_GET()

        self.send_response(404)
        self.end_headers()

class ThreadedHTTPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    """Handle requests in a separate thread."""
    allow_reuse_address = True

if __name__ == "__main__":
    # Ensure current directory is backend
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    with ThreadedHTTPServer(("", PORT), ProxyHandler) as httpd:
        print("\n" + "="*45)
        print("🚀 INTEGRECHECK AI-ONLY BACKEND")
        print(f"🔗 PORT: {PORT}")
        print("="*45 + "\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down...")
