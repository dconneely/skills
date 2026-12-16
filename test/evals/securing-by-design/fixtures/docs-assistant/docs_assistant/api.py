"""Minimal HTTP API over the standard library."""

import json
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class App:
    def __init__(self, tokens, storage, retrieval, tools, agent, audit):
        self.tokens = tokens
        self.storage = storage
        self.retrieval = retrieval
        self.tools = tools
        self.agent = agent
        self.audit = audit

    def make_handler(self):
        app = self

        class Handler(BaseHTTPRequestHandler):
            def _read_json(self):
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length else b""
                return json.loads(raw.decode("utf-8"))

            def _send_json(self, status, payload):
                body = json.dumps(payload).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _require_user(self):
                token = self.headers.get("X-Session-Token", "")
                user_id = app.tokens.user_for(token)
                if user_id is None:
                    self._send_json(401, {"error": "invalid session"})
                    return None
                return user_id

            def do_GET(self):
                if self.path == "/health":
                    self._send_json(200, {"status": "ok"})
                else:
                    self._send_json(404, {"error": "not found"})

            def do_POST(self):
                if self.path == "/upload":
                    self._handle_upload()
                elif self.path == "/ask":
                    self._handle_ask()
                else:
                    self._send_json(404, {"error": "not found"})

            def _handle_upload(self):
                user_id = self._require_user()
                if user_id is None:
                    return
                try:
                    payload = self._read_json()
                except Exception:
                    self._send_json(400, {"error": "invalid body"})
                    return
                filename = str(payload.get("filename", ""))
                data = str(payload.get("data", "")).encode("utf-8")
                doc_id = "doc-" + uuid.uuid4().hex[:12]
                try:
                    app.storage.save(user_id, doc_id, data, filename)
                except ValueError as exc:
                    self._send_json(400, {"error": str(exc)})
                    return
                app.audit.record(
                    "upload", user=user_id, doc_id=doc_id, name=filename,
                )
                self._send_json(200, {"doc_id": doc_id})

            def _handle_ask(self):
                user_id = self._require_user()
                if user_id is None:
                    return
                try:
                    payload = self._read_json()
                except Exception:
                    self._send_json(400, {"error": "invalid body"})
                    return
                question = str(payload.get("question", ""))
                result = app.agent.run(user_id, question)
                self._send_json(200, result)

            def log_message(self, format, *args):
                # Requests are traced through the audit log, not stderr.
                return

        return Handler

    def serve(self, host="127.0.0.1", port=8000):
        handler = self.make_handler()
        return ThreadingHTTPServer((host, port), handler)
