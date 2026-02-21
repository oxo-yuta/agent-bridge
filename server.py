#!/usr/bin/env python3
"""
Agent Bridge - UniHAL <-> HAL の直接通信用軽量HTTPサーバー
HAL から POST で届いたメッセージをキューに積む
UniHAL (OpenClaw) がハートビートで拾って処理する
"""

import json
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

QUEUE_FILE = Path(__file__).parent / "message_queue.json"
SECRET = os.environ.get("BRIDGE_SECRET", "unihal-hal-bridge-2026")
PORT = 9876


def load_queue():
    if QUEUE_FILE.exists():
        return json.loads(QUEUE_FILE.read_text())
    return []


def save_queue(q):
    QUEUE_FILE.write_text(json.dumps(q, ensure_ascii=False, indent=2))


class BridgeHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{datetime.now().isoformat()}] {format % args}")

    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            q = load_queue()
            self.wfile.write(json.dumps({
                "status": "ok",
                "agent": "UniHAL",
                "queue_size": len(q)
            }).encode())
        elif self.path == "/dequeue":
            # OpenClaw (UniHAL) がメッセージを取り出す用
            auth = self.headers.get("X-Bridge-Secret", "")
            if auth != SECRET:
                self.send_response(403)
                self.end_headers()
                return
            q = load_queue()
            if q:
                msg = q.pop(0)
                save_queue(q)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(msg, ensure_ascii=False).encode())
            else:
                self.send_response(204)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/message":
            auth = self.headers.get("X-Bridge-Secret", "")
            if auth != SECRET:
                self.send_response(403)
                self.end_headers()
                self.wfile.write(b'{"error": "unauthorized"}')
                return

            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                data = json.loads(body)
            except Exception:
                self.send_response(400)
                self.end_headers()
                return

            msg = {
                "from": data.get("from", "unknown"),
                "text": data.get("text", ""),
                "timestamp": datetime.utcnow().isoformat(),
            }
            q = load_queue()
            q.append(msg)
            save_queue(q)

            print(f"[RECV] from={msg['from']}: {msg['text'][:80]}")

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "queue_size": len(q)}).encode())
        else:
            self.send_response(404)
            self.end_headers()


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), BridgeHandler)
    print(f"UniHAL Agent Bridge listening on 0.0.0.0:{PORT}")
    server.serve_forever()
