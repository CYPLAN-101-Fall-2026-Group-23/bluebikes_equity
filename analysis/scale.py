"""Helper function for the scale check (MAUP): tracts vs. block groups."""

import pandas as pd


def compare_by_income(units, stations, station_unit_column):
    """Split areas into five income groups and count people, stations and trips in each.

    The five groups are quintiles: each holds the same number of areas. Group 1 is the
    lowest-income fifth and group 5 the highest. Areas with no income estimate are dropped.

    units:    DataFrame of areas (tracts or block groups) with "GEOID",
              "median_hh_income" and "population" columns
    stations: DataFrame of stations with "station_id", "trips_started" and a column
              naming the area each station sits in
    station_unit_column: that column of stations, "GEOID" for tracts or "bg_GEOID" for block groups

    Returns one row per income group with the share (%) of areas, people, stations and
    trips in that group, and trips per 1,000 residents.
    """
    units = units.dropna(subset=["median_hh_income"]).copy()
    units["income_group"] = pd.qcut(units["median_hh_income"], q=5, labels=[1, 2, 3, 4, 5])

    # give each station the income group of the area it sits in
    stations = stations.merge(units[["GEOID", "income_group"]], left_on=station_unit_column, right_on="GEOID",
                              suffixes=("_station", ""))

    table = pd.DataFrame({
        "areas": units.groupby("income_group", observed=True)["GEOID"].count(),
        "people": units.groupby("income_group", observed=True)["population"].sum(),
        "stations": stations.groupby("income_group", observed=True)["station_id"].count(),
        "trips": stations.groupby("income_group", observed=True)["trips_started"].sum(),
    })

    shares = (table / table.sum() * 100).round(1)
    shares.columns = ["areas (%)", "people (%)", "stations (%)", "trips (%)"]
    shares["trips per 1,000 residents"] = (table["trips"] / table["people"] * 1000).round(0)
    return shares
