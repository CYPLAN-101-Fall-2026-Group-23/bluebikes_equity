"""Settings shared by every notebook and analysis module.

Change a setting here once and every notebook, chart and map picks it up.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Folders
# ---------------------------------------------------------------------------

# Makes the paths work whether Python is started from the project folder (main.ipynb)
# or from notebooks/ (the processing notebooks)
ROOT = Path(".") if Path("analysis").exists() else Path("..")

DATA = ROOT / "data"
RAW_TRIPS = DATA / "raw/bluebikes"         # 12 monthly trip CSVs, not on GitHub (notebook 00)
RAW_ACS = DATA / "raw/acs"                 # census tables, saved as downloaded
RAW_BOUNDARIES = DATA / "raw/boundaries"   # census boundary shapefiles
INTERIM_TRIPS = DATA / "interim/trips"     # clean trips, one Parquet file per month, not on GitHub (notebook 01)
PROCESSED = DATA / "processed"             # small clean tables the analysis uses, on GitHub
VIS = ROOT / "visualizations"              # saved figures and interactive maps

# ---------------------------------------------------------------------------
# Study settings
# ---------------------------------------------------------------------------

STUDY_YEAR = 2024
LOCAL_CRS = 2249           # NAD83 / Massachusetts Mainland, in US survey feet (the Massachusetts version of EPSG:2227 used in class)
STUDY_COUNTIES = ["025", "017", "021"]    # county codes: Suffolk, Middlesex, Norfolk
RESIDENTIAL_MIN_POP = 500  # tracts with fewer people are parks, the airport or islands, not neighborhoods
WALK_DISTANCE_FT = 1320    # a quarter mile, about a 5-minute walk: the distance we treat as "near a station"

# The three study areas. Every result says which one it uses.
#   network:  tracts that have a station, plus tracts surrounded by them (the main study area)
#   boston:   tracts whose center is inside the City of Boston
#   counties: every tract in Suffolk, Middlesex and Norfolk Counties
AREAS = ["network", "boston", "counties"]
AREA_NAMES = {
    "network": "Bluebikes station network",
    "boston": "City of Boston",
    "counties": "Suffolk, Middlesex and Norfolk Counties",
}

# ---------------------------------------------------------------------------
# Colors: one color scheme per kind of data, used in every chart and map
# ---------------------------------------------------------------------------

# The colors match our final presentation slides.
NO_DATA_GRAY = "#dcdcdc"   # no estimate, zero trips, or no station

# Neighborhoods (tracts): light to dark blue, lowest to highest. Used for income fifths
# and for trips per resident, as on the slides.
BLUES = ["#b7d5f9", "#85b9f3", "#338bed", "#1a64bd", "#0d3d7d"]
INCOME_COLORS = BLUES      # median household income, lowest to highest fifth
RATE_COLORS = BLUES        # trips per resident in a tract, fewest to most
BAR_COLOR = BLUES[3]       # a single series of bars (trips by hour, distance, per resident)

# Stations: orange, as on the slides. Light to dark orange for station circles sized by trips.
STATION_COLOR = "#f47230"  # plain station dots, when the dot shows only where a station is
TRIP_COLORS = ["#fdd5b8", "#f9a271", "#f47230", "#b4470f", "#7a2e07"]

# The same colors as [red, green, blue] numbers, which is how lonboard maps take them (Lab 11)
NO_DATA_RGB = [220, 220, 220]
INCOME_RGB = [[183, 213, 249], [133, 185, 243], [51, 139, 237], [26, 100, 189], [13, 61, 125]]
RATE_RGB = INCOME_RGB
TRIP_RGB = [[253, 213, 184], [249, 162, 113], [244, 114, 48], [180, 71, 15], [122, 46, 7]]

# Two groups compared side by side (members vs. casual riders, weekdays vs. weekends,
# tracts vs. block groups): always these two colors, first group first.
PAIR_COLORS = ["#1a64bd", "#f47230"]

# Cities and towns in Figure 1: the three towns with the most stations get their own color,
# and the rest are gray. Three colors plus gray stay distinct for color-blind readers
# (checked by simulating red-, green- and blue-weak vision); 12 colors did not.
TOP_TOWN_COLORS = {"Boston": "#7fb3e0", "Cambridge": "#f6d27a", "Somerville": "#a8d5ba"}
OTHER_TOWN_COLOR = "#ececec"

# The three study areas, when they appear in one chart
AREA_COLORS = {"network": "#0d3d7d", "boston": "#338bed", "counties": "#f47230"}

# Station circles on maps, by trips started in 2024: round-number breaks close to
# the 20th, 40th, 60th and 80th percentiles of trips per station.
STATION_TRIP_BREAKS = [0, 1000, 5000, 10000, 20000, 1000000]
STATION_TRIP_NAMES = ["under 1,000", "1,000 to 5,000", "5,000 to 10,000", "10,000 to 20,000", "over 20,000"]

DATA_SOURCES = (
    "Data: Bluebikes 2024 trip data (bluebikes.com/system-data); "
    "U.S. Census Bureau, ACS 2020-2024 5-year estimates, via Census Reporter;\n"
    "U.S. Census Bureau 2023 cartographic boundary files."
)

