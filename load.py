import json
import sqlite3

conn = sqlite3.connect("launches.db")

conn.execute ( """

    CREATE TABLE IF NOT EXISTS launches (
            id TEXT PRIMARY KEY,
            date TEXT,
            year int,
            name TEXT,
            provider TEXT,
            status TEXT,
            orbit TEXT,
            country TEXT,
            is_starlink int
        ) """
)

with open("clean_launches.json", "r") as f:
    launches = json.load(f)

for launch in launches:
    conn.execute ( """

        INSERT OR REPLACE INTO launches (id, date, year, name, provider, status, orbit, country, is_starlink)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    
    """, 
    
   [launch["id"], launch["date"], launch["year"], launch["name"], launch["provider"], launch["status"], launch["orbit"], launch["country"], launch["is_starlink"]]          
    ) 

conn.commit()