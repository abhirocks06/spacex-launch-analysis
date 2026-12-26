import requests
import json
import time

url = "https://ll.thespacedevs.com/2.3.0/launches/previous/?limit=100&net__gte=2018-01-01&include_suborbital=false"

all_launches = []

# Fetch every page (API returns 100 max launches per request)
while url is not None:
    response = requests.get(url)
    if response.status_code != 200:
        print("Request failed with status", response.status_code)
        break
    data = response.json()
    all_launches.extend(data["results"])
    url = data["next"]
    print(len(all_launches))
    # Wait ~4 minutes between requests to stay under the 15/hour rate limit
    time.sleep(250)

with open("raw_launches.json", "w") as f:
    json.dump(all_launches, f, indent=2)