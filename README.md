# Orbital Launch Market Analysis

A Python and SQL data pipeline that collects and analyzes 1,763 orbital launches from 2018 to 2026, measuring how fast the global launch market is growing, who is driving that growth, and how much of it comes from SpaceX.

## Findings

1. **The launch market nearly tripled.** Orbital launches rose from 113 in 2018 to 324 in 2025. Most of the growth went to low Earth orbit, which rose from 27% of launches in 2018 to 64% in 2025.
2. **SpaceX supplied about two-thirds of the growth.** Of the 211 additional launches in 2025 compared with 2018, SpaceX flew 144. Launches by everyone else rose 73% (92 to 159), but stayed flat at about 125 a year from 2022 to 2024.
3. **SpaceX's growth is almost entirely Starlink.** SpaceX went from 18.6% of the world's orbital launches in 2018 to 50.9% in 2025. Excluding Starlink, its share stayed between 10% and 19% every year. Starlink made up 122 of SpaceX's 165 launches in 2025 (74%).
4. **Outside SpaceX, growth came from two providers.** China Aerospace Science and Technology Corporation (CASC) rose from 37 to 69 launches and Rocket Lab from 3 to 18 between 2018 and 2025. All other providers combined grew from 52 to 72.
5. **The U.S. and China fly most of the world's launches.** Launches from U.S. and Chinese sites made up 83% of the total in 2025, up from 62% in 2018. China out-launched SpaceX every year through 2022. SpaceX has led since 2023.

![Global orbital launches per year, with and without SpaceX](market_growth.png)

![SpaceX share of orbital launches, with and without Starlink](spacex_starlink.png)

![Share of global orbital launches by player](market_share.png)

## Data

- **Source:** [Launch Library 2 API](https://thespacedevs.com/llapi) by The Space Devs
- **Scope:** 1,763 completed orbital launch attempts from 2018-01-08 to 2026-12-21

## Project structure

| File | Step | What it does |
|---|---|---|
| `extract.py` | Extract | Pulls every launch since 2018, paging through the API 100 launches at a time and pausing between requests to stay under its 15-requests-per-hour limit. Saves `raw_launches.json`. |
| `transform.py` | Transform | Keeps the fields needed for the analysis, fills in missing mission and pad data, and drops launches that have not flown yet or were suborbital. Saves `clean_launches.json`. |
| `load.py` | Load | Writes the cleaned rows into a SQLite database (`launches.db`), keyed on the API's launch ID so re-runs do not create duplicates. |
| `analyze.py` | Analyze | Answers each question with SQL and pandas, prints the results, and saves three charts. |

## Definitions

- **Launch:** an orbital launch attempt with a recorded outcome (success or failure).
- **Starlink launch:** a mission with "Starlink" in its name. Starshield, SpaceX's government variant, is excluded.
- **Country:** the country where the launch pad is located, not the provider's home country.
- **China:** launches from pads in China, across all Chinese providers.

## Limitations

- Country reflects launch site. Russian launches from Baikonur count as Kazakhstan, European launches from Kourou count as French Guiana, and Rocket Lab's launches from New Zealand count as New Zealand.
- Starlink launches fell from 122 in 2025 to 87 in 2026. Some of that may reflect constellation launches shifting to classified missions (USSF and NROL), which this analysis cannot identify as Starshield from launch names alone.
- 2026 data runs through 2026-12-21.

## Run it

```bash
pip3 install requests pandas matplotlib
python3 extract.py      # about 75 minutes because of the API rate limit
python3 transform.py
python3 load.py
python3 analyze.py
```

## Tools

Python, SQL, SQLite, pandas, matplotlib
