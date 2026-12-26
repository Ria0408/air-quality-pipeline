import time
from datetime import date, timedelta
from pathlib import Path

import requests

from cities import CITIES

end = date.today() - timedelta(days=6)
start = end - timedelta(days=1095)

SOURCES = {
    "weather": (
        "https://archive-api.open-meteo.com/v1/archive",
        "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m",
    ),
    "air_quality": (
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        "pm2_5,pm10,nitrogen_dioxide,sulphur_dioxide,carbon_monoxide,ozone,us_aqi",
    ),
}

for source, (url, variables) in SOURCES.items():
    # An old label, so newer daily files win when hours overlap
    folder = Path("data/raw") / source / "ingest_date=2000-01-01"
    folder.mkdir(parents=True, exist_ok=True)

    for city, (latitude, longitude) in CITIES.items():
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": variables,
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "timezone": "Asia/Kolkata",
        }
        for attempt in range(1, 6):
            try:
                response = requests.get(url, params=params, timeout=120)
                response.raise_for_status()
                break
            except requests.RequestException as error:
                print(f"{source} {city}: attempt {attempt} failed ({error})")
                if attempt == 5:
                    raise
                time.sleep(30 * attempt)
        (folder / f"{city}.json").write_text(response.text, encoding="utf-8")
        print(f"{source} {city}: saved")
        time.sleep(10)  # go easy on the free API