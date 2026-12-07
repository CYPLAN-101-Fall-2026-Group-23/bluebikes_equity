"""Settings shared by every notebook and analysis module.

Change a setting here once and every notebook, chart and map picks it up.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Folders
# ---------------------------------------------------------------------------

# The project folder is the folder above analysis/. Using this file's own location
# means the paths work no matter which folder a notebook is started from.
ROOT = Path(__file__).resolve().parent.parent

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

NO_DATA_GRAY = "#c8c8c8"   # no estimate, or zero trips

# Income: light to dark purple, lowest to highest fifth (quintile classes)
INCOME_COLORS = ["#dadaeb", "#bcbddc", "#9e9ac8", "#756bb1", "#54278f"]

# Trips: light orange to dark brown, fewest to most (quantile or fixed classes)
TRIP_COLORS = ["#fed98e", "#fe9929", "#ec7014", "#cc4c02", "#8c2d04"]

STATION_COLOR = "#222222"  # plain station dots, when the dot shows only where a station is

# Two groups compared side by side (members vs. casual riders, weekdays vs. weekends,
# tracts vs. block groups): always these two colors, first group first.
PAIR_COLORS = ["#2b8cbe", "#e34a33"]

# The three study areas, when they appear in one chart
AREA_COLORS = {"network": "#54278f", "boston": "#2b8cbe", "counties": "#969696"}

# Station circles on maps, by trips started in 2024: round-number breaks close to
# the 20th, 40th, 60th and 80th percentiles of trips per station.
STATION_TRIP_BREAKS = [0, 1000, 5000, 10000, 20000, 1000000]
STATION_TRIP_NAMES = ["under 1,000", "1,000 to 5,000", "5,000 to 10,000", "10,000 to 20,000", "over 20,000"]

DATA_SOURCES = (
    "Data: Bluebikes 2024 trip data (bluebikes.com/system-data); "
    "U.S. Census Bureau, ACS 2020-2024 5-year estimates, via Census Reporter; "
    "U.S. Census Bureau 2023 cartographic boundary files."
)


def hex_to_rgb(color):
    """Turn "#54278f" into [84, 39, 143], the form lonboard maps need."""
    color = color.lstrip("#")
    return [int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)]
