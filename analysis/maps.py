"""The interactive maps (Figures 10 and 11 on the website).

Figure 10 is an animated Plotly map with a month slider (animation_frame, as in the
Week 9 Plotly Express lecture). Figure 11 is a lonboard map with hover details (as in
Lab 11). Each is saved as a standalone HTML page in visualizations/, which the website
shows in an iframe.
"""

import geopandas as gpd
import numpy as np
import pandas as pd
import plotly.express as px
from lonboard import Map, PolygonLayer, ScatterplotLayer

from analysis import load
from analysis.classify import quantile_groups
from analysis.config import (
    VIS, DATA_SOURCES, NO_DATA_GRAY, NO_DATA_RGB, TRIP_COLORS, INCOME_RGB, TRIP_RGB,
    STATION_TRIP_BREAKS, STATION_TRIP_NAMES, STUDY_YEAR,
)

MAP_CENTER = {"lat": 42.35, "lon": -71.09}    # where the maps open
MAP_ZOOM = 10.8
CIRCLE_SIZES = [2.5, 4, 5.5, 7.5, 10]           # station circle radius for each trip class, in screen pixels


# ---------------------------------------------------------------------------
# Figure 10: trips per 1,000 residents, by tract and month (animated)
# ---------------------------------------------------------------------------

def fig10_trips_by_month_map():
    """Figure 10: trips started per 1,000 residents in each network tract, one frame per month.

    Classification: quantiles, with zero as its own class. Many tract-months have no trips at
    all, while a few downtown tracts pass several thousand trips per 1,000 residents, so an
    equal-interval scale would put almost every tract in the lowest color. Tract-months with
    zero trips get their own gray class, and the rest are split into five classes with the
    same number of tract-months in each. The classes are set over all 12 months together,
    so a color means the same thing in every month.
    """
    tracts = load.area_tracts("network")
    tracts["geometry"] = tracts.simplify(30)    # drop detail under 30 feet, so the web page loads faster
    tracts = tracts.to_crs(4326)                # web maps want longitude and latitude

    by_month = load.tract_trips_by_month(tracts)
    tract_months = by_month.merge(tracts[["GEOID", "NAMELSAD", "municipality", "population", "median_hh_income"]],
                                  on="GEOID")
    tract_months["trips_per_1k"] = (tract_months["trips"] / tract_months["population"] * 1000).round(1)

    # class 0: no trips; classes 1 to 5: quantiles of the tract-months that had trips
    has_trips = tract_months["trips_per_1k"] > 0
    groups, edges = quantile_groups(tract_months.loc[has_trips, "trips_per_1k"], k=5)
    tract_months["trip_class"] = 0
    tract_months.loc[has_trips, "trip_class"] = groups

    class_names = ["0 (no trips)", f"above 0 to {edges[1]:,.0f}"]
    for i in range(1, 5):
        class_names.append(f"{edges[i]:,.0f} to {edges[i + 1]:,.0f}")

    # one solid block of color per class (0 to 5), instead of a smooth gradient
    colors = [NO_DATA_GRAY] + TRIP_COLORS
    color_scale = []
    for i, color in enumerate(colors):
        color_scale.append([i / 6, color])
        color_scale.append([(i + 1) / 6, color])

    fig = px.choropleth_map(
        tract_months,
        geojson=tracts[["GEOID", "geometry"]].__geo_interface__,    # the tract shapes
        locations="GEOID",                       # the column of tract_months that names the tract
        featureidkey="properties.GEOID",         # the matching name in the shapes
        color="trip_class",
        color_continuous_scale=color_scale,
        range_color=[-0.5, 5.5],                 # class i sits in the middle of its color block
        animation_frame="month",                 # one frame per month, with a play button and slider
        hover_name="NAMELSAD",
        hover_data={"municipality": True, "trips_per_1k": True, "trips": True, "median_hh_income": ":$,.0f",
                    "trip_class": False, "GEOID": False, "month": False},
        labels={"municipality": "City or town", "trips_per_1k": "Trips per 1,000 residents",
                "trips": "Trips started", "median_hh_income": "Median household income", "month": "Month"},
        map_style="carto-positron",
        center=MAP_CENTER,
        zoom=MAP_ZOOM,
        opacity=0.85,
        height=700,
        title=("Bluebikes trips started per 1,000 residents, by census tract and month, station network, "
               + str(STUDY_YEAR) + "<br><sup>Press play or drag the slider to change the month. "
               "Hover over a tract for details.</sup>"),
    )
    fig.update_coloraxes(colorbar_title="Trips per 1,000<br>residents<br>(quantile classes,<br>0 shown separately)",
                         colorbar_tickvals=[0, 1, 2, 3, 4, 5], colorbar_ticktext=class_names)
    fig.update_traces(marker_line_color="white", marker_line_width=0.3)
    fig.add_annotation(text=DATA_SOURCES.replace("\n", "<br>"), x=0, y=-0.12, xref="paper", yref="paper",
                       showarrow=False, align="left", xanchor="left", font_size=10)
    fig.update_layout(margin={"l": 20, "r": 20, "t": 80, "b": 120})

    fig.write_html(VIS / "fig10_trips_by_month_map.html", include_plotlyjs="cdn")
    print(len(tracts), "tracts x 12 months =", len(tract_months), "rows; classes:", class_names)
    print("saved fig10_trips_by_month_map.html")
    return fig


