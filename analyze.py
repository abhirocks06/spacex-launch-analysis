import sqlite3
import pandas as pd

# Table formatting
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

conn = sqlite3.connect("launches.db")


def run(title, sql):
    """Run a query and print the result under a title."""
    print("\n" + title)
    print(pd.read_sql_query(sql, conn))


# Finding 1: SpaceX share of global launches, with and without Starlink
run("SpaceX share of orbital launches, with and without Starlink", """
    SELECT
        year,
        COUNT(*) AS total,
        SUM(provider = 'SpaceX') AS spacex,
        SUM(provider = 'SpaceX' AND is_starlink = 0) AS spacex_non_starlink,
        ROUND(100.0 * SUM(provider = 'SpaceX') / COUNT(*), 1) AS spacex_pct,
        ROUND(100.0 * SUM(provider = 'SpaceX' AND is_starlink = 0) / COUNT(*), 1) AS spacex_non_starlink_pct
    FROM launches
    GROUP BY year
""")

# Finding 2: Starlink launches per year
run("Starlink launches per year", """
    SELECT year, SUM(is_starlink) AS starlink_launches
    FROM launches
    GROUP BY year
""")

# Finding 3: SpaceX vs. China
run("SpaceX vs. China", """
    SELECT
        year,
        COUNT(*) AS total,
        SUM(provider = 'SpaceX') AS spacex,
        SUM(country = 'China') AS china,
        ROUND(100.0 * SUM(provider = 'SpaceX') / COUNT(*), 1) AS spacex_pct,
        ROUND(100.0 * SUM(country = 'China') / COUNT(*), 1) AS china_pct
    FROM launches
    GROUP BY year
""")

# Finding 4: SpaceX launches for broadband competitors
run("SpaceX launches for broadband competitors", """
    SELECT year, name
    FROM launches
    WHERE provider = 'SpaceX'
      AND (name LIKE '%Amazon Leo%' OR name LIKE '%Kuiper%'
           OR name LIKE '%OneWeb%' OR name LIKE '%BlueBird%')
    ORDER BY date
""")

# Finding 5: Failure rate by provider (20+ launches)
run("Failure rate by provider", """
    SELECT
        provider,
        COUNT(*) AS launches,
        SUM(status = 'Failure') AS failures,
        ROUND(100.0 * SUM(status = 'Failure') / COUNT(*), 1) AS failure_pct
    FROM launches
    GROUP BY provider
    HAVING COUNT(*) >= 20
    ORDER BY launches DESC
""")