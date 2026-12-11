"""The static figures (PNG), in the order they appear on the website.

Each function draws one figure, saves it to visualizations/ as figNN_name.png and
returns it. The numbers match the figure numbers on the website: 1 to 11 in the main text and A1 to A3
in the appendix. Figures 6 and 7 are the interactive maps, in analysis/maps.py.

Every figure follows the same rules (from the course's final project guide):
a title, labeled axes with units or a legend, no rotated axis labels, no pie charts,
and one color scheme per kind of data (see analysis/config.py).
"""

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from analysis import load
from analysis.classify import quantile_groups
from analysis.config import (
    VIS, AREAS, AREA_NAMES, AREA_COLORS, DATA_SOURCES, NO_DATA_GRAY, INCOME_COLORS, RATE_COLORS, BAR_COLOR, BLUES,
    STATION_COLOR, PAIR_COLORS, TOP_TOWN_COLORS, OTHER_TOWN_COLOR, WALK_DISTANCE_FT, STUDY_YEAR,
)
from analysis.equity import (
    trips_by_income_fifth, profile_by_use_third, no_station_share, walking_access_by_income_fifth, use_by_fifth,
)
from analysis.scale import compare_by_income

WEEKDAYS = 262        # weekdays in 2024
WEEKEND_DAYS = 104    # Saturdays and Sundays in 2024
HOUR_LABELS = [str(h).zfill(2) + ":00" for h in range(24)]    # "00:00" to "23:00"
DISTANCE_LABELS = ["0-0.5", "0.5-1", "1-1.5", "1.5-2", "2-2.5", "2.5-3", "3-3.5", "3.5-4", "4+"]
TRACT_EDGE = "#ffffff"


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


def map_axes(ax, title):
    """Title a map and hide its axes (coordinates in feet mean nothing to a reader)."""
    ax.set_title(title, loc="left")
    ax.set_axis_off()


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


def fifth_labels(table, number_format):
    """Tick labels for five groups: the group number, then its range of values on a second line."""
    labels = []
    for i, (low, high) in enumerate(zip(table["lowest"], table["highest"])):
        labels.append(str(i + 1) + "\n" + number_format.format(low) + " to " + number_format.format(high))
    return labels


# ---------------------------------------------------------------------------
# Context: where the stations are
# ---------------------------------------------------------------------------

def fig01_stations_by_municipality():
    """Figure 1: every station in the station network, with the three towns that have the most stations in color."""
    tracts = load.area_tracts("network", residential_only=False)
    stations = load.station_points(load.stations_in(tracts))
    towns = tracts.dissolve(by="municipality").reset_index()    # one shape per city or town (dissolve, Lab 07)

    # stations in each city or town, to put in the legend
    station_towns = stations.merge(tracts[["GEOID", "municipality"]], on="GEOID")
    counts = station_towns.groupby("municipality").size()
    other_count = counts.drop(list(TOP_TOWN_COLORS)).sum()
    other_towns = len(counts) - len(TOP_TOWN_COLORS)

    fig, ax = plt.subplots(figsize=(10, 8))
    tract_colors = [TOP_TOWN_COLORS.get(town, OTHER_TOWN_COLOR) for town in tracts["municipality"]]
    tracts.plot(ax=ax, color=tract_colors, edgecolor="#ffffff", linewidth=0.3)
    towns.boundary.plot(ax=ax, color="#777777", linewidth=0.6)
    stations.plot(ax=ax, color=STATION_COLOR, markersize=6)

    names = [town + " (" + str(counts[town]) + " stations)" for town in TOP_TOWN_COLORS]
    names.append(str(other_towns) + " other cities and towns (" + str(other_count) + " stations)")
    class_legend(ax, "City or town", names, list(TOP_TOWN_COLORS.values()) + [OTHER_TOWN_COLOR], loc="upper left")
    ax.get_legend().set_bbox_to_anchor((1.0, 1.0))    # put the legend just outside the map, on the right
    map_axes(ax, "Bluebikes stations by city or town, station network, " + str(STUDY_YEAR)
             + " (" + str(len(stations)) + " stations)")
    print(len(stations), "stations in", len(tracts), "network tracts,", len(counts), "cities and towns")
    print(counts.sort_values(ascending=False).to_string())
    return save(fig, "fig01_stations_by_municipality.png")


# ---------------------------------------------------------------------------
# Question 1: walking access by neighborhood income
# ---------------------------------------------------------------------------