# ---------------------------------------------------------------------------
# Figure 11: trips per station on top of neighborhood income
# ---------------------------------------------------------------------------

def legend_html(title, names, colors, round_dots=False):
    """Return HTML for a legend: a title and one colored square (or dot) per class, as in Lab 11.

    names:  the label of each class
    colors: one [red, green, blue] color per class, in the same order
    """
    shape = "border-radius:50%;" if round_dots else ""
    html = "<b>" + title + "</b><br>"
    for name, c in zip(names, colors):
        html += ('<span style="margin-right:14px"><span style="display:inline-block;width:12px;height:12px;'
                 + shape + "margin-right:4px;background:rgb(" + str(c[0]) + "," + str(c[1]) + "," + str(c[2])
                 + ')"></span>' + name + "</span>")
    return html


def fig11_station_income_map():
    """Figure 11: every station, sized by 2024 trips, on tracts colored by income fifth.

    Tract classification: quantiles (five groups with the same number of tracts), the same
    classes as Figure 8. Station circles: the five fixed trip classes in analysis/config.py.
    Hover over a tract or a station for its details.
    """
    tracts = load.area_tracts("network").to_crs(4326)    # lonboard wants longitude and latitude
    groups, edges = quantile_groups(tracts["median_hh_income"], k=5)
    tracts["income_group"] = groups                     # 1 to 5, and 0 for no estimate
    income_names = []
    for i in range(5):
        income_names.append(str(i + 1) + ": $" + str(round(edges[i] / 1000)) + "k to $"
                            + str(round(edges[i + 1] / 1000)) + "k")

    tract_colors = []
    for g in tracts["income_group"]:
        if g == 0:
            tract_colors.append(NO_DATA_RGB)
        else:
            tract_colors.append(INCOME_RGB[g - 1])

    income_layer = PolygonLayer.from_geopandas(
        tracts[["NAMELSAD", "municipality", "population", "median_hh_income", "income_group", "geometry"]],
        get_fill_color=np.array(tract_colors, dtype="uint8"),    # one [r, g, b] per tract, as in Lab 11
        get_line_color=[255, 255, 255],
        line_width_min_pixels=0.3,
        opacity=0.6,
        pickable=True,
    )

    # station details for the hover box, and a trip class (0 to 4) for each circle's size and color
    stations = load.stations_in(load.area_tracts("network", residential_only=False))
    stations["casual_trips"] = stations["trips_started"] - stations["member_trips"]
    stations["pct_member"] = (stations["member_trips"] / stations["trips_started"] * 100).round(1)
    stations["trip_class"] = pd.cut(stations["trips_started"], bins=STATION_TRIP_BREAKS, labels=False)
    stations = stations.sort_values("trips_started", ascending=False)    # busiest first, so small circles stay on top

    station_points = gpd.GeoDataFrame(
        stations[["station_name", "trips_started", "member_trips", "casual_trips", "pct_member"]],
        geometry=gpd.points_from_xy(stations["lon"], stations["lat"]),
        crs=4326,
    )
    station_layer = ScatterplotLayer.from_geopandas(
        station_points,
        get_radius=np.array([CIRCLE_SIZES[c] for c in stations["trip_class"]]),
        radius_units="pixels",    # circles stay the same size when you zoom, so they match the legend
        get_fill_color=np.array([TRIP_RGB[c] for c in stations["trip_class"]], dtype="uint8"),
        stroked=True,
        get_line_color=[255, 255, 255],
        line_width_min_pixels=0.5,
        pickable=True,
    )

    view = {"longitude": MAP_CENTER["lon"], "latitude": MAP_CENTER["lat"], "zoom": MAP_ZOOM}
    station_map = Map([income_layer, station_layer], view_state=view, show_tooltip=True)
    station_map.height = "650px"

    # Map.to_html saves only the map, so we add the title and legends at the top of the page ourselves
    filename = VIS / "fig11_station_income_map.html"
    station_map.to_html(filename, title="Where Bluebikes trips started, and neighborhood income")
    header = (
        '<div style="font-family:sans-serif;font-size:13px;margin:8px">'
        "<b>Where Bluebikes trips started, and neighborhood income, station network, " + str(STUDY_YEAR) + "</b><br>"
        "Each circle is a station. Bigger, darker circles had more trips start there. "
        "Hover over a circle or a tract for details.<br><br>"
        + legend_html("Trips started at the station in " + str(STUDY_YEAR), STATION_TRIP_NAMES, TRIP_RGB, round_dots=True)
        + "<br>" + legend_html("Median household income of the tract (quintiles)", ["0: no estimate"] + income_names,
                               [NO_DATA_RGB] + INCOME_RGB)
        + "<br><small>" + DATA_SOURCES + "</small></div>"
    )
    page = filename.read_text()
    page = page.replace("<body>", "<body>" + header, 1)
    filename.write_text(page)

    print(len(tracts), "tracts,", len(stations), "stations")
    print("saved fig11_station_income_map.html")
    return station_map
