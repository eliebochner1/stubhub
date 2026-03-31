"""
Scheduler: runs the bus-check job at a configurable time every day.

Default: 6:00 AM in the configured timezone (America/New_York for NJ/NYC).
"""

import logging
import signal
import sys
import time

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from config import Config
from job import run_bus_alert

logger = logging.getLogger(__name__)


def _shutdown(signum, frame):
    logger.info("Received signal %s, shutting down.", signum)
    sys.exit(0)


def start_scheduler(config: Config) -> None:
    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    scheduler = BlockingScheduler(timezone=config.timezone)

    hour, minute = config.alert_time_hhmm.split(":")
    trigger = CronTrigger(hour=int(hour), minute=int(minute), timezone=config.timezone)

    scheduler.add_job(
        run_bus_alert,
        trigger=trigger,
        args=[config],
        id="bus_alert",
        name=f"Route 114 alert at {config.alert_time_hhmm}",
        misfire_grace_time=300,  # allow 5-minute late start
    )

    logger.info(
        "Scheduler started. Bus alert will fire daily at %s %s.",
        config.alert_time_hhmm,
        config.timezone,
    )

    # Optionally send a test notification on startup so you can confirm setup works.
    if config.send_test_on_startup:
        logger.info("Sending startup test notification…")
        run_bus_alert(config, test_mode=True)

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")
