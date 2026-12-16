"""The static figures (PNG), in the order they appear on the website.

Each function draws one figure, saves it to visualizations/ as figNN_name.png and
returns it. The numbers match the figure numbers on the website: 1 to 7. Figures 4 and 5 are the interactive maps, in analysis/maps.py.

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
    VIS, AREAS, AREA_NAMES, AREA_COLORS, DATA_SOURCES, NO_DATA_GRAY, INCOME_COLORS, RATE_COLORS, BAR_COLOR,
    STATION_COLOR, WALK_DISTANCE_FT, STUDY_YEAR,
)
from analysis.equity import (
    trips_by_income_fifth, no_station_share, walking_access_by_income_fifth, use_by_fifth,
)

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


def fifth_labels(table, number_format):
    """Tick labels for five groups: the group number, then its range of values on a second line."""
    labels = []
    for i, (low, high) in enumerate(zip(table["lowest"], table["highest"])):
        labels.append(str(i + 1) + "\n" + number_format.format(low) + " to " + number_format.format(high))
    return labels


# ---------------------------------------------------------------------------
# Question 1: walking access by neighborhood income
# ---------------------------------------------------------------------------

def fig01_coverage_three_counties():
    """Figure 1: trips per 1,000 residents in every tract of the three counties; gray = no station."""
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
    return save(fig, "fig01_coverage_three_counties.png")


def fig02_walking_access_map():
    """Figure 2: tract income (quintiles), the edge of the area within a quarter mile of a station, and every station."""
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
    return save(fig, "fig02_walking_access_map.png",
                source=DATA_SOURCES + " Quarter-mile (1,320-foot) straight-line buffers around every station.")


def fig03_walking_access_by_income():
    """Figure 3: percent of residents within a quarter mile of a station, by income fifth, three study areas."""
    block_groups = load.block_group_shapes()
    stations = load.station_points(load.stations())
    tables = {area: walking_access_by_income_fifth(load.area_tracts(area), block_groups, stations) for area in AREAS}
    groups = np.arange(5)
    width = 0.27

    fig, ax = plt.subplots(figsize=(9, 5))
    for i, area in enumerate(AREAS):
        values = tables[area]["pct_within"]
        ax.bar(groups + (i - 1) * width, values, width, color=AREA_COLORS[area], label=AREA_NAMES[area])
        for x, value in enumerate(values):    # write each bar's value just above it
            ax.text(x + (i - 1) * width, value, f"{value:.1f}", ha="center", va="bottom", fontsize=7)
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
    return save(fig, "fig03_walking_access_by_income.png",
                source=DATA_SOURCES + " Block group population: ACS table B01003. Quarter-mile (1,320-foot) "
                "buffers around stations; residents estimated by area within each block group.")


# ---------------------------------------------------------------------------
# Use and income (the interactive maps, Figures 4 and 5, are in analysis/maps.py)
# ---------------------------------------------------------------------------

def fig06_income_fifths_by_area():
    """Figure 6: trips per resident in each income fifth, for each of the three study areas."""
    tables = {area: trips_by_income_fifth(load.area_tracts(area)) for area in AREAS}
    groups = np.arange(5)
    width = 0.27

    fig, ax = plt.subplots(figsize=(9.5, 5))
    for i, area in enumerate(AREAS):
        values = tables[area]["trips_per_resident"]
        ax.bar(groups + (i - 1) * width, values, width, color=AREA_COLORS[area], label=AREA_NAMES[area])
        for x, value in enumerate(values):    # write each bar's value just above it
            ax.text(x + (i - 1) * width, value, f"{value:.2f}", ha="center", va="bottom", fontsize=7)
    top = max(tables[area]["trips_per_resident"].max() for area in AREAS)
    ax.set_ylim(0, top * 1.1)    # leave room above the tallest bar for its label
    ax.set_xticks(groups)
    ax.set_xticklabels(["1\nlowest", "2", "3", "4", "5\nhighest"])
    ax.set_xlabel("Median household income group (quintiles of tracts, within each study area)")
    ax.set_ylabel("Trips started per resident in " + str(STUDY_YEAR))
    ax.legend(frameon=False, title="Study area")
    ax.set_title("Bluebikes trips per resident by neighborhood income, three study areas, " + str(STUDY_YEAR), loc="left")
    for area in AREAS:
        print(AREA_NAMES[area] + ":", list(tables[area]["trips_per_resident"]))
    return save(fig, "fig06_income_fifths_by_area.png")


# ---------------------------------------------------------------------------
# Question 2: who lives where use is lowest
# ---------------------------------------------------------------------------

def fig07_use_by_race_and_car_free():
    """Figure 7: trips and stations by fifths of the share Black or Hispanic, and trips by fifths of car-free households."""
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
    return save(fig, "fig07_use_by_race_and_car_free.png",
                source=DATA_SOURCES + " Race and ethnicity: ACS table B03002. Vehicles available: ACS table B08201.")
