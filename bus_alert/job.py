"""
The actual bus-alert job: fetch predictions and send iPhone notification.
"""

import logging

from config import Config
from njt_client import NJTClient
from notifier import Notifier, format_bus_message

logger = logging.getLogger(__name__)


def run_bus_alert(config: Config, test_mode: bool = False) -> None:
    """
    Fetch upcoming Route 114 arrivals at the configured stop and push an
    iPhone notification via ntfy.

    test_mode: If True, prepends "[TEST]" to the notification title.
    """
    logger.info(
        "Running bus alert for route %s at stop %s%s",
        config.route,
        config.stop_id,
        " (TEST)" if test_mode else "",
    )

    client = NJTClient(api_key=config.njt_api_key)
    notifier = Notifier(
        topic=config.ntfy_topic,
        server=config.ntfy_server,
        token=config.ntfy_token,
    )

    try:
        predictions = client.get_predictions(
            stop_id=config.stop_id,
            route=config.route,
            max_results=config.max_predictions,
        )
    except RuntimeError as e:
        logger.error("Could not fetch bus data: %s", e)
        # Send an error notification so you know something went wrong.
        notifier.send(
            message=f"Could not fetch bus data: {e}",
            title="Bus Alert ERROR",
            priority="default",
            tags=["warning"],
        )
        return

    message = format_bus_message(predictions, stop_id=config.stop_id)
    title = "Route 114 Bus Alert"
    if test_mode:
        title = f"[TEST] {title}"

    logger.info("Sending notification:\n%s", message)
    notifier.send(message=message, title=title)
    logger.info("Done.")