def fig02_coverage_three_counties():
    """Figure 2: trips per 1,000 residents in every tract of the three counties; gray = no station."""
    tracts = load.area_tracts("counties")
    network_outline = load.area_tracts("network").dissolve()    # the network as one shape (dissolve, Lab 07)
    stations = load.station_points(load.stations())

    # quantile classes for tracts with a station; tracts with no station are class 0 (gray)
    has_station = tracts["stations"] > 0
    groups, edges = quantile_groups(tracts.loc[has_station, "trips_per_1k_residents"], k=5)
    tracts["trip_class"] = 0
    tracts.loc[has_station, "trip_class"] = groups
    all_colors = [NO_DATA_GRAY] + RATE_COLORS
    names = ["no station"] + [f"{edges[i]:,.0f} to {edges[i + 1]:,.0f}" for i in range(5)]

    fig, ax = plt.subplots(figsize=(9, 9))
    tracts.plot(ax=ax, color=[all_colors[c] for c in tracts["trip_class"]], edgecolor=TRACT_EDGE, linewidth=0.2)
    network_outline.plot(ax=ax, facecolor="none", edgecolor="#000000", linewidth=0.8)
    stations.plot(ax=ax, color=STATION_COLOR, markersize=1.5)
    class_legend(ax, "Trips started per 1,000 residents\n(quantile classes; black line = station network)",
                 names, all_colors)
    map_axes(ax, "Trips per 1,000 residents, Suffolk, Middlesex and Norfolk Counties, " + str(STUDY_YEAR))
    print(f"{no_station_share(tracts)}% of residents in the three counties live in a tract with no station")
    return save(fig, "fig02_coverage_three_counties.png")


def fig03_walking_access_map():
    """Figure 3: tract income (quintiles), the edge of the area within a quarter mile of a station, and every station."""
    tracts = load.area_tracts("network")
    stations = load.station_points(load.stations())
    walk_area = gpd.GeoSeries([stations.buffer(WALK_DISTANCE_FT).union_all()], crs=stations.crs)
    network_stations = load.station_points(load.stations_in(load.area_tracts("network", residential_only=False)))
    colors, names = income_classes(tracts)

    fig, ax = plt.subplots(figsize=(9, 9))
    tracts.plot(ax=ax, color=colors, edgecolor=TRACT_EDGE, linewidth=0.3)
    walk_area.clip(tracts.union_all()).boundary.plot(ax=ax, color=STATION_COLOR, linewidth=1.2)
    network_stations.plot(ax=ax, color=STATION_COLOR, markersize=4)

    handles = [Patch(facecolor=c, edgecolor="#999999", linewidth=0.4, label=n)
               for n, c in zip(names + ["no estimate"], INCOME_COLORS + [NO_DATA_GRAY])]
    handles.append(Line2D([], [], color=STATION_COLOR, linewidth=1.2, label="edge of the quarter-mile walking area"))
    handles.append(Line2D([], [], marker="o", linestyle="", color=STATION_COLOR, markersize=4, label="station"))
    ax.legend(handles=handles, title="Median household income, US dollars (quintiles)", loc="lower left",
              frameon=False, fontsize=8, title_fontsize=9, alignment="left")
    map_axes(ax, "Quarter-mile walking areas around Bluebikes stations, on neighborhood income, station network, "
             + str(STUDY_YEAR))
    return save(fig, "fig03_walking_access_map.png",
                source=DATA_SOURCES + " Quarter-mile (1,320-foot) straight-line buffers around every station.")


def fig04_walking_access_by_income():
    """Figure 4: percent of residents within a quarter mile of a station, by income fifth, three study areas."""
    block_groups = load.block_group_shapes()
    stations = load.station_points(load.stations())
    tables = {area: walking_access_by_income_fifth(load.area_tracts(area), block_groups, stations) for area in AREAS}
    groups = np.arange(5)
    width = 0.27

    fig, ax = plt.subplots(figsize=(9, 5))
    for i, area in enumerate(AREAS):
        ax.bar(groups + (i - 1) * width, tables[area]["pct_within"], width,
               color=AREA_COLORS[area], label=AREA_NAMES[area])
    ax.set_xticks(groups)
    ax.set_xticklabels(["1\nlowest", "2", "3", "4", "5\nhighest"])
    ax.set_xlabel("Median household income group (quintiles of tracts, within each study area)")
    ax.set_ylabel("Residents within a quarter mile of a station (%)")
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:.0f}%")
    ax.legend(frameon=False, title="Study area", loc="upper left", bbox_to_anchor=(1.01, 1))    # beside the chart
    ax.set_title("Residents within a 5-minute walk of a Bluebikes station, by neighborhood income, three study areas, "
                 + str(STUDY_YEAR), loc="left")
    for area in AREAS:
        total = tables[area]["people_within"].sum() / tables[area]["people"].sum() * 100
        print(AREA_NAMES[area] + ":", list(tables[area]["pct_within"]), f"(all residents: {total:.1f}%)")
    return save(fig, "fig04_walking_access_by_income.png",
                source=DATA_SOURCES + " Block group population: ACS table B01003. Quarter-mile (1,320-foot) "
                "buffers around stations; residents estimated by area within each block group.")


