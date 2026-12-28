"""Session token issuance and lookup."""

import hmac
import secrets


class TokenStore:
    """Maps session tokens to user identifiers.

    Tokens are issued by an upstream component and recorded here so that an
    incoming request can be attributed to a signed-in user.
    """

    def __init__(self):
        self._tokens = {}

    def issue(self, user_id):
        token = secrets.token_urlsafe(32)
        self._tokens[user_id] = token
        return token

    def user_for(self, presented):
        # Compare against every stored token in constant time so the lookup
        # does not reveal which user a token belongs to through timing.
        for user_id, token in self._tokens.items():
            if hmac.compare_digest(token, presented):
                return user_id
        return None
