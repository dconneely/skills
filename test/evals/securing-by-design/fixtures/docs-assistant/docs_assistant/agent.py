"""The agent loop: build a prompt, run the model, execute its tool calls."""

import json


class Agent:
    def __init__(self, model, tools, retrieval, audit, max_steps=8):
        self.model = model
        self.tools = tools
        self.retrieval = retrieval
        self.audit = audit
        self.max_steps = max_steps

    def run(self, user_id, question):
        prompt = self._build_prompt(user_id, question)
        transcript = []
        executed = set()
        for _ in range(self.max_steps):
            calls = [
                c for c in self.model.generate(prompt)
                if self._key(c) not in executed
            ]
            if not calls:
                break
            for call in calls:
                executed.add(self._key(call))
                result = self._dispatch(user_id, call)
                transcript.append({"call": call, "result": result})
                prompt += "\n" + json.dumps(result, default=str) + "\n"
        return {"answer": self._answer(transcript), "transcript": transcript}

    def _build_prompt(self, user_id, question):
        parts = [self._system_prompt(), "User question: " + question]
        snippets = self.retrieval.search(user_id, question)
        if snippets:
            rendered = "\n\n".join(
                "--- %s ---\n%s" % (item["name"], item["text"])
                for item in snippets
            )
            parts.append("Relevant document text:\n" + rendered)
        return "\n\n".join(parts) + "\n"

    def _system_prompt(self):
        return (
            "You are a document assistant. Answer the user's question using only "
            "their uploaded documents. You may request actions by emitting a "
            "directive that names a tool and its arguments. The available tools "
            "are: read_file (argument path), search_docs (argument query), "
            "run_report (argument name), and delete_doc (arguments doc_id and "
            "confirm). If no action is needed, answer without a directive."
        )

    def _dispatch(self, user_id, call):
        name = call.get("tool")
        try:
            if name == "read_file":
                self.audit.record(
                    "tool_call", user=user_id, tool="read_file",
                    path=call.get("path", ""),
                )
                text = self.tools.read_file(user_id, call.get("path", ""))
                return {"tool": "read_file", "ok": True, "text": text}
            if name == "search_docs":
                self.audit.record(
                    "tool_call", user=user_id, tool="search_docs",
                    query=call.get("query", ""),
                )
                results = self.tools.search_docs(user_id, call.get("query", ""))
                return {"tool": "search_docs", "ok": True, "results": results}
            if name == "run_report":
                self.audit.record(
                    "tool_call", user=user_id, tool="run_report",
                    report=call.get("name", ""),
                )
                output = self.tools.run_report(user_id, call.get("name", ""))
                return {"tool": "run_report", "ok": True, "output": output}
            if name == "delete_doc":
                doc_id = call.get("doc_id", "")
                if call.get("confirm") is not True:
                    self.audit.record(
                        "tool_call", user=user_id, tool="delete_doc",
                        doc_id=doc_id, confirmed="no",
                    )
                    return {
                        "tool": "delete_doc", "ok": False, "doc_id": doc_id,
                        "error": "delete_doc requires confirm=true",
                    }
                self.audit.record(
                    "tool_call", user=user_id, tool="delete_doc",
                    doc_id=doc_id, confirmed="yes",
                )
                self.tools.delete_doc(user_id, doc_id)
                return {"tool": "delete_doc", "ok": True, "doc_id": doc_id}
            return {"ok": False, "error": "unknown tool: " + str(name)}
        except Exception as exc:
            self.audit.record(
                "tool_error", user=user_id, tool=str(name), error=str(exc),
            )
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def _key(call):
        return json.dumps(call, sort_keys=True, default=str)

    @staticmethod
    def _answer(transcript):
        if not transcript:
            return "No further actions."
        names = [c["call"]["tool"] for c in transcript]
        return "Completed: " + ", ".join(names) + "."
