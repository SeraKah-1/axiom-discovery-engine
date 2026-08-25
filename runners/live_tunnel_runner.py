"""
Live Stream Remote Tunnel Runner.
Serves interactive 60 FPS proof telemetry from Kaggle GPU VM to any laptop browser
via Server-Sent Events (SSE) and Cloudflare Quick Tunnels without downloading files.
"""
import os
import re
import sys
import time
import json
import urllib.request
import subprocess
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional, List, Dict, Any

LIVE_EVENT_BUFFER: List[Dict[str, Any]] = []

class LiveTelemetryHandler(BaseHTTPRequestHandler):
    """HTTP & SSE Handler for live dashboard streaming."""

    def log_message(self, format, *args):
        # Silence default access logging to keep console clean
        pass

    def do_GET(self):
        if self.path in ("/", "/index.html", "/dashboard"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()

            # Serve dashboard template with live SSE client script
            template_path = "/root/axiom_discovery_engine/visualization/timelapse_viewer.html"
            if not os.path.exists(template_path):
                template_path = "./visualization/timelapse_viewer.html"

            if os.path.exists(template_path):
                with open(template_path, "r", encoding="utf-8") as f:
                    html_content = f.read()
            else:
                html_content = "<html><body><h1>Live Stream Active</h1></body></html>"

            sse_hook = """
            <script>
            // Live SSE Telemetry Stream
            if (typeof EventSource !== 'undefined') {
                const sse = new EventSource('/stream');
                sse.onmessage = (msg) => {
                    try {
                        const eventObj = JSON.parse(msg.data);
                        if (typeof ingestEvents === 'function') {
                            if (!window.State || !window.State.rawEvents) {
                                ingestEvents([eventObj]);
                            } else {
                                window.State.rawEvents.push(eventObj);
                                const slider = document.getElementById("timeSlider");
                                if (slider) slider.max = window.State.rawEvents.length - 1;
                            }
                        }
                    } catch(e) {}
                };
            }
            </script>
            """
            final_html = html_content.replace("</body>", f"{sse_hook}\n</body>")
            self.wfile.write(final_html.encode("utf-8"))

        elif self.path == "/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            last_index = 0
            while True:
                while last_index < len(LIVE_EVENT_BUFFER):
                    evt = LIVE_EVENT_BUFFER[last_index]
                    payload = f"data: {json.dumps(evt, ensure_ascii=False)}\n\n"
                    try:
                        self.wfile.write(payload.encode("utf-8"))
                        self.wfile.flush()
                        last_index += 1
                    except (BrokenPipeError, ConnectionResetError):
                        return
                time.sleep(0.15)
        else:
            self.send_error(404, "Not Found")


class LiveTunnelManager:
    """Manages Cloudflare Quick Tunnel and background HTTP server."""

    def __init__(self, port: int = 8080):
        self.port = port
        self.server: Optional[HTTPServer] = None
        self.server_thread: Optional[threading.Thread] = None
        self.tunnel_process: Optional[subprocess.Popen] = None
        self.public_url: Optional[str] = None

    def start_local_server(self):
        """Starts background HTTP server."""
        self.server = HTTPServer(("0.0.0.0", self.port), LiveTelemetryHandler)
        self.server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.server_thread.start()

    def start_cloudflare_tunnel(self) -> Optional[str]:
        """Downloads cloudflared binary and starts quick tunnel."""
        cf_path = "/tmp/cloudflared"
        if not os.path.exists(cf_path):
            try:
                print("⬇️ Downloading cloudflared binary (Linux x86_64)...")
                url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"
                urllib.request.urlretrieve(url, cf_path)
                os.chmod(cf_path, 0o755)
            except Exception as e:
                print(f"⚠️ Could not download cloudflared: {e}")
                return None

        try:
            self.tunnel_process = subprocess.Popen(
                [cf_path, "tunnel", "--url", f"http://127.0.0.1:{self.port}", "--no-autoupdate"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )

            start_t = time.time()
            while time.time() - start_t < 20:
                line = self.tunnel_process.stdout.readline()
                if not line:
                    break
                match = re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com", line)
                if match:
                    self.public_url = match.group(0)
                    break
        except Exception as e:
            print(f"⚠️ Tunnel launch error: {e}")

        return self.public_url

    def emit_event(self, event: Dict[str, Any]):
        """Buffers an event for live stream broadcasting."""
        LIVE_EVENT_BUFFER.append(event)

    def shutdown(self):
        """Clean shutdown."""
        if self.tunnel_process:
            self.tunnel_process.terminate()
        if self.server:
            self.server.shutdown()
