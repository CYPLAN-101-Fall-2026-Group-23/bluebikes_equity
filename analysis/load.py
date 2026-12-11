"""Read the processed tables from data/processed/, already filtered to a study area.

Every chart, map and table reads its data through these functions, so they all use the
same study area and the same rules (for example, residential tracts only).
"""

import geopandas as gpd
import pandas as pd

from analysis.config import PROCESSED, RAW_ACS, LOCAL_CRS

# station and tract codes are text: "A32011", or "25025000101" with its leading digits kept
ID_TYPES = {"station_id": str, "GEOID": str, "bg_GEOID": str}


def area_tracts(area="network", residential_only=True):
    """Return the tracts of one study area, with their shapes, in EPSG:2249.

    area: "network" (tracts with a station plus the tracts surrounded by them, the main
          study area), "boston" (the City of Boston) or "counties" (Suffolk, Middlesex
          and Norfolk Counties). See analysis/config.py.
    residential_only: keep only tracts with 500 or more residents (the default), since
          per-resident rates are meaningless for parks, the airport and islands.
    """
    tracts = gpd.read_file(PROCESSED / "tracts.geojson").to_crs(LOCAL_CRS)

    if area == "network":
        tracts = tracts[tracts["in_network"]]
    elif area == "boston":
        tracts = tracts[tracts["in_boston"]]
    elif area != "counties":
        raise ValueError("area must be 'network', 'boston' or 'counties'")

    if residential_only:
        tracts = tracts[tracts["residential"]]
    return tracts.copy()


def stations():
    """Return every station in the three counties with its location, tract, block group and 2024 trips.

    One row per station: name, lat/lon, the tract (GEOID) and block group (bg_GEOID) it sits in,
    and its 2024 totals of trips started, trips ended and member trips.
    """
    info = pd.read_csv(PROCESSED / "stations.csv", dtype=ID_TYPES)
    areas = pd.read_csv(PROCESSED / "station_areas.csv", dtype=ID_TYPES)

    totals = pd.read_csv(PROCESSED / "station_month.csv", dtype=ID_TYPES)
    totals = totals.groupby("station_id")[["trips_started", "trips_ended", "member_trips"]].sum().reset_index()

    table = info.merge(areas, on="station_id").merge(totals, on="station_id")
    table = table[table["in_study_area"]]
    return table.reset_index(drop=True)


def station_points(table):
    """Turn a table with lat and lon columns into station points in EPSG:2249."""
    return gpd.GeoDataFrame(
        table,
        geometry=gpd.points_from_xy(table["lon"], table["lat"]),
        crs=4326,
    ).to_crs(LOCAL_CRS)


def stations_in(tracts):
    """Return the stations (from stations()) that sit in one of the given tracts."""
    table = stations()
    return table[table["GEOID"].isin(tracts["GEOID"])].reset_index(drop=True)


def trips_by_hour(tracts):
    """Return trips started by hour, weekend and membership, for stations in the given tracts.

    One row per hour (0 to 23), weekend (True/False) and member (True/False), with a trips column.
    """
    table = pd.read_csv(PROCESSED / "station_hour.csv", dtype=ID_TYPES)
    table = table[table["station_id"].isin(stations_in(tracts)["station_id"])]
    return table.groupby(["hour", "is_weekend", "is_member"])["trips"].sum().reset_index()


def trips_by_distance(tracts):
    """Return one-way trips by half-mile distance band, for stations in the given tracts.

    Band 0 is 0 to 0.5 miles, band 1 is 0.5 to 1 mile, ... band 8 is 4 miles or more.
    """
    table = pd.read_csv(PROCESSED / "station_distance.csv", dtype=ID_TYPES)
    table = table[table["station_id"].isin(stations_in(tracts)["station_id"])]
    return table.groupby("distance_band")["trips"].sum().reindex(range(9), fill_value=0)


def tract_trips_by_month(tracts):
    """Return trips started per tract and month, one row per tract and month, for the given tracts."""
    table = pd.read_csv(PROCESSED / "tract_trips_by_month.csv", dtype=ID_TYPES)
    table = table[table["GEOID"].isin(tracts["GEOID"])]
    # the file has one column per month; stack turns those 12 columns into 12 rows per tract
    table = table.set_index("GEOID").stack().reset_index()
    table.columns = ["GEOID", "month", "trips"]
    return table


def network_block_groups():
    """Return the block groups inside the residential network tracts (for the scale check)."""
    table = pd.read_csv(PROCESSED / "block_groups.csv", dtype=ID_TYPES)
    return table[table["in_network"]].reset_index(drop=True)


def block_group_shapes():
    """Return every block group in the three counties with its shape (EPSG:2249) and population.

    Reads the two Census Reporter downloads in data/raw/acs/ (population B01003 has the
    shapes). GEOID is the 12-digit block group code, and tract_GEOID is the 11-digit code
    of the tract it sits in (block groups nest inside tracts).
    """
    shapes = gpd.read_file(RAW_ACS / "acs5_blockgroups_B01003_population.geojson")
    shapes = shapes[shapes["geoid"].str.startswith("15000US")]    # drop the county rows
    shapes["GEOID"] = shapes["geoid"].str[7:]                     # "15000US250250001011" -> "250250001011"
    shapes["tract_GEOID"] = shapes["GEOID"].str[:11]
    shapes = shapes.rename(columns={"B01003001": "population"})
    return shapes[["GEOID", "tract_GEOID", "population", "geometry"]].to_crs(LOCAL_CRS)
