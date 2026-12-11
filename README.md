# Who Gets a Bluebike?

**Spatial and demographic equity in the Boston-area Bluebikes network, 2024**

CP 101 final project · Group 23 · Track B · George Huang, Oliver Kirk, Handson Li, Shaan Patel

**Website:** https://cyplan-101-fall-2026-group-23.github.io/bluebikes_equity/

**Research question.** Do lower-income neighborhoods in the Boston area have less walking access to Bluebikes stations, and who lives in the neighborhoods that use Bluebikes the least?

---

## Run it

You need **Python 3.11 or newer**. Everything runs from one notebook, `main.ipynb`, in the project folder.

```bash
git clone https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity.git
cd bluebikes_equity
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab main.ipynb
```

Then choose **Kernel → Restart & Run All**. It takes about 15 seconds and needs no edits: it rebuilds the census tables and study areas, then draws every figure into `visualizations/`.

**Rebuilding the trips from scratch.** The trip tables in `data/processed/` are already on GitHub, so `main.ipynb` uses them by default. To rebuild them from the raw Bluebikes files, set `REBUILD_TRIPS = True` near the top of `main.ipynb`. That downloads the 12 monthly files (about 1.1 GB, so allow 2 GB of disk space) and cleans them, which takes a few minutes.

**Check it worked:** the last line of `data/processed/cleaning_log.csv` should read

```
all files,4751790,1435,17473,3702,0,123,4729057
```

That is 4,751,790 raw trips in and 4,729,057 clean trips out.

---

## How the project is organized

**Data processing happens in notebooks; analysis happens in Python modules.** `main.ipynb` runs both, in order.

```
bluebikes_equity/
├── main.ipynb                    the entry point: runs everything, top to bottom
├── index.md                      the GitHub Pages website
├── README.md
├── requirements.txt              exact package versions
├── notebooks/                    DATA PROCESSING
│   ├── 00_download_trips.ipynb   download the raw 2024 trips
│   ├── 01_clean_trips.ipynb      clean and summarize the trips
│   └── 02_build_geography.ipynb  census data, study areas, spatial joins
├── analysis/                     ANALYSIS
│   ├── config.py                 folders, CRS, study areas, colors: every setting, defined once
│   ├── load.py                   read the processed tables, filtered to a study area
│   ├── charts.py                 the static figures (Figures 1-5, 8-11 and A1-A3)
│   ├── maps.py                   the interactive maps (Figures 6 and 7)
│   ├── classify.py               quantile classes (mapclassify), used by every income and use group
│   ├── equity.py                 no-station share, income fifths, who lives where use is lowest
│   └── scale.py                  the tracts vs. block groups comparison (MAUP)
├── visualizations/               every figure, named figNN_name, numbered as on the website
└── data/
    ├── raw/
    │   ├── bluebikes/            NOT on GitHub: 12 monthly trip CSVs (made by notebook 00)
    │   ├── acs/                  census tables, saved as downloaded
    │   └── boundaries/           census tract and place shapefiles for Massachusetts
    ├── interim/                  NOT on GitHub: clean trips, one Parquet file per month (made by notebook 01)
    └── processed/                the small clean tables the analysis uses
```

The raw trip files are 37 to 134 MB each, and GitHub refuses files over 100 MB, so they and the clean trip-level files are listed in `.gitignore` and rebuilt by the notebooks. Everything else, including `data/processed/` (about 3 MB), is on GitHub.

### Settings that are the same everywhere (`analysis/config.py`)

* **CRS:** every spatial step uses `EPSG:2249` (NAD83 / Massachusetts Mainland, in US survey feet), the Massachusetts version of the `EPSG:2227` used for Berkeley in class. It measures in feet, so distances and areas are real lengths.
* **Study areas:** every result says which of the three it uses (see below).
* **Colors:** the same palette as our final presentation. Neighborhoods (income and trips per resident) are always light-to-dark blue, stations are always orange, two groups side by side are always blue and orange, and missing data, zero trips or no station is always gray.
* **Figures:** a title in the same pattern (*what, study area, year*), axis labels with units, no rotated axis labels, no pie charts, and the data sources under each figure.

---

## The three study areas

| Study area | What it is | Residential tracts | People |
|---|---|---:|---:|
| **Station network** (main) | Tracts that have a Bluebikes station, plus the tracts surrounded by them: the area Bluebikes actually serves | 299 | 1,088,514 |
| **City of Boston** | Tracts whose center is inside the City of Boston | 190 | 665,485 |
| **Three counties** | Every tract in Suffolk, Middlesex and Norfolk Counties | 724 | 3,152,611 |

The station network is drawn in three steps: take every tract with a station, merge them into one shape and fill in any holes, and keep every tract whose center is inside that shape. Tracts with no station that are surrounded by station tracts stay in, as gaps inside the system; suburbs beyond its edge are left out.

A tract is **residential** if at least 500 people live there. The others are parks, the airport and islands, where a per-resident rate would be meaningless.

---

## Data processing (the notebooks)

### `01_clean_trips.ipynb`

