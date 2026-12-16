"""Full-text search over a caller's uploads."""

import re

_STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "with",
    "is", "are", "what", "my", "me", "about", "give", "list",
}

_SNIPPET_LIMIT = 4000


class Retrieval:
    def __init__(self, storage):
        self.storage = storage

    def search(self, user_id, query, limit=5):
        terms = [
            t for t in re.findall(r"[a-z0-9]+", query.lower())
            if t not in _STOPWORDS
        ]
        results = []
        for path in self.storage.list(user_id):
            text = path.read_text(encoding="utf-8", errors="replace")
            lowered = text.lower()
            if terms and not any(term in lowered for term in terms):
                continue
            results.append({
                "doc_id": path.stem,
                "name": path.name,
                "text": text[:_SNIPPET_LIMIT],
            })
            if len(results) >= limit:
                break
        return results
