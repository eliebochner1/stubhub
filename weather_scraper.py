#!/usr/bin/env python3
"""
NWS Weather Scraper
Fetches hourly observations for Newark, NJ (KEWR) and Los Angeles, CA (KLAX)
and generates an HTML file with a temperature line chart for each station.
"""

import json
import sys
from datetime import datetime, timezone

import requests

STATIONS = {
    "Newark, NJ": "KEWR",
    "Los Angeles, CA": "KLAX",
}

NWS_HEADERS = {
    "User-Agent": "nws-weather-scraper/1.0 (github.com/eliebochner1/stubhub)",
    "Accept": "application/geo+json",
}

OUTPUT_FILE = "weather_chart.html"
OBSERVATION_LIMIT = 72  # ~3 days of hourly readings


def fetch_observations(station_id: str) -> list[dict]:
    """Return a list of {time, temp_f} dicts for the given station, newest-first."""
    url = f"https://api.weather.gov/stations/{station_id}/observations"
    params = {"limit": OBSERVATION_LIMIT}

    print(f"  Fetching {station_id} from {url} …")
    response = requests.get(url, headers=NWS_HEADERS, params=params, timeout=20)
    response.raise_for_status()

    features = response.json().get("features", [])
    readings = []
    for feature in features:
        props = feature.get("properties", {})
        temp_c = props.get("temperature", {}).get("value")
        timestamp = props.get("timestamp")
        if temp_c is None or timestamp is None:
            continue
        temp_f = round(temp_c * 9 / 5 + 32, 1)
        dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        readings.append({"time": dt, "temp_f": temp_f})

    # Sort ascending by time
    readings.sort(key=lambda r: r["time"])
    return readings


def build_chart_series(all_data: dict[str, list[dict]]) -> tuple[list[str], list[dict]]:
    """Build shared time labels and per-station datasets for Chart.js."""
    # Collect every unique timestamp across all stations
    all_times = sorted(
        {r["time"] for readings in all_data.values() for r in readings}
    )
    labels = [t.astimezone(timezone.utc).strftime("%m/%d %H:%M UTC") for t in all_times]

    colors = [
        ("rgba(59,130,246,1)", "rgba(59,130,246,0.15)"),   # blue  – Newark
        ("rgba(239,68,68,1)",  "rgba(239,68,68,0.15)"),    # red   – Los Angeles
    ]

    datasets = []
    for idx, (station_name, readings) in enumerate(all_data.items()):
        time_to_temp = {r["time"]: r["temp_f"] for r in readings}
        data_points = [time_to_temp.get(t) for t in all_times]  # None gaps stay null
        border, bg = colors[idx % len(colors)]
        datasets.append(
            {
                "label": station_name,
                "data": data_points,
                "borderColor": border,
                "backgroundColor": bg,
                "fill": True,
                "tension": 0.3,
                "pointRadius": 2,
                "spanGaps": True,
            }
        )

    return labels, datasets


HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NWS Temperature – Newark &amp; Los Angeles</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4/dist/chart.umd.min.js"></script>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: system-ui, -apple-system, sans-serif;
      background: #f1f5f9;
      color: #1e293b;
      padding: 2rem;
    }}
    h1 {{ font-size: 1.5rem; margin-bottom: 0.25rem; }}
    p.subtitle {{ color: #64748b; font-size: 0.9rem; margin-bottom: 1.5rem; }}
    .card {{
      background: #fff;
      border-radius: 12px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.08);
      padding: 1.5rem;
      max-width: 1100px;
    }}
    canvas {{ width: 100% !important; }}
  </style>
</head>
<body>
  <h1>NWS Hourly Temperature</h1>
  <p class="subtitle">Generated {generated_utc} UTC &nbsp;|&nbsp; Source: api.weather.gov</p>
  <div class="card">
    <canvas id="tempChart"></canvas>
  </div>
  <script>
    const labels   = {labels_json};
    const datasets = {datasets_json};

    new Chart(document.getElementById('tempChart'), {{
      type: 'line',
      data: {{ labels, datasets }},
      options: {{
        responsive: true,
        interaction: {{ mode: 'index', intersect: false }},
        plugins: {{
          legend: {{ position: 'top' }},
          tooltip: {{
            callbacks: {{
              label: ctx => ` ${{ctx.dataset.label}}: ${{ctx.parsed.y ?? 'N/A'}} °F`
            }}
          }}
        }},
        scales: {{
          x: {{
            ticks: {{
              maxTicksLimit: 24,
              maxRotation: 45,
              font: {{ size: 11 }}
            }},
            grid: {{ color: '#e2e8f0' }}
          }},
          y: {{
            title: {{ display: true, text: 'Temperature (°F)' }},
            grid: {{ color: '#e2e8f0' }}
          }}
        }}
      }}
    }});
  </script>
</body>
</html>
"""


def generate_html(labels: list[str], datasets: list[dict], output_path: str) -> None:
    generated_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    html = HTML_TEMPLATE.format(
        generated_utc=generated_utc,
        labels_json=json.dumps(labels),
        datasets_json=json.dumps(datasets, indent=4),
    )
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)


def main() -> None:
    print("NWS Weather Scraper")
    print("===================")

    all_data: dict[str, list[dict]] = {}
    for station_name, station_id in STATIONS.items():
        print(f"\n[{station_name}]")
        try:
            readings = fetch_observations(station_id)
            if not readings:
                print(f"  WARNING: no temperature readings returned for {station_id}")
            else:
                print(f"  Got {len(readings)} observations "
                      f"({readings[0]['time'].strftime('%Y-%m-%d %H:%M')} → "
                      f"{readings[-1]['time'].strftime('%Y-%m-%d %H:%M')} UTC)")
            all_data[station_name] = readings
        except requests.HTTPError as exc:
            print(f"  ERROR fetching {station_id}: {exc}", file=sys.stderr)
            sys.exit(1)

    print(f"\nBuilding chart …")
    labels, datasets = build_chart_series(all_data)

    print(f"Writing {OUTPUT_FILE} …")
    generate_html(labels, datasets, OUTPUT_FILE)
    print(f"Done! Open {OUTPUT_FILE} in a browser to view the chart.")


if __name__ == "__main__":
    main()
