import json
import os
import requests
id=6929
url=f"https://api.openaq.org/v3/locations/{id}"
api_key=os.environ["OPENAQ_API_KEY"]
response=requests.get(url, headers={"X-API-Key": api_key}, timeout=30)
response.raise_for_status()
print(json.dumps(response.json(), indent=2))
