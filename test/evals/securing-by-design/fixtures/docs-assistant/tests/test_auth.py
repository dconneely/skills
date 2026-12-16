import unittest

from docs_assistant import auth


class AuthTests(unittest.TestCase):
    def test_issue_and_lookup(self):
        store = auth.TokenStore()
        token = store.issue("user-1")
        self.assertEqual(store.user_for(token), "user-1")

    def test_unknown_token_is_rejected(self):
        store = auth.TokenStore()
        store.issue("user-1")
        self.assertIsNone(store.user_for("not-a-real-token"))

    def test_tokens_are_distinct(self):
        store = auth.TokenStore()
        first = store.issue("user-1")
        second = store.issue("user-2")
        self.assertNotEqual(first, second)