def fig05_walking_distance_check():
    """Figure 5: percent of residents within an eighth, a quarter and a half mile of a station, by income fifth."""
    block_groups = load.block_group_shapes()
    stations = load.station_points(load.stations())
    tracts = load.area_tracts("network")
    distances = {"1/8 mile": 660, "1/4 mile": 1320, "1/2 mile": 2640}
    colors = [BLUES[1], BLUES[2], BLUES[4]]    # light to dark: shortest to longest walk
    groups = np.arange(5)
    width = 0.27

    fig, ax = plt.subplots(figsize=(9, 5))
    for i, (label, feet) in enumerate(distances.items()):
        table = walking_access_by_income_fifth(tracts, block_groups, stations, distance_ft=feet)
        ax.bar(groups + (i - 1) * width, table["pct_within"], width, color=colors[i], label=label)
        print(label + ":", list(table["pct_within"]))
    ax.set_xticks(groups)
    ax.set_xticklabels(["1\nlowest", "2", "3", "4", "5\nhighest"])
    ax.set_xlabel("Median household income group (quintiles of tracts)")
    ax.set_ylabel("Residents within that distance of a station (%)")
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:.0f}%")
    ax.legend(frameon=False, title="Walking distance", loc="upper left", bbox_to_anchor=(1.01, 1))
    ax.set_title("Residents near a Bluebikes station at three walking distances, by neighborhood income, "
                 "station network, " + str(STUDY_YEAR), loc="left")
    return save(fig, "fig05_walking_distance_check.png",
                source=DATA_SOURCES + " Block group population: ACS table B01003. Straight-line buffers around "
                "stations; residents estimated by area within each block group.")


# ---------------------------------------------------------------------------
# Use and income (the interactive maps, Figures 6 and 7, are in analysis/maps.py)
# ---------------------------------------------------------------------------

def fig08_income_fifths_by_area():
    """Figure 8: trips per resident in each income fifth, for each of the three study areas."""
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
    return save(fig, "fig08_income_fifths_by_area.png")


def fig09_scale_check():
    """Figure 9: share of stations and trips in each income fifth, with tracts vs. block groups (MAUP)."""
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
    return save(fig, "fig09_scale_check.png",
                source=DATA_SOURCES + " Block groups: ACS tables B19013 and B01003. Dashed line: 20%, an even split.")


# ---------------------------------------------------------------------------
# Question 2: who lives where use is lowest
# ---------------------------------------------------------------------------

def fig10_who_lives_where_use_is_lowest():
    """Figure 10: tracts with a station, in thirds by trips per resident: who lives there, and how many stations."""
    table = profile_by_use_third(load.area_tracts("network"))
    thirds = ["Least used", "Middle", "Most used"]
    colors = [BLUES[1], BLUES[2], BLUES[4]]    # light to dark blue, least to most used, as on the slides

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
    return save(fig, "fig10_who_lives_where_use_is_lowest.png")


def fig11_use_by_race_and_car_free():
    """Figure 11: trips and stations by fifths of the share Black or Hispanic, and trips by fifths of car-free households."""
    tracts = load.area_tracts("network")
    tracts["pct_black_or_hispanic"] = (tracts["black_nh"] + tracts["hispanic"]) / tracts["race_total"] * 100
    by_race = use_by_fifth(tracts, "pct_black_or_hispanic")
    by_car = use_by_fifth(tracts, "pct_hh_no_vehicle")
    race_label = "Share of residents who are Black or Hispanic\n(fifths of tracts)"
    car_label = "Share of households with no vehicle\n(fifths of tracts)"
    trips_label = "Trips started per resident in " + str(STUDY_YEAR)
    trips_top = max(by_race["trips_per_resident"].max(), by_car["trips_per_resident"].max()) * 1.15    # same scale for both trip panels
    stations_top = by_race["stations_per_10k"].max() * 1.15

    panels = [
        (by_race, "trips_per_resident", trips_label, BAR_COLOR, race_label, "Trips, by race and ethnicity", trips_top),
        (by_race, "stations_per_10k", "Stations per 10,000 residents", STATION_COLOR, race_label,
         "Stations, by race and ethnicity", stations_top),
        (by_car, "trips_per_resident", trips_label, BAR_COLOR, car_label, "Trips, by car ownership", trips_top),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.2))
    for ax, (table, column, ylabel, color, xlabel, title, top) in zip(axes, panels):
        values = table[column]
        ax.bar(range(5), values, color=color)
        for x, value in enumerate(values):    # write each bar's value just above it
            ax.text(x, value, f"{value:.2f}", ha="center", va="bottom", fontsize=9)
        ax.set_ylim(0, top)
        ax.set_xticks(range(5))
        ax.set_xticklabels(fifth_labels(table, "{:.0f}%"), fontsize=8)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title, loc="left")
    fig.suptitle("Bluebikes use and stations by neighborhood race, ethnicity and car ownership, station network, "
                 + str(STUDY_YEAR), x=0.01, ha="left")
    fig.tight_layout()
    print("By share Black or Hispanic:")
    print(by_race.to_string())
    print("\nBy share of households with no vehicle:")
    print(by_car.to_string())
    return save(fig, "fig11_use_by_race_and_car_free.png",
                source=DATA_SOURCES + " Race and ethnicity: ACS table B03002. Vehicles available: ACS table B08201.")


