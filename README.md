# SpaceX Launch Market Analysis

A Python and SQL data pipeline that collects and analyzes 1,763 orbital launches from 2018 to 2026, measuring SpaceX's share of the global launch market, how much of it comes from Starlink, how it compares with China, and how often it launches for rival constellations.

## Findings

1. **SpaceX's growth is almost entirely Starlink.** SpaceX went from 18.6% of the world's orbital launches in 2018 to 50.9% in 2025. Excluding Starlink, its share stayed between 10% and 19% every year. Starlink made up 122 of SpaceX's 165 launches in 2025 (74%), up from 2 of 13 in 2019.
2. **Orbital launch is a two-player market.** SpaceX and China together flew about 78 to 80% of all orbital launches each year from 2024 to 2026. China out-launched SpaceX every year through 2022. SpaceX has led since 2023.
3. **SpaceX launches its competitors.** Since 2022, SpaceX has flown 13 launches for rival broadband constellations, including 6 for OneWeb, 4 for Amazon Leo, and 3 for AST SpaceMobile's BlueBird.

![SpaceX share of orbital launches, with and without Starlink](spacex_starlink.png)

![Share of global orbital launches by player](market_share.png)

## Data

- **Source:** [Launch Library 2 API](https://thespacedevs.com/llapi) by The Space Devs
- **Scope:** 1,763 completed orbital launch attempts from 2018-01-08 to 2026-12-21

## Project structure

| File | Step | What it does |
|---|---|---|
| `fetch.py` | Extract | Pulls every launch since 2018, paging through the API 100 launches at a time and pausing between requests to stay under its 15-requests-per-hour limit. Saves `raw_launches.json`. |
| `transform.py` | Transform | Keeps the fields needed for the analysis, fills in missing mission and pad data, and drops launches that have not flown yet or were suborbital. Saves `clean_launches.json`. |
| `load.py` | Load | Writes the cleaned rows into a SQLite database (`launches.db`), keyed on the API's launch ID so re-runs do not create duplicates. |
| `analyze.py` | Analyze | Answers each question with SQL and pandas, prints the results, and saves both charts. |

## Definitions

- **Launch:** an orbital launch attempt with a recorded outcome (success or failure).
- **Starlink launch:** a mission with "Starlink" in its name. Starshield, SpaceX's government variant, is excluded.
- **China:** launches from pads located in China, across all Chinese providers.
- **Competitor launch:** a SpaceX launch whose name includes OneWeb, Amazon Leo, Kuiper, or BlueBird.

## Limitations

- Starlink launches fell from 122 in 2025 to 87 in 2026. Some of that may reflect constellation launches shifting to classified missions (USSF and NROL), which this analysis cannot identify as Starshield from launch names alone.
- 2026 data runs through 2026-12-21.

## Run it

```bash
pip3 install requests pandas matplotlib
python3 fetch.py      # about 75 minutes because of the API rate limit
python3 transform.py
python3 load.py
python3 analyze.py
```

## Tools

Python, SQL, SQLite, pandas, matplotlib
