import json
import os

import requests

SENSOR_ID = 12235047
url = f"https://api.openaq.org/v3/sensors/{SENSOR_ID}/hours"

api_key = os.environ["OPENAQ_API_KEY"]

params = {
    "datetime_from": "2026-12-17T00:00:00Z",
    "datetime_to": "2026-12-24T00:00:00Z",
    "limit": 1000,
}

response = requests.get(url, headers={"X-API-Key": api_key}, params=params, timeout=30)
response.raise_for_status()

results = response.json()["results"]
print(f"Got {len(results)} of 168 hours")

if results:
    print(json.dumps(results[0], indent=2))