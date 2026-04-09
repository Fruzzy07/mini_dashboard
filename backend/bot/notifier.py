from __future__ import annotations

import logging
from typing import Any

import requests


logger = logging.getLogger(__name__)


class TelegramNotifier:
    def __init__(self, token: str, chat_id: str, timeout: int = 20) -> None:
        self.token = token
        self.chat_id = chat_id
        self.timeout = timeout

    def send_high_value_alert(self, price: float, city: str | None) -> int | None:
        text = f"🚨 High-value order: {price:.2f} KZT from {city or 'Unknown city'}"
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        response = requests.post(
            url,
            json={"chat_id": self.chat_id, "text": text},
            timeout=self.timeout,
        )
        if not response.ok:
            logger.error("Telegram sendMessage failed: %s", response.text)
            return None

        payload: dict[str, Any] = response.json()
        if not payload.get("ok"):
            logger.error("Telegram API returned error: %s", payload)
            return None

        result = payload.get("result", {})
        return result.get("message_id")

