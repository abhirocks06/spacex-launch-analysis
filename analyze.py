import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Table formatting
pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", None)
pd.set_option("display.width", None)

conn = sqlite3.connect("launches.db")


def run(title, sql):
    """Run a query and print the result under a title."""
    print("\n" + title)
    print(pd.read_sql_query(sql, conn))


# 1. Is the market growing?
run("Total orbital launches per year", """
    SELECT year, COUNT(*) AS total
    FROM launches
    GROUP BY year
    ORDER BY year
""")

# 2a. Who launches the most?
run("Top 10 providers, all years", """
    SELECT provider, COUNT(*) AS total
    FROM launches
    GROUP BY provider
    ORDER BY total DESC
    LIMIT 10
""")

# 2b. Launches per year by main provider
run("Launches per year by main provider", """
    SELECT
        year,
        SUM(provider = 'SpaceX') AS spacex,
        SUM(provider LIKE 'China Aerospace Science and Technology%') AS casc,
        SUM(provider = 'Rocket Lab') AS rocket_lab,
        SUM(provider != 'SpaceX'
            AND provider NOT LIKE 'China Aerospace Science and Technology%'
            AND provider != 'Rocket Lab') AS everyone_else
    FROM launches
    GROUP BY year
    ORDER BY year
""")

# 2c. Which launch site countries grew the most? (5+ launches in either year)
run("Launch site country growth, 2018 vs. 2025", """
    SELECT
        country,
        SUM(year = 2018) AS launches_2018,
        SUM(year = 2025) AS launches_2025,
        SUM(year = 2025) - SUM(year = 2018) AS growth
    FROM launches
    GROUP BY country
    HAVING SUM(year = 2018) >= 5 OR SUM(year = 2025) >= 5
    ORDER BY growth DESC
""")

# 3. SpaceX share of global launches, with and without Starlink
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
    ORDER BY year
""")

run("Starlink launches per year", """
    SELECT year, SUM(is_starlink) AS starlink_launches
    FROM launches
    GROUP BY year
    ORDER BY year
""")

# 4. Without SpaceX, is the market still growing?
run("Total vs. non-SpaceX launches per year", """
    SELECT
        year,
        COUNT(*) AS total,
        SUM(provider = 'SpaceX') AS spacex,
        SUM(provider != 'SpaceX') AS non_spacex
    FROM launches
    GROUP BY year
    ORDER BY year
""")

# 5. U.S. vs. China
run("U.S. vs. China launches per year", """
    SELECT
        year,
        COUNT(*) AS total,
        SUM(country = 'United States of America') AS us,
        SUM(country = 'China') AS china,
        ROUND(100.0 * SUM(country = 'United States of America') / COUNT(*), 1) AS us_pct,
        ROUND(100.0 * SUM(country = 'China') / COUNT(*), 1) AS china_pct,
        ROUND(100.0 * SUM(country IN ('United States of America', 'China')) / COUNT(*), 1) AS combined_pct
    FROM launches
    GROUP BY year
    ORDER BY year
""")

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
    ORDER BY year
""")

# 6. Where are launches going?
run("Low Earth orbit vs. other orbits per year", """
    SELECT
        year,
        COUNT(*) AS total,
        SUM(orbit = 'Low Earth Orbit') AS leo,
        SUM(orbit != 'Low Earth Orbit') AS other_orbits,
        ROUND(100.0 * SUM(orbit = 'Low Earth Orbit') / COUNT(*), 1) AS leo_pct
    FROM launches
    GROUP BY year
    ORDER BY year
""")

# 7. How reliable are providers? (20+ launches)
run("Failure rate by provider", """
    SELECT
        provider,
        COUNT(*) AS launches,
        SUM(status = 'Failure') AS failures,
        ROUND(100.0 * SUM(status = 'Failure') / COUNT(*), 1) AS failure_pct
    FROM launches
    GROUP BY provider
    HAVING COUNT(*) >= 20
    ORDER BY failure_pct DESC
""")

# Chart: market growth with and without SpaceX
growth_df = pd.read_sql_query("""
    SELECT
        year,
        COUNT(*) AS total,
        SUM(provider != 'SpaceX') AS non_spacex
    FROM launches
    GROUP BY year
    ORDER BY year
""", conn)

plt.figure(figsize=(9, 5))
plt.plot(growth_df["year"], growth_df["total"], marker="o", label="All launches")
plt.plot(growth_df["year"], growth_df["non_spacex"], marker="o", label="Excluding SpaceX")
plt.title("Global orbital launches per year, with and without SpaceX")
plt.ylabel("Orbital launches")
plt.ylim(bottom=0)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("market_growth.png", dpi=200)
plt.close()

# Chart: SpaceX share of global launches, with and without Starlink
spacex_df = pd.read_sql_query("""
    SELECT
        year,
        ROUND(100.0 * SUM(provider = 'SpaceX') / COUNT(*), 1) AS spacex_pct,
        ROUND(100.0 * SUM(provider = 'SpaceX' AND is_starlink = 0) / COUNT(*), 1) AS non_starlink_pct
    FROM launches
    GROUP BY year
    ORDER BY year
""", conn)

plt.figure(figsize=(9, 5))
plt.plot(spacex_df["year"], spacex_df["spacex_pct"], marker="o", label="All SpaceX launches")
plt.plot(spacex_df["year"], spacex_df["non_starlink_pct"], marker="o", label="SpaceX excluding Starlink")
plt.fill_between(spacex_df["year"], spacex_df["non_starlink_pct"], spacex_df["spacex_pct"], alpha=0.15, label="Starlink")

plt.title("SpaceX's growth in launch share is almost entirely Starlink")
plt.ylabel("Share of orbital launches (%)")
plt.ylim(0, 60)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("spacex_starlink.png", dpi=200)
plt.close()

# Chart: global orbital launch market by player
market_df = pd.read_sql_query("""
    SELECT
        year,
        100.0 * SUM(provider = 'SpaceX' AND is_starlink = 1) / COUNT(*) AS starlink,
        100.0 * SUM(provider = 'SpaceX' AND is_starlink = 0) / COUNT(*) AS spacex_other,
        100.0 * SUM(country = 'China') / COUNT(*) AS china,
        100.0 * SUM(provider != 'SpaceX' AND country != 'China') / COUNT(*) AS rest_of_world
    FROM launches
    GROUP BY year
    ORDER BY year
""", conn)

plt.figure(figsize=(10, 5))
plt.stackplot(
    market_df["year"],
    market_df["starlink"],
    market_df["spacex_other"],
    market_df["china"],
    market_df["rest_of_world"],
    labels=["SpaceX: Starlink", "SpaceX: other customers", "China", "Rest of world"],
    alpha=0.85
)

plt.title("Share of global orbital launches by player, 2018 to 2026")
plt.ylabel("Share of orbital launches (%)")
plt.ylim(0, 100)
plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
plt.tight_layout()
plt.savefig("market_share.png", dpi=200, bbox_inches="tight")
plt.close()

conn.close()