"""
NJ Transit BusTime API client for real-time bus arrivals.

Fetches predictions for Route 114 at Stop 29601 (Nelson Rd → Port Authority NYC).
API docs: https://mybusnow.njtransit.com/bustime/apidoc/
"""

import logging
import os
from datetime import datetime

import requests

logger = logging.getLogger(__name__)

BUSTIME_BASE = "https://mybusnow.njtransit.com/bustime/api/v3"
DEFAULT_STOP = "29601"
DEFAULT_ROUTE = "114"
MAX_PREDICTIONS = 5


class NJTClient:
    def __init__(self, api_key: str | None = None):
        """
        api_key: BusTime API key from developer.njtransit.com (free registration).
                 If not provided, uses the keyless endpoint (unofficial, may break).
        """
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "bus-alert/1.0"})

    def get_predictions(
        self,
        stop_id: str = DEFAULT_STOP,
        route: str = DEFAULT_ROUTE,
        max_results: int = MAX_PREDICTIONS,
    ) -> list[dict]:
        """
        Returns a list of upcoming arrival predictions, sorted by arrival time.

        Each dict contains:
          - route (str): Route number
          - destination (str): Headsign / destination
          - predicted_time (datetime): Predicted arrival datetime
          - minutes_away (int): Minutes until arrival (0 = "Due")
          - delayed (bool): Whether the bus is marked as delayed
          - stop_name (str): Stop name
        """
        params = {
            "stpid": stop_id,
            "rt": route,
            "top": max_results,
            "format": "json",
        }
        if self.api_key:
            params["key"] = self.api_key

        url = f"{BUSTIME_BASE}/getpredictions"
        logger.debug("Fetching predictions from %s with params %s", url, params)

        try:
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
        except requests.RequestException as e:
            raise RuntimeError(f"Failed to fetch bus predictions: {e}") from e

        data = resp.json()
        bt = data.get("bustime-response", {})

        # API returns an "error" key when no buses are found or route is bad
        if "error" in bt:
            errors = bt["error"]
            if isinstance(errors, list):
                msg = "; ".join(e.get("msg", str(e)) for e in errors)
            else:
                msg = str(errors)
            logger.warning("BusTime API error: %s", msg)
            return []

        raw = bt.get("prd", [])
        if not isinstance(raw, list):
            raw = [raw]

        predictions = []
        for p in raw:
            try:
                prd_time = datetime.strptime(p["prdtm"], "%Y%m%d %H:%M")
                minutes = p.get("prdctdn", "0")
                if minutes == "DUE":
                    minutes = 0
                else:
                    minutes = int(minutes)

                predictions.append(
                    {
                        "route": p.get("rt", route),
                        "destination": p.get("des", "Port Authority"),
                        "predicted_time": prd_time,
                        "minutes_away": minutes,
                        "delayed": bool(p.get("dly", False)),
                        "stop_name": p.get("stpnm", f"Stop {stop_id}"),
                    }
                )
            except (KeyError, ValueError) as e:
                logger.warning("Could not parse prediction %s: %s", p, e)

        predictions.sort(key=lambda x: x["predicted_time"])
        return predictions
