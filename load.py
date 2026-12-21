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
        is_starlink int
    ) """
) 