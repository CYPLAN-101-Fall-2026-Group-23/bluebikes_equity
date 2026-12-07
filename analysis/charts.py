"""The static figures (PNG), in the order they appear on the website.

Each function draws one figure, saves it to visualizations/ as figNN_name.png and
returns it. The numbers match the figure numbers on the website. Figures 10 and 11 are
the interactive maps, in analysis/maps.py.

Every figure follows the same rules (from the course's final project guide):
a title, labeled axes with units or a legend, no rotated axis labels, no pie charts,
and one color scheme per kind of data (see analysis/config.py).
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from analysis import load
from analysis.classify import quantile_groups
from analysis.config import (
    VIS, AREAS, AREA_NAMES, AREA_COLORS, DATA_SOURCES, NO_DATA_GRAY, INCOME_COLORS, TRIP_COLORS,
    STATION_COLOR, PAIR_COLORS, TOWN_COLORS, STATION_TRIP_BREAKS, STATION_TRIP_NAMES, STUDY_YEAR,
)
from analysis.equity import trips_by_income_fifth, profile_by_use_third, no_station_share
from analysis.scale import compare_by_income

WEEKDAYS = 262        # weekdays in 2024
WEEKEND_DAYS = 104    # Saturdays and Sundays in 2024
HOUR_LABELS = [str(h).zfill(2) + ":00" for h in range(24)]    # "00:00" to "23:00"
DISTANCE_LABELS = ["0-0.5", "0.5-1", "1-1.5", "1.5-2", "2-2.5", "2.5-3", "3-3.5", "3.5-4", "4+"]
TRACT_EDGE = "#ffffff"
BACKGROUND = "#f2f2f2"    # tracts drawn only as a background


# ---------------------------------------------------------------------------
# Helpers used by several figures
# ---------------------------------------------------------------------------

def save(fig, filename, source=DATA_SOURCES):
    """Tidy the chart borders, add the data source under the figure, save it to visualizations/ and return it."""
    for ax in fig.axes:
        ax.spines[["top", "right"]].set_visible(False)    # as in Lab 12b
    fig.text(0.01, -0.02, source, fontsize=7, color="#555555", ha="left", va="top")
    fig.savefig(VIS / filename, dpi=200, bbox_inches="tight")
    print("saved", filename)
    return fig


def class_legend(ax, title, names, colors, loc="lower left"):
    """Draw a legend with one colored square per class."""
    handles = [Patch(facecolor=c, edgecolor="#999999", linewidth=0.4, label=n) for n, c in zip(names, colors)]
    ax.legend(handles=handles, title=title, loc=loc, frameon=False, fontsize=8, title_fontsize=9,
              alignment="left")    # line the title up with the colored squares


def income_classes(tracts):
    """Split tracts into income fifths (quintiles) and return (color of each tract, class names).

    Tracts with no income estimate are gray. Used by both income maps, so they match.
    """
    groups, edges = quantile_groups(tracts["median_hh_income"], k=5)
    all_colors = [NO_DATA_GRAY] + INCOME_COLORS              # class 0 (no estimate) is gray
    colors = [all_colors[g] for g in groups]
    names = [str(round(edges[i] / 1000)) + "k to " + str(round(edges[i + 1] / 1000)) + "k" for i in range(5)]
    return colors, names


def station_trip_class(trips):
    """Put each station into one of the five trip classes in config (0 = under 1,000 trips ... 4 = over 20,000)."""
    return pd.cut(trips, bins=STATION_TRIP_BREAKS, labels=False)


def map_axes(ax, title):
    """Title a map and hide its axes (coordinates in feet mean nothing to a reader)."""
    ax.set_title(title, loc="left")
    ax.set_axis_off()


# ---------------------------------------------------------------------------
# Where are the stations, and where do trips start?
# ---------------------------------------------------------------------------

def fig01_stations_by_municipality():
    """Figure 1: every station in the station network, on tracts colored by city or town."""
    tracts = load.area_tracts("network", residential_only=False)
    stations = load.station_points(load.stations_in(tracts))

    towns = sorted(tracts["municipality"].dropna().unique())
    town_colors = {town: TOWN_COLORS[i] for i, town in enumerate(towns)}    # one color per city or town
    tract_colors = [town_colors.get(town, NO_DATA_GRAY) for town in tracts["municipality"]]

    fig, ax = plt.subplots(figsize=(10, 8))
    tracts.plot(ax=ax, color=tract_colors, edgecolor="#777777", linewidth=0.3)
    stations.plot(ax=ax, color=STATION_COLOR, markersize=6)
    class_legend(ax, "City or town", towns, [town_colors[t] for t in towns], loc="upper left")
    ax.get_legend().set_bbox_to_anchor((1.0, 1.0))    # put the legend just outside the map, on the right
    map_axes(ax, "Bluebikes stations by city or town, station network, " + str(STUDY_YEAR)
             + " (" + str(len(stations)) + " stations)")
    print(len(stations), "stations in", len(tracts), "network tracts,", len(towns), "cities and towns")
    return save(fig, "fig01_stations_by_municipality.png")


def fig02_trips_per_station():
    """Figure 2: trips started (left) and ended (right) at each station, in five classes."""
    tracts = load.area_tracts("network", residential_only=False)
    stations = load.station_points(load.stations_in(tracts))
    sizes = np.array([4, 10, 18, 30, 46])    # marker area for each class

    fig, axes = plt.subplots(1, 2, figsize=(14, 7.5))
    for ax, column, label in zip(axes, ["trips_started", "trips_ended"], ["started", "ended"]):
        ordered = stations.sort_values(column)                  # busiest last, so they are drawn on top
        trip_class = station_trip_class(ordered[column])
        tracts.plot(ax=ax, color=BACKGROUND, edgecolor="#cccccc", linewidth=0.3)
        ordered.plot(ax=ax, color=[TRIP_COLORS[c] for c in trip_class], markersize=sizes[trip_class],
                     edgecolor="white", linewidth=0.2)
        map_axes(ax, "Bluebikes trips " + label + " at each station, station network, " + str(STUDY_YEAR))
    class_legend(axes[0], "Trips in " + str(STUDY_YEAR) + " (fixed classes)", STATION_TRIP_NAMES, TRIP_COLORS)
    fig.tight_layout()
    return save(fig, "fig02_trips_per_station.png")


# ---------------------------------------------------------------------------
# When and how far do people ride?
# ---------------------------------------------------------------------------

def fig03_trips_by_hour():
    """Figure 3: trips started in each hour of the day, all of 2024."""
    tracts = load.area_tracts("network", residential_only=False)
    by_hour = load.trips_by_hour(tracts).groupby("hour")["trips"].sum().reindex(range(24), fill_value=0)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(by_hour.index, by_hour.values, width=0.9, align="edge", color=TRIP_COLORS[2])
    ax.set_xticks(range(0, 25, 3))
    ax.set_xticklabels([str(h).zfill(2) + ":00" for h in range(0, 25, 3)])    # every 3 hours, so labels stay level
    ax.set_xlim(0, 24)
    ax.set_xlabel("Hour the trip started (24-hour clock)")
    ax.set_ylabel("Trips started in " + str(STUDY_YEAR))
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:,.0f}")
    ax.set_title("Bluebikes trips by hour of the day, station network, " + str(STUDY_YEAR), loc="left")
    print(f"{by_hour.sum():,} trips; busiest hour starts at {by_hour.idxmax()}:00")
    return save(fig, "fig03_trips_by_hour.png")


def butterfly(ax, left, right, left_name, right_name, xlabel):
    """Draw two hourly series back to back, as in Lab 12b: left goes left of zero, right goes right of it."""
    hours = np.arange(24)
    ax.barh(hours, -left.values, height=1, align="edge", color=PAIR_COLORS[1], edgecolor="white", linewidth=0.8)
    ax.barh(hours, right.values, height=1, align="edge", color=PAIR_COLORS[0], edgecolor="white", linewidth=0.8)

    limit = max(left.max(), right.max()) * 1.1
    ax.set_xlim(-limit, limit)
    ax.xaxis.set_major_formatter(lambda x, _: f"{abs(x):,.0f}")    # no minus signs on the left side
    ax.text(-limit * 0.5, 24.3, left_name, ha="center", fontweight="bold", color=PAIR_COLORS[1])
    ax.text(limit * 0.5, 24.3, right_name, ha="center", fontweight="bold", color=PAIR_COLORS[0])

    ax.set_yticks(range(0, 24, 2))
    ax.set_yticklabels(HOUR_LABELS[::2])
    ax.set_ylim(0, 25)
    ax.set_ylabel("Hour the trip started (24-hour clock)")
    ax.set_xlabel(xlabel)
    ax.spines["left"].set_visible(False)


def fig04_weekday_vs_weekend():
    """Figure 4: average trips per day in each hour, weekdays vs. weekends."""
    tracts = load.area_tracts("network", residential_only=False)
    by_hour = load.trips_by_hour(tracts)
    weekday = by_hour[~by_hour["is_weekend"]].groupby("hour")["trips"].sum().reindex(range(24), fill_value=0) / WEEKDAYS
    weekend = by_hour[by_hour["is_weekend"]].groupby("hour")["trips"].sum().reindex(range(24), fill_value=0) / WEEKEND_DAYS

    fig, ax = plt.subplots(figsize=(9, 6.5))
    butterfly(ax, weekend, weekday, "Weekend", "Weekday", "Average trips started per day in that hour")
    ax.set_title("Bluebikes trips by hour, weekdays vs. weekends, station network, " + str(STUDY_YEAR), loc="left", pad=22)
    return save(fig, "fig04_weekday_vs_weekend.png")


def fig05_member_vs_casual():
    """Figure 5: trips in each hour, members vs. casual riders."""
    tracts = load.area_tracts("network", residential_only=False)
    by_hour = load.trips_by_hour(tracts)
    member = by_hour[by_hour["is_member"]].groupby("hour")["trips"].sum().reindex(range(24), fill_value=0)
    casual = by_hour[~by_hour["is_member"]].groupby("hour")["trips"].sum().reindex(range(24), fill_value=0)

    fig, ax = plt.subplots(figsize=(9, 6.5))
    butterfly(ax, casual, member, "Casual riders", "Members", "Trips started in " + str(STUDY_YEAR) + " in that hour")
    ax.set_title("Bluebikes trips by hour, members vs. casual riders, station network, " + str(STUDY_YEAR), loc="left", pad=22)
    total = member.sum() + casual.sum()
    print(f"{total:,} trips: {member.sum() / total:.0%} by members, {casual.sum() / total:.0%} by casual riders")
    return save(fig, "fig05_member_vs_casual.png")


def fig06_trip_distance():
    """Figure 6: one-way trips by straight-line distance, in half-mile bands."""
    tracts = load.area_tracts("network", residential_only=False)
    by_band = load.trips_by_distance(tracts)
    percent = by_band / by_band.sum() * 100

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(DISTANCE_LABELS, percent.values, color=TRIP_COLORS[2])
    ax.set_xlabel("Straight-line distance from start to end station (miles)")
    ax.set_ylabel("Share of one-way trips (%)")
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:.0f}%")
    ax.set_title("Bluebikes one-way trips by straight-line distance, station network, " + str(STUDY_YEAR), loc="left")
    print(f"{by_band.sum():,} one-way trips; {percent.iloc[:3].sum():.0f}% are under 1.5 miles")
    return save(fig, "fig06_trip_distance.png")


# ---------------------------------------------------------------------------
# Who has a station nearby, and who rides?
# ---------------------------------------------------------------------------

def fig07_coverage_three_counties():
    """Figure 7: trips per 1,000 residents in every tract of the three counties; gray = no station."""
    tracts = load.area_tracts("counties")
    network_outline = load.area_tracts("network").dissolve()    # the network as one shape (dissolve, Lab 07)
    stations = load.station_points(load.stations())

    # quantile classes for tracts with a station; tracts with no station are class 0 (gray)
    has_station = tracts["stations"] > 0
    groups, edges = quantile_groups(tracts.loc[has_station, "trips_per_1k_residents"], k=5)
    tracts["trip_class"] = 0
    tracts.loc[has_station, "trip_class"] = groups
    all_colors = [NO_DATA_GRAY] + TRIP_COLORS
    names = ["no station"] + [f"{edges[i]:,.0f} to {edges[i + 1]:,.0f}" for i in range(5)]

    fig, ax = plt.subplots(figsize=(9, 9))
    tracts.plot(ax=ax, color=[all_colors[c] for c in tracts["trip_class"]], edgecolor=TRACT_EDGE, linewidth=0.2)
    network_outline.plot(ax=ax, facecolor="none", edgecolor="#000000", linewidth=0.8)
    stations.plot(ax=ax, color=STATION_COLOR, markersize=1.5)
    class_legend(ax, "Trips started per 1,000 residents\n(quantile classes; black line = station network)",
                 names, all_colors)
    map_axes(ax, "Trips per 1,000 residents, Suffolk, Middlesex and Norfolk Counties, " + str(STUDY_YEAR))
    print(f"{no_station_share(tracts)}% of residents in the three counties live in a tract with no station")
    return save(fig, "fig07_coverage_three_counties.png")


def fig08_income_and_stations():
    """Figure 8: median household income by tract (quintiles), with every station on top."""
    tracts = load.area_tracts("network")
    stations = load.station_points(load.stations_in(load.area_tracts("network", residential_only=False)))
    colors, names = income_classes(tracts)

    fig, ax = plt.subplots(figsize=(9, 9))
    tracts.plot(ax=ax, color=colors, edgecolor=TRACT_EDGE, linewidth=0.3)
    stations.plot(ax=ax, color=STATION_COLOR, markersize=5)
    class_legend(ax, "Median household income, US dollars\n(quintiles; dots = stations)", names + ["no estimate"],
                 INCOME_COLORS + [NO_DATA_GRAY])
    map_axes(ax, "Bluebikes stations and median household income, station network, " + str(STUDY_YEAR))
    return save(fig, "fig08_income_and_stations.png")


def fig09_station_use_vs_income():
    """Figure 9: each station's 2024 trips against its tract's median household income."""
    tracts = load.area_tracts("network")
    stations = load.stations_in(tracts).merge(tracts[["GEOID", "median_hh_income"]], on="GEOID")
    plotted = stations.dropna(subset=["median_hh_income"])

    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.scatter(plotted["median_hh_income"], plotted["trips_started"], s=18, alpha=0.6,
               color=INCOME_COLORS[3], edgecolors="none")
    ax.set_xlabel("Median household income of the station's tract (US dollars)")
    ax.set_ylabel("Trips started at the station in " + str(STUDY_YEAR))
    ax.xaxis.set_major_formatter(lambda x, _: f"${x / 1000:,.0f}k")
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:,.0f}")
    ax.set_title("Bluebikes station use vs. neighborhood income, station network, " + str(STUDY_YEAR), loc="left")
    print(len(plotted), "stations plotted;", len(stations) - len(plotted), "left out (tract has no income estimate)")
    return save(fig, "fig09_station_use_vs_income.png")


def fig12_income_fifths_by_area():
    """Figure 12: trips per resident in each income fifth, for each of the three study areas."""
    tables = {area: trips_by_income_fifth(load.area_tracts(area)) for area in AREAS}
    groups = np.arange(5)
    width = 0.27

    fig, ax = plt.subplots(figsize=(9.5, 5))
    for i, area in enumerate(AREAS):
        ax.bar(groups + (i - 1) * width, tables[area]["trips_per_resident"], width,
               color=AREA_COLORS[area], label=AREA_NAMES[area])
    ax.set_xticks(groups)
    ax.set_xticklabels(["1\nlowest", "2", "3", "4", "5\nhighest"])
    ax.set_xlabel("Median household income group (quintiles of tracts, within each study area)")
    ax.set_ylabel("Trips started per resident in " + str(STUDY_YEAR))
    ax.legend(frameon=False, title="Study area")
    ax.set_title("Bluebikes trips per resident by neighborhood income, three study areas, " + str(STUDY_YEAR), loc="left")
    for area in AREAS:
        print(AREA_NAMES[area] + ":", list(tables[area]["trips_per_resident"]))
    return save(fig, "fig12_income_fifths_by_area.png")


def fig13_who_lives_where_use_is_lowest():
    """Figure 13: tracts with a station, in thirds by trips per resident: who lives there, and how many stations."""
    table = profile_by_use_third(load.area_tracts("network"))
    thirds = ["Least used", "Middle", "Most used"]
    colors = [TRIP_COLORS[0], TRIP_COLORS[2], TRIP_COLORS[4]]

    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5))
    panels = [
        ("pct_black_or_hispanic", "Residents who are Black or Hispanic (%)", "{:.1f}%"),
        ("median_income", "Median household income (US dollars)", "${:,.0f}"),
        ("stations_per_tract", "Average stations per tract", "{:.2f}"),
    ]
    for ax, (column, label, number_format) in zip(axes, panels):
        values = table[column]
        ax.bar(thirds, values, color=colors)
        for x, value in enumerate(values):    # write each bar's value just above it
            ax.text(x, value, number_format.format(value), ha="center", va="bottom", fontsize=9)
        ax.set_ylim(0, values.max() * 1.15)     # leave room above the tallest bar for its label
        ax.set_ylabel(label)
        ax.set_xlabel("Tracts by trips per resident (thirds)")
    axes[1].yaxis.set_major_formatter(lambda y, _: f"${y / 1000:,.0f}k")
    fig.suptitle("Who lives where Bluebikes is used least: the " + str(table["tracts"].sum())
                 + " tracts with a station, station network, " + str(STUDY_YEAR), x=0.01, ha="left")
    fig.tight_layout()
    print(table.to_string())
    return save(fig, "fig13_who_lives_where_use_is_lowest.png")


def fig14_scale_check():
    """Figure 14: share of stations and trips in each income fifth, with tracts vs. block groups (MAUP)."""
    tracts = load.area_tracts("network")
    block_groups = load.network_block_groups()
    stations = load.stations()

    tract_table = compare_by_income(tracts, stations, "GEOID")
    bg_table = compare_by_income(block_groups, stations, "bg_GEOID")
    groups = np.arange(5)
    width = 0.38

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    for ax, column, label in zip(axes, ["stations", "trips"], ["Share of stations", "Share of trips"]):
        ax.bar(groups - width / 2, tract_table[column + " (%)"], width, label="Census tracts", color=PAIR_COLORS[0])
        ax.bar(groups + width / 2, bg_table[column + " (%)"], width, label="Block groups", color=PAIR_COLORS[1])
        ax.axhline(20, color="#777777", linestyle="--", linewidth=1)    # 20%: an even split
        ax.set_xticks(groups)
        ax.set_xticklabels(["1\nlowest", "2", "3", "4", "5\nhighest"])
        ax.set_xlabel("Median household income group (quintiles)")
        ax.set_title(label, loc="left")
    axes[0].set_ylabel("Percent of the total (%)")
    axes[0].legend(frameon=False)
    fig.suptitle("Bluebikes stations and trips by neighborhood income, tracts vs. block groups, station network, "
                 + str(STUDY_YEAR), x=0.01, ha="left")
    fig.tight_layout()
    print("tracts:\n" + tract_table.to_string() + "\nblock groups:\n" + bg_table.to_string())
    return save(fig, "fig14_scale_check.png",
                source=DATA_SOURCES + " Block groups: ACS tables B19013 and B01003. Dashed line: 20%, an even split.")
