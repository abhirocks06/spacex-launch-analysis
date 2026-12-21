import requests
import json

url = "https://lldev.thespacedevs.com/2.3.0/launches/previous/?limit=5"

response = requests.get(url)

data = response.json()

with open("raw_launches.json", "w") as f:
    json.dump(data, f, indent=2)