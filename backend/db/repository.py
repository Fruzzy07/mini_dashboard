from __future__ import annotations

import logging
from typing import Any

from supabase import Client


logger = logging.getLogger(__name__)


class OrdersRepository:
    def __init__(self, client: Client) -> None:
        self.client = client

    def upsert_orders(self, orders: list[dict[str, Any]]) -> None:
        if not orders:
            return
        self.client.table("orders").upsert(orders, on_conflict="order_id").execute()

    def get_unnotified_high_value_orders(
        self, threshold: float, limit: int = 50
    ) -> list[dict[str, Any]]:
        query = (
            self.client.table("orders")
            .select(
                "order_id,total_price,city,created_at,high_value_notifications(order_id)"
            )
            .gt("total_price", threshold)
            .order("created_at", desc=False)
            .limit(limit)
        )
        rows = query.execute().data or []

        result = []
        for row in rows:
            existing = row.get("high_value_notifications", [])
            if not existing:
                result.append(row)
        return result

    def mark_high_value_notified(
        self, order_id: int, price: float, city: str | None, telegram_message_id: int | None
    ) -> None:
        payload = {
            "order_id": order_id,
            "price": price,
            "city": city,
            "telegram_message_id": telegram_message_id,
        }
        self.client.table("high_value_notifications").upsert(
            payload, on_conflict="order_id"
        ).execute()

