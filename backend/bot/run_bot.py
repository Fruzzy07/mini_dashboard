from __future__ import annotations

import logging
import time

from bot.notifier import TelegramNotifier
from common.config import get_settings
from common.logger import configure_logging
from crm.sync_to_supabase import sync_orders
from db.repository import OrdersRepository
from db.supabase_client import get_supabase_client


logger = logging.getLogger(__name__)


def run() -> None:
    configure_logging()
    settings = get_settings()
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        raise ValueError("TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are required for bot mode")
    supabase = get_supabase_client(settings.supabase_url, settings.supabase_service_role_key)
    repository = OrdersRepository(supabase)
    notifier = TelegramNotifier(settings.telegram_bot_token, settings.telegram_chat_id)

    logger.info(
        "Starting high-value order bot with polling every %s seconds (sync interval: %s seconds)",
        settings.bot_poll_seconds,
        settings.bot_sync_interval_seconds,
    )
    last_sync_ts = 0.0

    while True:
        try:
            now = time.time()
            if now - last_sync_ts >= settings.bot_sync_interval_seconds:
                # Pull latest orders on a slower cadence to reduce RetailCRM load.
                sync_orders()
                last_sync_ts = now

            candidates = repository.get_unnotified_high_value_orders(
                threshold=settings.high_value_threshold
            )
            for row in candidates:
                order_id = row["order_id"]
                price = float(row.get("total_price") or 0)
                city = row.get("city")
                message_id = notifier.send_high_value_alert(price=price, city=city)
                if message_id is not None:
                    repository.mark_high_value_notified(
                        order_id=order_id,
                        price=price,
                        city=city,
                        telegram_message_id=message_id,
                    )
                    logger.info("Notified order_id=%s price=%s city=%s", order_id, price, city)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Bot loop failed: %s", exc)

        time.sleep(settings.bot_poll_seconds)


if __name__ == "__main__":
    run()