Works **one month at a time**, so the computer never holds all 4.7 million trips at once. It removes rows by five rules, one at a time, and records how many each rule removed in `cleaning_log.csv`:

| Rule | Removed in 2024 | Why |
|---|---:|---|
| 1. No start station | 1,435 | The trip cannot be placed on the map. |
| 2. Shorter than 1 minute | 17,473 | January to May include these trips and June to December do not, because Bluebikes changed how it exports data in June 2024. Removing them from every month keeps the months comparable. This also removes trips that seem to end before they start. |
| 3. Longer than 24 hours | 3,702 | Almost always a lost or unreturned bike, not a ride. |
| 4. Started outside 2024 | 0 | A file can include trips from just before midnight at the end of the previous month. None fell outside 2024, but the rule stays in case the study period changes. |
| 5. Already in the previous month's file | 123 | Rides that crossed midnight on May 31 appear in **both** the May and the June file. They are the same trips, so the first copy is kept, as in Lab 6. |

In total, 22,733 of 4,751,790 trips (0.48%) are removed. Trips with a start station but no end station (about 0.1%) are **kept**, because trips are counted by where they start.

It also measures each trip's **straight-line distance** (start and end points projected to EPSG:2249). It is left blank for trips with no end station and for round trips that end where they started (4,557,834 one-way trips have a distance in the station network).

Each station gets one name (the one used for the most trips; 12 stations had more than one) and one location (the median of its monthly median locations).

### `02_build_geography.ipynb`

Only reads files that are on GitHub, so it runs without the raw trips.

1. **Census data** for every tract in the three counties: ACS 2020–2024 5-year estimates. The team first downloaded ACS 1-year tables, but those describe the whole city in one row (the 1-year survey is only published for areas of 65,000 people or more), so they cannot compare neighborhoods. A tract the Census could not estimate income for stays **missing** (`NaN`), never zero, so it cannot fall into the lowest income group by mistake.
2. **City or town** of each tract: the Census place its center falls in (a spatial join of tract centers to places). This gives the City of Boston study area.
3. **Which tract each station is in:** a left spatial join of station points to tract polygons (`within`). 509 of the 529 stations are in the three counties, and all 509 fall in a tract. The other 20 are 18 stations in Salem, one in Hingham, and one at The Eddy, about 33 feet outside the simplified shoreline.
4. **Trips per tract:** the trips started at the stations inside it. Tracts with no station are kept, with zeros: they are the possible equity gap.
5. **The station network** (see above).
6. **Block groups** for the scale check: ACS income and population for every block group, each station's block group (same kind of spatial join; 485 stations are in a network block group), and the median margin of error of block group income (37% of the estimate).

---

## The processed data (`data/processed/`)

All counts are **trips started** in 2024, unless a column says otherwise. `GEOID` is the census code, stored as text so it keeps its leading digits (11 characters for a tract, 12 for a block group).

| File | One row per | Made by | Key columns |
|---|---|---|---|
| `cleaning_log.csv` | monthly file, plus a total | 01 | rows in, rows removed by each rule, rows out |
| `stations.csv` | station (529) | 01 | `station_id`, `station_name`, `lat`, `lon`, `names_used`, `first_month`, `last_month`, `months_active` |
| `station_month.csv` | station and month (5,736) | 01 | `trips_started`, `trips_ended`, `member_trips`, `ebike_trips`, `weekend_trips` |
| `station_hour.csv` | station, hour, weekend, member | 01 | `trips` |
| `station_distance.csv` | station and half-mile distance band | 01 | `distance_band` (0 = 0 to 0.5 miles ... 8 = 4 miles or more), `trips` |
| `station_areas.csv` | station (529) | 02 | `in_study_area` (in the three counties), `GEOID` (tract), `bg_GEOID` (block group) |
| `tracts.csv` / `tracts.geojson` | tract in the three counties (745) | 02 | see below |
| `tract_trips_by_month.csv` | tract (745) | 02 | one column per month, `2024-01` to `2024-12` |
| `block_groups.csv` | block group in the three counties (2,362) | 02 | `population`, `median_hh_income`, `income_moe`, `in_network`, `stations`, `trips_started` |

**`tracts.csv` columns**

| Column | Meaning |
|---|---|
| `GEOID`, `NAMELSAD`, `COUNTYFP`, `municipality` | tract code and name, county code, city or town |
| `population` | total population (ACS table B01003) |
| `median_hh_income` | median household income in dollars (B19013); blank when not estimated |
| `income_top_coded` | `True` when income shows as $250,001, the ACS's way of writing "$250,000 or more" |
| `white_nh`, `black_nh`, `asian_nh`, `hispanic`, `race_total` | people by race and ethnicity (B03002); `_nh` means not Hispanic or Latino |
| `pct_white_nh`, `pct_black_nh`, `pct_asian_nh`, `pct_hispanic` | the same, as percentages of `race_total` |
| `households`, `hh_no_vehicle`, `pct_hh_no_vehicle` | households, and households with no vehicle (B08201) |
| `residential` | `True` if at least 500 people live in the tract |
| `in_network`, `in_boston` | `True` if the tract is in the station network, or in the City of Boston |
| `stations` | stations in the tract with at least one trip started in 2024 |
| `trips_started`, `trips_per_1k_residents` | trips started there in 2024, and per 1,000 residents (blank for non-residential tracts) |

