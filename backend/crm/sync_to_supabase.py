from __future__ import annotations

import logging
from typing import Any

from common.config import get_settings
from common.logger import configure_logging
from crm.client import RetailCRMClient, RetailCRMError
from db.repository import OrdersRepository
from db.supabase_client import get_supabase_client


logger = logging.getLogger(__name__)


def _safe_float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _extract_total_price(order: dict[str, Any]) -> float:
    if order.get("totalSumm") is not None:
        return _safe_float(order.get("totalSumm"))
    if order.get("totalPrice") is not None:
        return _safe_float(order.get("totalPrice"))
    items = order.get("items", []) or []
    return sum(_safe_float(item.get("initialPrice")) * _safe_float(item.get("quantity", 1)) for item in items)


def transform_order(order: dict[str, Any]) -> dict[str, Any]:
    delivery = order.get("delivery", {}) or {}
    address = delivery.get("address", {}) or {}
    customer = order.get("customer", {}) or {}

    return {
        "order_id": order.get("id"),
        "external_id": order.get("externalId"),
        "customer_first_name": order.get("firstName") or customer.get("firstName"),
        "customer_last_name": order.get("lastName") or customer.get("lastName"),
        "phone": order.get("phone"),
        "email": order.get("email"),
        "city": address.get("city"),
        "delivery_address": address.get("text"),
        "status": order.get("status"),
        "order_type": order.get("orderType"),
        "order_method": order.get("orderMethod"),
        "total_price": _extract_total_price(order),
        "currency": order.get("currency", "KZT"),
        "created_at": order.get("createdAt"),
        "updated_at": order.get("updatedAt"),
        "source": (order.get("customFields") or {}).get("utm_source"),
        "payload": order,
    }


def sync_orders() -> None:
    configure_logging()
    settings = get_settings()
    crm = RetailCRMClient(
        settings.retailcrm_base_url,
        settings.retailcrm_api_key,
        timeout=settings.retailcrm_timeout_seconds,
    )
    supabase = get_supabase_client(settings.supabase_url, settings.supabase_service_role_key)
    repo = OrdersRepository(supabase)

    page = 1
    total_synced = 0

    while True:
        try:
            payload = crm.get_orders(page=page, limit=settings.retailcrm_page_limit)
        except RetailCRMError as exc:
            logger.exception("Failed to fetch page %s from RetailCRM: %s", page, exc)
            break

        orders = payload.get("orders", [])
        if not orders:
            break

        transformed = [transform_order(order) for order in orders if order.get("id")]
        repo.upsert_orders(transformed)
        total_synced += len(transformed)

        logger.info("Synced page=%s rows=%s", page, len(transformed))

        pagination = payload.get("pagination") or {}
        total_pages = pagination.get("totalPageCount")
        if total_pages and page >= int(total_pages):
            break
        page += 1

    logger.info("Sync finished. total_synced=%s", total_synced)


if __name__ == "__main__":
    sync_orders()
