# Project context and changelog

A running record of what this project is, what data it uses, what has been decided and why, and what changed when.

**How to use this file**

* Read it before starting work, so you know the current state and the decisions already made.
* After any meaningful change (new data, a cleaning rule, a decision, a new figure), add an entry at the **top** of the [Changelog](#changelog) and update the sections above it if they are now out of date.
* Keep entries short: date, who, what changed, and why. Link commits by their short hash.

---

## 1. The project

| | |
|---|---|
| **Title** | Who Gets a Bluebike? Spatial and Demographic Equity in the Boston-area Bluebikes Network |
| **Course** | CP 101 Introduction to Urban Data Analytics, UC Berkeley, Fall 2026 |
| **Team** | Group 23: George Huang, Oliver Kirk, Handson Li, Shaan Patel |
| **Track** | Track B (Data Analytics & Reproducibility): a GitHub repository with a GitHub Pages site and at least 2 interactive HTML maps |
| **Repository** | https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity |
| **Website** | https://cyplan-101-fall-2026-group-23.github.io/bluebikes_equity/ |
| **Main study area** | The **station network**: residential tracts with a Bluebikes station, plus tracts surrounded by them (299 tracts, 1.09 million people). The City of Boston and the three counties are reported alongside it. |
| **Study period** | Calendar year 2024 |

**Research question (current wording):** Do Bluebikes stations and trips concentrate in higher-income neighborhoods, and who lives in the neighborhoods that use Bluebikes the least?

**Course deadlines:** exhibition December 7; final submission December 15, 11:59 PM (Gradescope ZIP `Group_23_TrackB_final.zip`).

---

## 2. Rules the team works by

* **Python only.** The course does not allow ArcGIS Pro, QGIS or R.
* **Every line must be explainable without AI.** At grading the team must explain the code line by line. Prefer techniques taught in class, and keep outside complexity low. Where a line goes beyond class material, it gets a comment saying what it does.
* **Data processing in notebooks, analysis in Python modules.** `notebooks/` downloads, cleans and joins the data; `analysis/` makes every figure and result; `main.ipynb` runs both.
* **Settings defined once**, in `analysis/config.py`: folders, CRS, study areas, colors.
* **Reproducible from a fresh clone.** `main.ipynb` runs top to bottom with no edits. Pin package versions in `requirements.txt`.
* **Raw data stays off GitHub; processed data goes on GitHub.** GitHub refuses files over 100 MB, so the raw trips and the trip-level files are in `.gitignore` and rebuilt by the notebooks.
* **Measure in feet.** Every spatial operation uses `EPSG:2249` (NAD83 / Massachusetts Mainland, US survey feet).
* **Missing is not zero.** A missing estimate stays `NaN`, so it cannot be counted as a low value.
* **One color scheme per kind of data:** income purple, trips orange, pairs blue/red, missing gray.

---

## 3. Datasets

| Data | Source | Version | Where it lives | In git? |
|---|---|---|---|---|
| Bluebikes trips | [Bluebikes system data](https://bluebikes.com/system-data) | January to December 2024, 12 monthly CSVs, 4,751,790 trips | `data/raw/bluebikes/` (downloaded by notebook 00) | No (1.1 GB) |
| Tract census data | [Census Reporter API](https://censusreporter.org), tables B01003, B19013, B03002, B08201, every tract in Suffolk, Middlesex and Norfolk Counties | ACS 2020–2024 5-year | `data/raw/acs/acs5_<county>_tracts.json` | Yes |
| Block group census data | Census Reporter, tables B19013 and B01003 | ACS 2020–2024 5-year | `data/raw/acs/acs5_blockgroups_*.geojson` | Yes |
| Tract and place boundaries | Census cartographic boundary files | 2023, Massachusetts, 1:500,000 | `data/raw/boundaries/` | Yes |

**Considered and not used:** ACS 1-year tables (city-level only, no tracts); Bluebikes 2021–2023 (scope cut to 2024; the file format changed in April 2023); the Census Bureau API directly (needs a key).

---

## 4. The pipeline

| Step | Does | Writes |
|---|---|---|
| `notebooks/00_download_trips.ipynb` | Downloads the 12 monthly 2024 trip files | `data/raw/bluebikes/` |
| `notebooks/01_clean_trips.ipynb` | Cleans the trips one month at a time by five rules; summarizes by station, month, hour and distance | `data/processed/`: `cleaning_log`, `stations`, `station_month`, `station_hour`, `station_distance`; `data/interim/trips/` |
| `notebooks/02_build_geography.ipynb` | Census data, municipality, the three study areas, station-to-tract and station-to-block-group spatial joins | `data/processed/`: `tracts`, `block_groups`, `station_areas`, `tract_trips_by_month` |
| `analysis/*.py` | Every figure and result (see the README's figure table) | `visualizations/figNN_*.png` and `.html` |
| `main.ipynb` | Runs notebook 02 (and 00 and 01 if `REBUILD_TRIPS = True`), then every figure in website order | |

---

## 5. Decisions and why

| Date | Decision | Reason |
|---|---|---|
| 2026-09-21 | Study Boston's Bluebikes rather than the Bay Area | Chosen by the team for the proposal |
| 2026-10-20 | Use ACS 5-year tract data instead of the 1-year city tables | The 1-year tables have no neighborhoods |
| 2026-10-20 | Scope: **2024 only** | Team decision |
| 2026-10-20 | Count trips at the **start** station | The closest available proxy for where riders get on |
| 2026-10-20 | Work at the **census tract** level | The smallest unit with ACS income and race data |
| 2026-10-20 | Keep tracts with **no station** (as zeros) | They are the possible equity gap; dropping them would hide it |
| 2026-10-20 | A tract is **residential** if it has 500+ people | Parks, the airport and the islands would give meaningless per-resident rates |
| 2026-10-20 | Clean one month at a time and summarize inside the loop | Combining all of 2024 needs about 1.2 GB of memory |
| 2026-12-02 | Expand from the City of Boston to Suffolk, Middlesex and Norfolk Counties | Midterm plan: include the surrounding municipalities |
| 2026-12-06 | **Main study area = station network**; City of Boston and three counties reported alongside | The station network compares neighborhoods the system plausibly serves. The three-county comparison mostly measures where the system ends, and the income result flips between areas (a MAUP finding) |
| 2026-12-06 | Processing in notebooks, analysis in `analysis/*.py`, one `main.ipynb` | Team decision; the course requires a single runnable entry point and functions in a `.py` module |
| 2026-12-06 | Figures numbered `figNN_name` to match the website, one color scheme per kind of data | Consistency after several people worked on the figures separately |
| 2026-12-06 | Straight-line trip distance is computed in cleaning, for one-way trips only | The old distance chart read the raw (uncleaned) files; round trips have no meaningful straight-line distance |

---

## 6. Key numbers (2024)

* 4,751,790 raw trips; 4,729,057 clean (0.48% removed); 529 stations, 509 in the three counties
* Three counties: 745 tracts (724 residential, 3.15 million people); **70.7% of residents live in a tract with no station**
* City of Boston: 204 tracts (190 residential, 665,485 people); 26.6% in a tract with no station
* Station network: 309 tracts (299 residential, 1,088,514 people); 15.3% in a tract with no station
* Trips per resident by income fifth, lowest to highest:
  * station network 4.50, 3.41, 3.99, 5.13, 3.91 (no steady pattern)
  * City of Boston 3.49, 2.10, 3.12, 3.78, 6.21 (richest fifth rides most)
  * three counties 2.69, 0.98, 1.17, 1.45, 1.04 (poorest fifth rides most; wealthy suburbs have few stations)
* The 242 tracts with a station, in thirds by trips per resident: least-used third is **43.1% Black or Hispanic** vs. 18.6% in the most-used third; median incomes $109,100 vs. $120,875; **1.41 vs. 2.95 stations per tract**
* Scale check: the shares of stations and trips by income fifth move by at most about 2 percentage points between tracts and block groups
* 71% of trips are by members; 68% of one-way trips are under 1.5 miles; the busiest hour starts at 17:00

---

## 7. Open issues and questions

* **Website write-up** (1,000–1,500 words): Introduction (incl. MAUP), Data and cleaning (incl. Dark Data types), Methods, Results, Limitations and Future Work, Reproducibility, AI Disclosure, references. Section placeholders are HTML comments in `index.md`.
* **Slides** need updating to the station-network framing and new figure numbers.
* **Use vs. access:** trips per resident measures use. An access measure (share of residents within a quarter mile of a station, week 7 buffers) would answer the "residents aren't riders" limitation.
* **Student and downtown tracts:** exclude, flag (ACS school enrollment) or keep and explain?
* **ACS margins of error** are reported for block groups but not used to flag uncertain tracts.
* `pyproj` 3.7.1 vs. 3.8.0 changes 31 station latitudes in the 15th decimal place; counts are unaffected.

---

## Changelog

Newest first.

### 2026-12-07
* **George, with Claude (AI) assistance:** course-methods pass (branch `consistency-refactor`). Code checked against the CP101 labs and lectures; techniques not taught in class swapped for ones that were. No result changed (all processed tables and printed numbers identical).
  * Quantile groups now come from `mapclassify.Quantiles` (Assignment 4) in one function, `analysis/classify.py`, instead of `pd.qcut`. Checked identical groups and cut points on every column.
  * Figure 10 kept as a lonboard map with a month slider (Lab 11's `DataFilterExtension`). We tried Plotly Express `animation_frame` (Week 9 lecture), but Plotly 7.2's map pages draw blank: its bundled MapLibre cannot load its web worker. Figure 11 saved with lonboard `Map.to_html` (Lab 11), with hover details; the income slider was dropped.
  * Smaller swaps: `melt` to `stack`, `np.floor` to `pd.cut` for distance bands (identical on all 4.7 million trips), `hex_to_rgb` to RGB lists in `config.py`, own colors in Figure 1 instead of matplotlib's `Set3`, fewer matplotlib extras, no `__file__` in `config.py`.
  * `mapclassify` added to `requirements.txt`.

### 2026-12-06
* **George, with Claude (AI) assistance:** consistency refactor (branch `consistency-refactor`).
  * Processing split into `01_clean_trips` (trips only) and `02_build_geography` (census, study areas, spatial joins); the block group prep from the old notebook 09 and the trip distance from the old notebook 03 moved into processing. All outputs checked identical to the previous `data/clean/` tables.
  * `data/clean/` renamed `data/processed/` (the course's folder layout); `study_area_tracts` renamed `tracts`, with new `in_network`, `in_boston` and `municipality` columns.
  * Old notebooks 02–09 replaced by `analysis/charts.py`, `maps.py`, `equity.py`, `scale.py`, `load.py` and `config.py`; `main.ipynb` added as the single entry point.
  * New: the slide results (no-station share, income fifths by study area, race by use thirds) are now code (`analysis/equity.py`, Figures 7, 12, 13).
  * Figures renumbered `fig01`–`fig14` to match the website; one color scheme and title pattern; rotated axis labels removed.
  * README rewritten for the new layout; this file merged into `main`.
* **Handson:** interactive maps (month slider, income slider), MAUP block group check, `analysis/maps.py` and `scale.py`; website images.

### 2026-12-02 to 2026-12-03
* **Oliver:** study area expanded to Suffolk, Middlesex and Norfolk Counties; maps rescaled.

### 2026-10-26
* **Oliver:** maps of trips started and trips ended per station added to `02_visualizing_stations.ipynb`; small update to `00_download_trips.ipynb` ([`6cb6fdb`]).
* **George:** added this `context.md`, and added `.claude/` to `.gitignore` (folders the Claude Code assistant creates locally, not project files).

### 2026-10-21
* **Oliver:** re-ran notebooks 00 and 01 and changed the `pyproj` pin from 3.8.0 to 3.7.1 in `requirements.txt` ([`46bcf7c`]).
* **Oliver:** started `02_visualizing_stations.ipynb`, with maps of the stations on Boston's tracts and over median household income ([`7ad96ed`], [`ca4686f`]).
* Professor check-in. Planned questions: use vs. access, and how to treat student and downtown tracts. *(Outcome to be recorded in section 7.)*

### 2026-10-20
* **George, with Claude (AI) assistance:** built the data pipeline.
  * Found that the team's ACS 1-year files are city-level only, and replaced them with ACS 2020–2024 5-year tract data.
  * Profiled the trip files and found: sub-1-minute trips only in January to May 2024; trips over 24 hours; trips filed in the neighboring month's file; 123 rides duplicated across the May and June files.
  * Scope changed from 2021–2025 to 2023–2024, then to **2024 only**.
  * Made the pipeline reproducible: a download notebook, the ACS release pinned, `requirements.txt`, `.gitignore`. Verified that a fresh clone in a new environment rebuilds byte-for-byte identical outputs.
  * Rewrote both notebooks with simpler, class-taught techniques so every line can be explained; results identical to the earlier version.
* **George:** pushed the notebooks, cleaned data and README to GitHub ([`1ab272d`]), replacing the starter README and adding the project's rules to GitHub's template `.gitignore`.
* **George:** created the repository ([`d167700`]).

### 2026-10-07
* **Team:** downloaded the ACS 1-year tables and the Bluebikes trip files for 2024 and August–September 2026 into the shared Drive.

### 2026-09-21
* **Team:** submitted the proposal and lightning talk ("Who Gets a Bluebike?": Boston, 2021–2025, Bluebikes trips plus census income).
  * The draft's claim that Bluebikes exists only in Boston was wrong: the system spans about 14 municipalities, and the study is limited to the City of Boston.

[`6cb6fdb`]: https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity/commit/6cb6fdb
[`ca4686f`]: https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity/commit/ca4686f
[`7ad96ed`]: https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity/commit/7ad96ed
[`46bcf7c`]: https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity/commit/46bcf7c
[`1ab272d`]: https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity/commit/1ab272d
[`d167700`]: https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity/commit/d167700
