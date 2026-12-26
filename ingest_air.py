import time
from datetime import date
from pathlib import Path

import requests

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

CITIES = {
    "delhi": (28.61, 77.21),
    "mumbai": (19.08, 72.88),
    "lucknow": (26.85, 80.95),
    "kolkata": (22.57, 88.36),
    "chennai": (13.08, 80.27),
    "bengaluru": (12.97, 77.59),
    "hyderabad": (17.39, 78.49),
    "ahmedabad": (23.02, 72.57),
    "pune": (18.52, 73.86),
    "jaipur": (26.91, 75.79),
}

folder = Path("data/raw/air_quality") / f"ingest_date={date.today()}"
folder.mkdir(parents=True, exist_ok=True)

failed = []

for city, (latitude, longitude) in CITIES.items():
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "pm2_5,pm10,nitrogen_dioxide,sulphur_dioxide,carbon_monoxide,ozone,us_aqi",
        "past_days": 7,
        "forecast_days": 0,
        "timezone": "Asia/Kolkata",
    }

    for attempt in range(1, 4):
        try:
            response = requests.get(URL, params=params, timeout=30)
            response.raise_for_status()
            (folder / f"{city}.json").write_text(response.text, encoding="utf-8")
            print(f"{city}: saved")
            break
        except requests.RequestException as error:
            print(f"{city}: attempt {attempt} failed ({error})")
            if attempt < 3:
                time.sleep(5)
    else:
        failed.append(city)

if failed:
    raise SystemExit(f"Failed cities: {', '.join(failed)}")

print("All cities saved")