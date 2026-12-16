import json
import os
import tempfile
import threading
import unittest
import urllib.request

from docs_assistant import agent, api, audit, auth, model, retrieval, storage, tools


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.store = storage.Storage(self.root.name, max_bytes=1024 * 1024)
        self.tokens = auth.TokenStore()
        self.ret = retrieval.Retrieval(self.store)
        self.tools = tools.Tools(self.store, self.ret)
        handle = tempfile.NamedTemporaryFile(delete=False)
        handle.close()
        self.audit_path = handle.name
        self.audit = audit.AuditLog(self.audit_path)
        self.agent = agent.Agent(model, self.tools, self.ret, self.audit)
        self.app = api.App(
            self.tokens, self.store, self.ret, self.tools, self.agent, self.audit,
        )
        self.server = self.app.serve("127.0.0.1", 0)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.root.cleanup()
        if os.path.exists(self.audit_path):
            os.unlink(self.audit_path)

    def _request(self, path, method="GET", token=None, body=None):
        url = "http://127.0.0.1:%d%s" % (self.port, path)
        data = None
        headers = {}
        if token is not None:
            headers["X-Session-Token"] = token
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            status = exc.code
            payload = json.loads(exc.read().decode("utf-8"))
            exc.close()
            return status, payload

    def test_health(self):
        status, payload = self._request("/health")
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "ok")

    def test_upload_requires_session(self):
        status, _ = self._request(
            "/upload", method="POST",
            body={"filename": "notes.txt", "data": "pump station notes"},
        )
        self.assertEqual(status, 401)

    def test_upload_and_ask(self):
        token = self.tokens.issue("user-1")
        status, payload = self._request(
            "/upload", method="POST", token=token,
            body={"filename": "notes.txt", "data": "Quarterly pump station notes"},
        )
        self.assertEqual(status, 200)
        doc_id = payload["doc_id"]

        status, payload = self._request(
            "/ask", method="POST", token=token,
            body={"question": "@search_docs(query=\"pump\")"},
        )
        self.assertEqual(status, 200)
        self.assertTrue(payload["transcript"])
        self.assertIsNotNone(doc_id)

    def test_upload_rejects_oversized(self):
        token = self.tokens.issue("user-1")
        status, _ = self._request(
            "/upload", method="POST", token=token,
            body={"filename": "big.txt", "data": "x" * (1024 * 1024 + 1)},
        )
        self.assertEqual(status, 400)
