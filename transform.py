import json

with open("raw_launches.json", "r") as f:
    data = json.load(f)

clean_launches = []

for launch in data:

    # Some launches have no mission data; label their orbit Unknown
    if launch["mission"] is not None and launch["mission"]["orbit"] is not None:
        orbit = launch["mission"]["orbit"]["name"]
    else:
        orbit = "Unknown"

    # Country comes from the launch pad's location
    if launch["pad"] is not None and launch["pad"]["country"] is not None:
        country = launch["pad"]["country"]["name"]
    else:
        country = "Unknown"
    
    row = {
        "id": launch["id"],
        "date": launch["net"],
        "year": int(launch["net"][0:4]),
        "name": launch["name"],
        "provider": launch["launch_service_provider"]["name"],
        "status": launch["status"]["abbrev"],
        "orbit": orbit,
        "country": country,
        "is_starlink": "Starlink" in launch["name"]

    }

    # Keep only completed orbital launches
    if row["status"] in ["Success","Failure"] and row["orbit"] != "Suborbital":
        clean_launches.append(row)


with open("clean_launches.json", "w") as f:
    json.dump(clean_launches, f, indent=2)