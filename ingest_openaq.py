import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

SENSOR_ID = 12235047  # replace with the pm25 sensor ID from check_gaps.py

now = datetime.now(timezone.utc)
params = {
    "datetime_from": (now - timedelta(days=8)).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "datetime_to": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    "limit": 1000,
}

response = requests.get(
    f"https://api.openaq.org/v3/sensors/{SENSOR_ID}/hours",
    headers={"X-API-Key": os.environ["OPENAQ_API_KEY"]},
    params=params,
    timeout=60,
)
response.raise_for_status()

folder = Path("data/raw/openaq") / f"ingest_date={date.today()}"
folder.mkdir(parents=True, exist_ok=True)
(folder / "delhi_pm25.json").write_text(response.text, encoding="utf-8")

print(f"Saved {len(response.json()['results'])} hours")