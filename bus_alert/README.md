# Bus Alert — NJ Transit Route 114 iPhone Notifications

Sends you a daily iPhone push notification at 6 AM with the next upcoming
Route 114 buses from **Stop 29601 (Nelson Rd → Port Authority, NYC)**.

No Apple Developer account needed. Uses the free [ntfy](https://ntfy.sh) app.

---

## iPhone Setup (one-time, ~2 minutes)

1. Install **[ntfy](https://apps.apple.com/us/app/ntfy/id1625396347)** on your iPhone — it's free.
2. Open the app → tap **"+"** → type in a topic name you make up
   (e.g. `bus-alerts-abc123` — treat it like a password, don't share it).
3. Make sure notifications are enabled for the ntfy app in iPhone Settings.
4. That's it for the phone. You'll use this same topic name in the server config.

---

## Server / Backend Setup

### Option A — Docker Compose (recommended)

```bash
# 1. Clone / copy this directory to your server
cd bus_alert

# 2. Create your config file
cp .env.example .env
# Edit .env — at minimum, set NTFY_TOPIC to match what you entered in the iPhone app

# 3. (Optional) Get a free NJ Transit API key for more reliable data:
#    Register at https://developer.njtransit.com → My Dashboard → Add Application
#    Then set NJT_API_KEY= in your .env

# 4. Build and start
docker compose up -d

# 5. Confirm it's working — send a test notification right now:
docker compose exec bus-alert python main.py --test
```

### Option B — Run directly with Python 3.12+

```bash
cd bus_alert
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit NTFY_TOPIC at minimum

# Send a test notification
python main.py --test

# Start the scheduler (runs forever, fires at 6 AM daily)
python main.py
```

---

## Where to host the backend

You only need a small always-on machine. Free or cheap options:

| Option | Cost | Notes |
|---|---|---|
| **Raspberry Pi** at home | $0 ongoing | Ideal; always on, uses ~2W |
| **Railway.app** | Free tier | Easy Docker deploy |
| **Render.com** | Free tier | Background workers |
| **Fly.io** | Free tier | Docker-based |
| **Any $4/mo VPS** (Hetzner, DigitalOcean) | ~$4/mo | Full control |

---

## Configuration reference

| Variable | Default | Description |
|---|---|---|
| `NTFY_TOPIC` | *(required)* | Your ntfy topic name |
| `NTFY_SERVER` | `https://ntfy.sh` | ntfy server URL |
| `NTFY_TOKEN` | *(empty)* | ntfy access token (for private topics) |
| `NJT_API_KEY` | *(empty)* | NJ Transit BusTime API key |
| `BUS_STOP_ID` | `29601` | NJT stop to monitor |
| `BUS_ROUTE` | `114` | Route number |
| `MAX_PREDICTIONS` | `5` | Buses to show per notification |
| `ALERT_TIME` | `06:00` | Daily alert time (24-hour HH:MM) |
| `TIMEZONE` | `America/New_York` | IANA timezone |
| `SEND_TEST_ON_STARTUP` | `false` | Send test notification on launch |
| `LOG_LEVEL` | `INFO` | Log verbosity |

---

## What the notification looks like

```
Route 114 Bus Alert
────────────────────────────────
Next Route 114 buses from NELSON RD + SOUTH PKWY → PORT AUTHORITY:
   6:08 AM  (8 min)
   6:23 AM  (23 min)
   6:41 AM  (41 min)
   6:58 AM  (58 min)
   7:14 AM  (74 min)
```

If a bus is delayed, it will show `[DELAYED]` next to that entry.

---

## CLI commands

```bash
python main.py            # Start scheduler — runs forever, fires at ALERT_TIME daily
python main.py --now      # Fetch buses and send notification immediately, then exit
python main.py --test     # Same but prefixes title with [TEST]
```
