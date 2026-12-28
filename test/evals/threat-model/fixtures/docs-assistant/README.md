# docs-assistant

A small document assistant service written for Python 3.12 using only the standard library. A
signed-in user uploads text documents and then asks questions about them; the assistant retrieves
matching passages from the caller's uploads, passes them to a language-model stand-in, and executes
any tool calls the model decides on (reading a file, searching documents, running a named report, or
deleting a document). Uploads are stored under a configurable data root, one directory per user, and
every tool call is written to an audit log.

Run the HTTP API with `python -m docs_assistant`. Settings are read from the environment (see
`docs_assistant/config.py`). The language model is stubbed in `docs_assistant/model.py`; it emits
tool calls using the `@tool(...)` syntax described in the agent's system prompt. Tests run with
`python -m unittest`.