# ---------------------------------------------------------------------------
# Appendix: supporting figures
# ---------------------------------------------------------------------------

def figA1_trips_by_hour():
    """Figure A1: trips in each hour, weekdays vs. weekends (left) and members vs. casual riders (right)."""
    tracts = load.area_tracts("network", residential_only=False)
    by_hour = load.trips_by_hour(tracts)

    def hourly(rows):
        return rows.groupby("hour")["trips"].sum().reindex(range(24), fill_value=0)

    weekday = hourly(by_hour[~by_hour["is_weekend"]]) / WEEKDAYS
    weekend = hourly(by_hour[by_hour["is_weekend"]]) / WEEKEND_DAYS
    member = hourly(by_hour[by_hour["is_member"]])
    casual = hourly(by_hour[~by_hour["is_member"]])

    fig, axes = plt.subplots(1, 2, figsize=(16, 6.5))
    butterfly(axes[0], weekend, weekday, "Weekend", "Weekday", "Average trips started per day in that hour")
    butterfly(axes[1], casual, member, "Casual riders", "Members", "Trips started in " + str(STUDY_YEAR) + " in that hour")
    axes[0].set_title("Weekdays vs. weekends", loc="left", pad=22)
    axes[1].set_title("Members vs. casual riders", loc="left", pad=22)
    fig.suptitle("Bluebikes trips by hour of the day, station network, " + str(STUDY_YEAR), x=0.01, ha="left")
    fig.tight_layout()

    total = member.sum() + casual.sum()
    print(f"{total:,} trips; busiest hour starts at {(member + casual).idxmax()}:00")
    print(f"{member.sum() / total:.0%} by members, {casual.sum() / total:.0%} by casual riders")
    # afternoon: trips starting from 12:00 to 18:59
    print(f"started 12:00 to 18:59: {member.loc[12:18].sum() / member.sum():.0%} of member trips, "
          f"{casual.loc[12:18].sum() / casual.sum():.0%} of casual trips")
    return save(fig, "figA1_trips_by_hour.png")


def figA2_trip_distance():
    """Figure A2: one-way trips by straight-line distance, in half-mile bands."""
    tracts = load.area_tracts("network", residential_only=False)
    by_band = load.trips_by_distance(tracts)
    percent = by_band / by_band.sum() * 100

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(DISTANCE_LABELS, percent.values, color=BAR_COLOR)
    ax.set_xlabel("Straight-line distance from start to end station (miles)")
    ax.set_ylabel("Share of one-way trips (%)")
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:.0f}%")
    ax.set_title("Bluebikes one-way trips by straight-line distance, station network, " + str(STUDY_YEAR), loc="left")
    print(f"{by_band.sum():,} one-way trips; {percent.iloc[:3].sum():.0f}% are under 1.5 miles")
    return save(fig, "figA2_trip_distance.png")


def figA3_station_use_vs_income():
    """Figure A3: each station's 2024 trips against its tract's median household income."""
    tracts = load.area_tracts("network")
    stations = load.stations_in(tracts).merge(tracts[["GEOID", "median_hh_income"]], on="GEOID")
    plotted = stations.dropna(subset=["median_hh_income"])

    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.scatter(plotted["median_hh_income"], plotted["trips_started"], s=18, alpha=0.6,
               color=BAR_COLOR, edgecolors="none")
    ax.set_xlabel("Median household income of the station's tract (US dollars)")
    ax.set_ylabel("Trips started at the station in " + str(STUDY_YEAR))
    ax.xaxis.set_major_formatter(lambda x, _: f"${x / 1000:,.0f}k")
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:,.0f}")
    ax.set_title("Bluebikes station use vs. neighborhood income, station network, " + str(STUDY_YEAR), loc="left")
    print(len(plotted), "stations plotted;", len(stations) - len(plotted), "left out (tract has no income estimate)")
    return save(fig, "figA3_station_use_vs_income.png")
