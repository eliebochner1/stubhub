#!/usr/bin/env python3
"""
Bus Alert — daily iPhone push notifications for NJ Transit Route 114.

Usage:
    python main.py              # Start the scheduler (runs forever)
    python main.py --now        # Send a notification immediately and exit
    python main.py --test       # Send a [TEST] notification immediately and exit
"""

import argparse
import logging
import sys

from config import Config
from job import run_bus_alert
from scheduler import start_scheduler


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="NJ Transit Route 114 iPhone alert service")
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--now",
        action="store_true",
        help="Fetch buses and send a notification right now, then exit",
    )
    group.add_argument(
        "--test",
        action="store_true",
        help="Send a [TEST] notification right now, then exit",
    )
    args = parser.parse_args()

    config = Config()
    setup_logging(config.log_level)
    logger = logging.getLogger(__name__)

    logger.info("Bus Alert starting up.")
    logger.info("  Stop:    %s", config.stop_id)
    logger.info("  Route:   %s", config.route)
    logger.info("  Alert:   %s %s", config.alert_time_hhmm, config.timezone)
    logger.info("  ntfy:    %s/%s", config.ntfy_server, config.ntfy_topic)

    if args.now:
        run_bus_alert(config, test_mode=False)
    elif args.test:
        run_bus_alert(config, test_mode=True)
    else:
        start_scheduler(config)


if __name__ == "__main__":
    main()
