"""Entry point: run the HTTP API."""

import os

from . import agent, api, audit, auth, model, retrieval, storage, tools
from .config import audit_log_path, data_root, max_upload_bytes


def build():
    store = storage.Storage(data_root(), max_bytes=max_upload_bytes())
    tokens = auth.TokenStore()
    ret = retrieval.Retrieval(store)
    aud = audit.AuditLog(audit_log_path())
    toolset = tools.Tools(store, ret)
    loop = agent.Agent(model, toolset, ret, aud)
    return api.App(tokens, store, ret, toolset, loop, aud)


def main():
    app = build()
    port = int(os.environ.get("DOCS_ASSISTANT_PORT", "8000"))
    server = app.serve("0.0.0.0", port)
    server.serve_forever()


if __name__ == "__main__":
    main()
