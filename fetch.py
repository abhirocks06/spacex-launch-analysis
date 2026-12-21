import requests
import json

url = "https://lldev.thespacedevs.com/2.3.0/launches/previous/?limit=100"

all_launches = []

# Fetch every page (API returns 100 max launches per request)
while url is not None:
    response = requests.get(url)
    data = response.json()
    all_launches.extend(data["results"])
    url = data["next"]

with open("raw_launches.json", "w") as f:
    json.dump(all_launches, f, indent=2)