---

## Figures

Each figure is made by one function and saved as `visualizations/figNN_name`. The numbers match the website.

| # | Figure | Function |
|---|---|---|
| 1 | Stations by city or town | `charts.fig01_stations_by_municipality` |
| 2 | Trips per 1,000 residents in the three counties (gray = no station) | `charts.fig02_coverage_three_counties` |
| 3 | Income, quarter-mile walking areas and stations | `charts.fig03_walking_access_map` |
| 4 | Residents within a quarter mile of a station, by income fifth, three study areas | `charts.fig04_walking_access_by_income` |
| 5 | Walking-distance check: an eighth, a quarter and a half mile | `charts.fig05_walking_distance_check` |
| 6 | Interactive (lonboard, month slider): trips per 1,000 residents by tract and month | `maps.fig06_trips_by_month_map` |
| 7 | Interactive (lonboard, income-group slider): trips per station and tract income | `maps.fig07_station_income_map` |
| 8 | Trips per resident by income fifth, three study areas | `charts.fig08_income_fifths_by_area` |
| 9 | Scale check: tracts vs. block groups (MAUP) | `charts.fig09_scale_check` |
| 10 | Who lives where use is lowest | `charts.fig10_who_lives_where_use_is_lowest` |
| 11 | Trips and stations by share of Black or Hispanic residents and by car ownership | `charts.fig11_use_by_race_and_car_free` |
| A1 | Appendix: trips by hour, weekdays vs. weekends and members vs. casual riders | `charts.figA1_trips_by_hour` |
| A2 | Appendix: one-way trips by straight-line distance | `charts.figA2_trip_distance` |
| A3 | Appendix: station use vs. tract income | `charts.figA3_station_use_vs_income` |

**Classification.** Every income and use group comes from one function, `analysis/classify.py`, which uses mapclassify's `Quantiles` scheme (as in Assignment 4). Income maps use quintiles (five groups with the same number of tracts). The trips-per-resident maps use quantiles, with zero (or no station) as its own gray class. Station circles use five fixed classes with round-number breaks (under 1,000; 1,000 to 5,000; 5,000 to 10,000; 10,000 to 20,000; over 20,000 trips).

---

## Data sources

| Data | Source | Version |
|---|---|---|
| Bluebikes trips | [Bluebikes system data](https://bluebikes.com/system-data); files at `https://s3.amazonaws.com/hubway-data/` | January to December 2024 |
| Tract census data | American Community Survey, downloaded from the [Census Reporter API](https://censusreporter.org): `https://api.censusreporter.org/1.0/data/show/acs2024_5yr?table_ids=B19013,B01003,B03002,B08201&geo_ids=140|05000US25025` (Suffolk), `…&geo_ids=140|05000US25017` (Middlesex) and `…&geo_ids=140|05000US25021` (Norfolk) | ACS 2020–2024 5-year |
| Block group census data | Census Reporter, tables B19013 and B01003, every block group in the three counties | ACS 2020–2024 5-year |
| Tract and place boundaries | [Census cartographic boundary files](https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html) | 2023, Massachusetts, 1:500,000 |

---

## Known limitations

* **Trips measure use, not access.** Trips started in a tract count everyone who rides from there, not only the people who live there. Downtown tracts such as those around South Station and Government Center look busy because people who work there ride from them.
* **Student tracts.** Tracts near Northeastern, Wentworth and the Longwood colleges show low household incomes but heavy bikeshare use, because students have low household incomes. Income alone is a rough measure of need there.
* **Neighborhoods, not riders.** The trip data says nothing about who the rider is. Linking a trip to its tract's income or race describes the neighborhood, not the person, and concluding something about individuals from it is the ecological fallacy.
* **The boundary changes the answer (MAUP).** Whether richer neighborhoods ride more depends on the study area (Figure 8). Changing the size of the units, from tracts to block groups, changes the result much less (Figure 9).
* **Daylight saving time.** The timestamps have no time zone. Trips that cross the November 3 clock change can seem to end before they start (37 trips, removed by rule 2), and trips that cross the March 10 change look one hour longer than they were.
* **Different years of data.** The census estimates cover 2020–2024, the boundaries are from 2023, and the trips are from 2024. All three use the 2020 census tracts, so the tracts line up.

---

## Extending to other years

Change `STUDY_YEAR` in `analysis/config.py`, set `REBUILD_TRIPS = True` in `main.ipynb`, and run it again.

**Before 2024, check the file format first.** Bluebikes changed its file format in April 2023. Files up to March 2023 use different column names (`tripduration`, `starttime`, `usertype`, `bikeid`, `postal code`), and their station IDs are numbers such as `386` instead of codes such as `A32011`. The notebooks do not handle the older format yet.
