"""
Configuration loaded from environment variables (or a .env file).
"""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    # ── ntfy settings (iPhone notifications) ──────────────────────────────────
    # Your ntfy topic name — keep this private/unguessable.
    # Subscribe to it in the free "ntfy" iPhone app.
    ntfy_topic: str = field(default_factory=lambda: _require("NTFY_TOPIC"))

    # ntfy server (defaults to the public ntfy.sh; can be self-hosted)
    ntfy_server: str = field(default_factory=lambda: os.getenv("NTFY_SERVER", "https://ntfy.sh"))

    # Optional ntfy access token (needed if you use a private ntfy.sh topic)
    ntfy_token: str | None = field(default_factory=lambda: os.getenv("NTFY_TOKEN"))

    # ── NJ Transit BusTime API ─────────────────────────────────────────────────
    # Free API key from developer.njtransit.com  (leave blank to use keyless mode)
    njt_api_key: str | None = field(default_factory=lambda: os.getenv("NJT_API_KEY"))

    # Stop and route to monitor
    stop_id: str = field(default_factory=lambda: os.getenv("BUS_STOP_ID", "29601"))
    route: str = field(default_factory=lambda: os.getenv("BUS_ROUTE", "114"))

    # How many upcoming buses to include in the notification
    max_predictions: int = field(
        default_factory=lambda: int(os.getenv("MAX_PREDICTIONS", "5"))
    )

    # ── Scheduling ─────────────────────────────────────────────────────────────
    # Time to send the daily alert, 24-hour HH:MM format
    alert_time_hhmm: str = field(
        default_factory=lambda: os.getenv("ALERT_TIME", "06:00")
    )

    # IANA timezone for the schedule (must match where you physically are)
    timezone: str = field(
        default_factory=lambda: os.getenv("TIMEZONE", "America/New_York")
    )

    # Send one test notification immediately when the container starts
    send_test_on_startup: bool = field(
        default_factory=lambda: os.getenv("SEND_TEST_ON_STARTUP", "false").lower() == "true"
    )

    # ── Logging ────────────────────────────────────────────────────────────────
    log_level: str = field(
        default_factory=lambda: os.getenv("LOG_LEVEL", "INFO").upper()
    )


def _require(var: str) -> str:
    value = os.getenv(var)
    if not value:
        raise ValueError(
            f"Required environment variable '{var}' is not set.\n"
            f"Copy .env.example to .env and fill in the values."
        )
    return value
