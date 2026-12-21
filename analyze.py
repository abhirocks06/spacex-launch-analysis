import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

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

# Chart: SpaceX share of global launches, with and without Starlink
spacex_df = pd.read_sql_query("""
    SELECT
        year,
        ROUND(100.0 * SUM(provider = 'SpaceX') / COUNT(*), 1) AS spacex_pct,
        ROUND(100.0 * SUM(provider = 'SpaceX' AND is_starlink = 0) / COUNT(*), 1) AS non_starlink_pct
    FROM launches
    GROUP BY year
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