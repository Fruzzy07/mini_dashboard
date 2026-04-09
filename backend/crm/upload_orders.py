from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path

from common.config import get_settings
from common.logger import configure_logging
from crm.client import RetailCRMClient, RetailCRMError


logger = logging.getLogger(__name__)


def make_external_id(order: dict) -> str:
    base = {
        "firstName": order.get("firstName", ""),
        "lastName": order.get("lastName", ""),
        "phone": order.get("phone", ""),
        "email": order.get("email", ""),
        "items": sorted(
            [
                {
                    "name": item.get("productName", ""),
                    "qty": item.get("quantity", 0),
                    "price": item.get("initialPrice", 0),
                }
                for item in order.get("items", [])
            ],
            key=lambda x: x["name"],
        ),
    }
    digest = hashlib.sha1(
        json.dumps(base, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()[:16]
    return f"mock-{digest}"


def load_mock_orders(mock_path: Path) -> list[dict]:
    with mock_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def build_create_payload(order: dict, settings) -> dict:
    payload = {
        "externalId": order["externalId"],
        "firstName": order.get("firstName"),
        "lastName": order.get("lastName"),
        "phone": order.get("phone"),
        "email": order.get("email"),
        "items": order.get("items", []),
        "delivery": order.get("delivery", {}),
        "customFields": order.get("customFields", {}),
    }

    # Account-specific dictionaries differ across RetailCRM projects.
    # Only send these fields when explicitly configured in .env.
    if settings.retailcrm_order_type:
        payload["orderType"] = settings.retailcrm_order_type
    if settings.retailcrm_order_method:
        payload["orderMethod"] = settings.retailcrm_order_method
    if settings.retailcrm_status:
        payload["status"] = settings.retailcrm_status

    return payload


def upload_orders() -> None:
    configure_logging()
    settings = get_settings()
    client = RetailCRMClient(
        settings.retailcrm_base_url,
        settings.retailcrm_api_key,
        timeout=settings.retailcrm_timeout_seconds,
    )

    project_root = Path(__file__).resolve().parents[2]
    orders = load_mock_orders(project_root / "mock_orders.json")
    created = 0
    skipped = 0

    for idx, order in enumerate(orders, start=1):
        external_id = make_external_id(order)
        order["externalId"] = external_id
        create_payload = build_create_payload(order, settings)

        try:
            existing = client.find_order_by_external_id(external_id)
            if existing:
                skipped += 1
                logger.info(
                    "Skipping existing order %s/%s externalId=%s",
                    idx,
                    len(orders),
                    external_id,
                )
                continue

            client.create_order(settings.retailcrm_site, create_payload)
            created += 1
            logger.info(
                "Created order %s/%s externalId=%s", idx, len(orders), external_id
            )
        except RetailCRMError as exc:
            logger.exception("Failed to process order externalId=%s: %s", external_id, exc)

    logger.info("Upload completed. created=%s skipped=%s total=%s", created, skipped, len(orders))


if __name__ == "__main__":
    upload_orders()
