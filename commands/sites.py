"""Opt-in browser access. Bind one HTTPS origin to a short-lived loopback session."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import secrets
import threading
import time
from tkinter import messagebox, simpledialog

from . import api

METHODS = {"time.now", "net.https", "web.health", "net.exchange", "fs.list", "fs.read", "fs.create", "fs.hash"}


class SiteRequest(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def valid(self):
        return (self.path == "/api" and self.headers.get("Origin") == self.server.origin
                and self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
                and self.server.active and time.monotonic() < self.server.expires)

    def reply(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", self.server.origin)
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST")
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.reply(200 if self.valid() else 403, {})

    def do_POST(self):
        auth = self.headers.get("Authorization", "").encode()
        if not self.valid() or not secrets.compare_digest(auth, ("Bearer " + self.server.code).encode()):
            self.reply(403, {"error": "Session expired or invalid"})
            return
        self.connection.settimeout(10)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 1 <= length <= 1500:
                raise ValueError("Use a small JSON request.")
            request = json.loads(self.rfile.read(length))
            method, params = request["method"], request.get("params", {})
            if method not in METHODS or not isinstance(params, dict):
                raise ValueError("Unsupported website request")
            details = json.dumps(params, ensure_ascii=True)
            if len(details) > 1200:
                raise ValueError("Request too long for review")
            # The UI handles approval on its main thread.
            answer = threading.Event()
            approved = []
            self.server.events.put((self.server, f"{self.server.origin}\n{method}\n{details}", answer, approved))
            if not answer.wait(60) or not approved or not self.valid():
                self.reply(403, {"error": "Denied"})
                return
            self.reply(200, {"result": api.call(None, method, params)})
        except (KeyError, TypeError, ValueError, OSError, api.ApiError) as exc:
            self.reply(400, {"error": str(exc)})


class Pairing:
    def __init__(self, root):
        import queue
        self.root = root
        self.events = queue.Queue()
        self.server = None
        self.root.after(100, self.poll)

    def poll(self):
        if self.server and self.server.expires <= time.monotonic():
            self.stop()
        if not self.events.empty():
            server, text, answer, approved = self.events.get_nowait()
            if server is self.server and messagebox.askyesno("Allow website request once?", text,
                                                             default="no", parent=self.root):
                approved.append(True)
            answer.set()
        self.root.after(100, self.poll)

    def toggle(self):
        if self.server:
            self.stop()
            messagebox.showinfo("Website access", "Disconnected.", parent=self.root)
            return
        origin = simpledialog.askstring("Connect website", "Exact HTTPS origin, e.g. https://example.com",
                                        parent=self.root)
        if not origin:
            return
        origin = origin.strip().lower().rstrip("/")
        if not re.fullmatch(r"https://[a-z0-9.-]+(?::[0-9]{1,5})?", origin):
            messagebox.showerror("Invalid origin", "Enter an HTTPS origin without a path.", parent=self.root)
            return
        server = ThreadingHTTPServer(("127.0.0.1", 0), SiteRequest)
        server.origin, server.events = origin, self.events
        server.code = secrets.token_urlsafe(24)
        server.active = True
        server.expires = time.monotonic() + 600
        self.server = server
        threading.Thread(target=server.serve_forever, args=(.1,), daemon=True).start()
        code = f"{server.server_port}:{server.code}"
        if messagebox.askokcancel("Website access", f"Copy a 10-minute code for {origin}?\n"
                                  "Approve each request separately. Click Website access again to disconnect.",
                                  parent=self.root):
            self.root.clipboard_clear()
            self.root.clipboard_append(code)
        else:
            self.stop()

    def stop(self):
        if self.server:
            self.server.active = False
            self.server.shutdown()
            self.server.server_close()
            self.server = None
