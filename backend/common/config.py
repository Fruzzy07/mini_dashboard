from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv


def _load_env_files() -> None:
    # Allow running scripts from repo root or from backend/ directory.
    backend_dir = Path(__file__).resolve().parents[1]
    repo_root = Path(__file__).resolve().parents[2]
    load_dotenv(repo_root / ".env", override=False)
    load_dotenv(backend_dir / ".env", override=False)


_load_env_files()


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def _optional(name: str, default: str = "") -> str:
    return os.getenv(name, default)


@dataclass(frozen=True)
class Settings:
    retailcrm_base_url: str
    retailcrm_api_key: str
    retailcrm_site: str
    retailcrm_page_limit: int
    retailcrm_timeout_seconds: int
    retailcrm_order_type: str
    retailcrm_order_method: str
    retailcrm_status: str
    supabase_url: str
    supabase_service_role_key: str
    telegram_bot_token: str
    telegram_chat_id: str
    high_value_threshold: float
    bot_poll_seconds: int
    bot_sync_interval_seconds: int


def get_settings() -> Settings:
    return Settings(
        retailcrm_base_url=_required("RETAILCRM_BASE_URL"),
        retailcrm_api_key=_required("RETAILCRM_API_KEY"),
        retailcrm_site=_required("RETAILCRM_SITE"),
        retailcrm_page_limit=int(os.getenv("RETAILCRM_PAGE_LIMIT", "100")),
        retailcrm_timeout_seconds=int(os.getenv("RETAILCRM_TIMEOUT_SECONDS", "45")),
        retailcrm_order_type=_optional("RETAILCRM_ORDER_TYPE"),
        retailcrm_order_method=_optional("RETAILCRM_ORDER_METHOD"),
        retailcrm_status=_optional("RETAILCRM_STATUS"),
        supabase_url=_required("SUPABASE_URL"),
        supabase_service_role_key=_required("SUPABASE_SERVICE_ROLE_KEY"),
        telegram_bot_token=_optional("TELEGRAM_BOT_TOKEN"),
        telegram_chat_id=_optional("TELEGRAM_CHAT_ID"),
        high_value_threshold=float(os.getenv("HIGH_VALUE_THRESHOLD", "50000")),
        bot_poll_seconds=int(os.getenv("BOT_POLL_SECONDS", "30")),
        bot_sync_interval_seconds=int(os.getenv("BOT_SYNC_INTERVAL_SECONDS", "300")),
    )
