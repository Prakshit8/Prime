import secrets

from datetime import datetime, timedelta
from typing import Any


class ConfirmationManager:

    def __init__(self):
        self._pending: dict[str, dict[str, Any]] = {}

    def create(
        self,
        action: dict[str, Any],
        ttl_seconds: int = 300,
    ) -> str:

        token = secrets.token_urlsafe(32)

        self._pending[token] = {
            "action": action,
            "expires_at":
                datetime.now()
                + timedelta(seconds=ttl_seconds),
        }

        return token

    def get(self, token: str):

        pending = self._pending.get(token)

        if not pending:
            return None

        if datetime.now() > pending["expires_at"]:

            self._pending.pop(
                token,
                None,
            )

            return None

        return pending

    def consume(self, token: str):

        pending = self.get(token)

        if pending:
            self._pending.pop(
                token,
                None,
            )

        return pending


confirmation_manager = ConfirmationManager()