"""The equity results: who lives where there is no station, and who lives where use is lowest.

Every function takes a table of tracts (from analysis.load.area_tracts), so the same
calculation can be repeated for each study area.
"""

from analysis.classify import quantile_groups
from analysis.config import WALK_DISTANCE_FT


def no_station_share(tracts):
    """Return the percent of residents who live in a tract with no Bluebikes station.

    Population-weighted: it adds up the people, not the tracts.
    """
    no_station = tracts[tracts["stations"] == 0]
    return round(no_station["population"].sum() / tracts["population"].sum() * 100, 1)


def trips_by_income_fifth(tracts):
    """Split tracts into five income groups and return trips per resident in each.

    The groups are quintiles: each holds the same number of tracts. Group 1 is the
    lowest-income fifth and group 5 the highest. Tracts with no income estimate are left out.

    Trips per resident adds up the trips and the people in each group before dividing,
    so a big tract counts more than a small one.

    Returns one row per income group with: tracts, people, stations, trips,
    trips per resident, and the share (%) of stations and trips in that group.
    """
    tracts = tracts.dropna(subset=["median_hh_income"]).copy()
    groups, edges = quantile_groups(tracts["median_hh_income"], k=5)
    tracts["income_group"] = groups

    table = tracts.groupby("income_group").agg(
        tracts=("GEOID", "count"),
        people=("population", "sum"),
        stations=("stations", "sum"),
        trips=("trips_started", "sum"),
        lowest_income=("median_hh_income", "min"),
        highest_income=("median_hh_income", "max"),
    )
    table["trips_per_resident"] = (table["trips"] / table["people"]).round(2)
    table["stations (%)"] = (table["stations"] / table["stations"].sum() * 100).round(1)
    table["trips (%)"] = (table["trips"] / table["trips"].sum() * 100).round(1)
    return table


def profile_by_use_third(tracts):
    """Split the tracts that have a station into three groups by trips per resident, and describe who lives there.

    The groups are terciles: each holds the same number of tracts, from least-used to most-used.
    Percentages are population-weighted (people added up across the tracts, then divided).

    Returns one row per group with: tracts, people, percent Black or Hispanic, percent white,
    percent of households with no vehicle, median of the tracts' median household incomes,
    and average stations per tract.
    """
    tracts = tracts[tracts["stations"] > 0].copy()
    groups, edges = quantile_groups(tracts["trips_per_1k_residents"], k=3)
    tracts["use_group"] = groups
    tracts["black_or_hispanic"] = tracts["black_nh"] + tracts["hispanic"]

    groups = tracts.groupby("use_group")
    table = groups.agg(
        tracts=("GEOID", "count"),
        people=("population", "sum"),
        black_or_hispanic=("black_or_hispanic", "sum"),
        white_nh=("white_nh", "sum"),
        race_total=("race_total", "sum"),
        hh_no_vehicle=("hh_no_vehicle", "sum"),
        households=("households", "sum"),
        median_income=("median_hh_income", "median"),
        stations_per_tract=("stations", "mean"),
        trips_per_1k_residents=("trips_per_1k_residents", "median"),
    )
    table["pct_black_or_hispanic"] = (table["black_or_hispanic"] / table["race_total"] * 100).round(1)
    table["pct_white_nh"] = (table["white_nh"] / table["race_total"] * 100).round(1)
    table["pct_hh_no_vehicle"] = (table["hh_no_vehicle"] / table["households"] * 100).round(1)
    table["stations_per_tract"] = table["stations_per_tract"].round(2)
    table.index = ["least used", "middle", "most used"]    # groups 1, 2, 3
    return table[["tracts", "people", "pct_black_or_hispanic", "pct_white_nh", "pct_hh_no_vehicle",
                  "median_income", "stations_per_tract", "trips_per_1k_residents"]]


def walking_access_by_income_fifth(tracts, block_groups, stations, distance_ft=WALK_DISTANCE_FT):
    """Return the percent of residents within walking distance of a station, in each income fifth of tracts.

    tracts:       tracts of one study area (from analysis.load.area_tracts)
    block_groups: block group shapes with population (from analysis.load.block_group_shapes)
    stations:     station points in EPSG:2249 (from analysis.load.station_points)
    distance_ft:  walking distance in feet; the default is a quarter mile (1,320 feet)

    Steps:
      1. Draw a buffer of distance_ft around every station and merge them into one shape.
      2. For each block group, find the share of its area inside that shape.
      3. Estimate the residents within walking distance as population x that share. This is
         areal weighting: it assumes people are spread evenly across the block group.
      4. Add up the people and the people within walking distance in each income fifth of tracts.

    Returns one row per income fifth (1 = lowest) with: people, people within walking distance,
    and the percent within walking distance.
    """
    walk_area = stations.buffer(distance_ft).union_all()

    tracts = tracts.dropna(subset=["median_hh_income"]).copy()
    tracts["income_group"], edges = quantile_groups(tracts["median_hh_income"], k=5)

    block_groups = block_groups[block_groups["tract_GEOID"].isin(tracts["GEOID"])].copy()
    block_groups["share_within"] = block_groups.geometry.intersection(walk_area).area / block_groups.geometry.area
    block_groups["people_within"] = block_groups["population"] * block_groups["share_within"]
    block_groups = block_groups.merge(tracts[["GEOID", "income_group"]], left_on="tract_GEOID", right_on="GEOID")

    table = block_groups.groupby("income_group")[["population", "people_within"]].sum()
    table.columns = ["people", "people_within"]
    table["pct_within"] = (table["people_within"] / table["people"] * 100).round(1)
    return table


def use_by_fifth(tracts, column):
    """Split tracts into fifths by any column and return trips and stations per resident in each.

    For example, column="pct_black_or_hispanic" splits tracts from the lowest to the highest
    share of Black or Hispanic residents. Like trips_by_income_fifth, rates add up the trips,
    stations and people in each group before dividing.

    Returns one row per fifth (1 = lowest values) with: tracts, people, lowest and highest
    value of the column, trips per resident, and stations per 10,000 residents.
    """
    tracts = tracts.dropna(subset=[column]).copy()
    tracts["group"], edges = quantile_groups(tracts[column], k=5)

    table = tracts.groupby("group").agg(
        tracts=("GEOID", "count"),
        people=("population", "sum"),
        stations=("stations", "sum"),
        trips=("trips_started", "sum"),
        lowest=(column, "min"),
        highest=(column, "max"),
    )
    table["trips_per_resident"] = (table["trips"] / table["people"]).round(2)
    table["stations_per_10k"] = (table["stations"] / table["people"] * 10000).round(2)
    return table
