"""
iPhone push notification delivery via ntfy.sh.

Setup (one-time, free):
  1. Install the "ntfy" app on your iPhone from the App Store.
  2. Open the app → tap "+" → subscribe to your topic (e.g. "my-bus-alerts-abc123").
  3. Set NTFY_TOPIC to that same topic in your .env file.
  4. That's it — no Apple Developer account needed.

ntfy docs: https://docs.ntfy.sh
"""

import logging

import requests

logger = logging.getLogger(__name__)

NTFY_BASE = "https://ntfy.sh"


class Notifier:
    def __init__(self, topic: str, server: str = NTFY_BASE, token: str | None = None):
        """
        topic: Your ntfy topic name (keep this private / hard to guess).
        server: ntfy server URL. Defaults to the public ntfy.sh server.
                You can self-host: https://docs.ntfy.sh/install/
        token: Optional ntfy access token (needed for private topics on ntfy.sh).
        """
        self.topic = topic
        self.server = server.rstrip("/")
        self.token = token
        self.session = requests.Session()
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def send(
        self,
        message: str,
        title: str = "Route 114 Bus Alert",
        priority: str = "high",
        tags: list[str] | None = None,
    ) -> None:
        """
        Send a push notification to the iPhone.

        priority: min | low | default | high | urgent
        tags:     ntfy emoji tags, e.g. ["bus", "alarm_clock"]
        """
        url = f"{self.server}/{self.topic}"
        headers = {
            "Title": title,
            "Priority": priority,
            "Tags": ",".join(tags or ["bus", "alarm_clock"]),
        }

        logger.debug("Sending notification to %s", url)
        try:
            resp = self.session.post(url, data=message.encode("utf-8"), headers=headers, timeout=10)
            resp.raise_for_status()
            logger.info("Notification sent successfully (status %s)", resp.status_code)
        except requests.RequestException as e:
            raise RuntimeError(f"Failed to send notification: {e}") from e


def format_bus_message(predictions: list[dict], stop_id: str = "29601") -> str:
    """
    Format a list of bus predictions into a human-readable notification body.
    """
    if not predictions:
        return f"No upcoming Route 114 buses found at stop {stop_id}.\nCheck njtransit.com for service alerts."

    lines = []
    for p in predictions:
        mins = p["minutes_away"]
        time_str = p["predicted_time"].strftime("%-I:%M %p")

        if mins == 0:
            countdown = "Due now"
        elif mins == 1:
            countdown = "1 min"
        else:
            countdown = f"{mins} min"

        delayed_flag = " [DELAYED]" if p["delayed"] else ""
        lines.append(f"  {time_str}  ({countdown}){delayed_flag}")

    stop_name = predictions[0]["stop_name"]
    dest = predictions[0]["destination"]
    header = f"Next Route 114 buses from {stop_name} → {dest}:"
    return header + "\n" + "\n".join(lines)
