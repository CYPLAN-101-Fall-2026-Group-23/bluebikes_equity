"""The interactive maps (Figures 10 and 11 on the website), made with lonboard.

Each map is saved as a standalone HTML page in visualizations/, which the website
shows in an iframe. The helper functions at the top build the legends and save the pages.
"""

import geopandas as gpd
import numpy as np
import pandas as pd
from ipywidgets import HTML, IntRangeSlider, VBox, jsdlink
from ipywidgets.embed import dependency_state, embed_minimal_html
from lonboard import Map, PolygonLayer, ScatterplotLayer
from lonboard.layer_extension import DataFilterExtension

from analysis import load
from analysis.config import (
    VIS, DATA_SOURCES, NO_DATA_GRAY, INCOME_COLORS, TRIP_COLORS, STATION_TRIP_BREAKS, STATION_TRIP_NAMES,
    STUDY_YEAR, hex_to_rgb,
)

MAP_VIEW = {"longitude": -71.09, "latitude": 42.35, "zoom": 10.8}    # where the maps open

# lonboard wants colors as [red, green, blue] numbers, one row per class
GRAY_RGB = hex_to_rgb(NO_DATA_GRAY)
INCOME_RAMP = np.array([GRAY_RGB] + [hex_to_rgb(c) for c in INCOME_COLORS], dtype="uint8")    # 0 = no estimate
TRIP_RAMP = np.array([GRAY_RGB] + [hex_to_rgb(c) for c in TRIP_COLORS], dtype="uint8")        # 0 = no trips
CIRCLE_RAMP = np.array([hex_to_rgb(c) for c in TRIP_COLORS], dtype="uint8")
CIRCLE_SIZES = np.array([2.5, 4, 5.5, 7.5, 10])    # station circle radius for each trip class, in screen pixels


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def one_value_slider_css(digits):
    """Return CSS that makes a range slider look and work like a one-value slider.

    Lonboard's filter needs a range, so the month slider is a range slider whose left end
    stays at the lowest value. This CSS hides the left handle, stops clicks on the bar (so
    only the right handle moves), hides the colored bar between the handles, and trims the
    readout so it shows only the right number, for example "07" instead of "01 - 07".

    It only changes sliders marked with slider.add_class("one-value-slider"), so other
    sliders on the page, such as the two-handle income slider in Figure 11, keep both handles.

    digits: how many digits the right number has, for example 2 for months 01 to 12
    """
    s = ".one-value-slider "
    width = str(0.65 * digits) + "em"
    return (
        "<style>"
        + s + ".noUi-handle-lower {display: none !important;}"
        + s + ".noUi-base {pointer-events: none;}"
        + s + ".noUi-handle-upper {pointer-events: auto;}"
        + s + ".noUi-connect {background: transparent !important;}"
        + s + ".widget-readout {display: flex !important; justify-content: flex-end; overflow: hidden;"
        " width: " + width + " !important; min-width: 0 !important; max-width: " + width + " !important;}"
        "</style>"
    )


def rgb(color):
    """Turn a [red, green, blue] color into CSS text, for example "rgb(242,240,247)"."""
    return "rgb(" + str(color[0]) + "," + str(color[1]) + "," + str(color[2]) + ")"


def color_legend(title, names, colors):
    """Return HTML for a legend title and one colored square per class.

    names:  the label of each class, for example "$21k to $72k"
    colors: one [red, green, blue] color per class, in the same order
    """
    html = "<b>" + title + "</b><br>"
    for name, color in zip(names, colors):
        html += (
            '<span style="margin-right:14px"><span style="display:inline-block;width:12px;height:12px;'
            'margin-right:4px;background:' + rgb(color) + '"></span>' + name + "</span>"
        )
    return html


def circle_legend(title, names, sizes, colors):
    """Return HTML for a legend title and one circle per class, drawn at its real size and color.

    sizes: the circle radius of each class, in screen pixels
    """
    html = "<b>" + title + "</b><br>"
    for name, size, color in zip(names, sizes, colors):
        diameter = str(2 * size) + "px"
        html += (
            '<span style="display:inline-block;margin:4px 14px 4px 0;vertical-align:middle">'
            '<span style="display:inline-block;vertical-align:middle;border-radius:50%;border:1px solid white;'
            "width:" + diameter + ";height:" + diameter + ";background:" + rgb(color) + '"></span> '
            + name + "</span>"
        )
    return html


def save_map_page(items, links, filename, title):
    """Save a lonboard map, its title and its slider as one standalone HTML page.

    Map.to_html() saves only the map, so a slider would stop working. This saves every
    widget in items, plus the links that connect a slider to the map, in one file.

    items:    the widgets to show, top to bottom (for example a title, a slider and a map)
    links:    the jsdlink objects that connect each slider to its map layer
    filename: the file name inside visualizations/
    title:    the browser tab title
    """
    page = VBox(items)
    embed_minimal_html(
        VIS / filename,
        views=[page],
        title=title,
        state=dependency_state([page] + links, drop_defaults=False),
        drop_defaults=False,
    )
    print("saved", filename)
    return page


# ---------------------------------------------------------------------------
# Figure 10: trips per 1,000 residents, by tract and month
# ---------------------------------------------------------------------------

def fig10_trips_by_month_map():
    """Figure 10: trips started per 1,000 residents in each network tract, with a month slider.

    Classification: quantiles, with zero as its own class. Many tract-months have no trips at
    all, while a few downtown tracts pass several thousand trips per 1,000 residents, so an
    equal-interval scale would put almost every tract in the lowest color. Tract-months with
    zero trips get their own gray class, and the rest are split into five classes with the
    same number of tract-months in each.

    How the slider shows one month: lonboard's filter only accepts a range, so the slider is
    really a range that always starts at January (see one_value_slider_css). Each tract's
    months are drawn in order, January first, and the layer is opaque, so the month picked
    is drawn on top and is the only one you see. With the slider on 7, the filter keeps
    January to July, and July covers the other six.
    """
    tracts = load.area_tracts("network").to_crs(4326)    # lonboard wants longitude and latitude
    by_month = load.tract_trips_by_month(tracts)

    tract_months = tracts[["GEOID", "NAMELSAD", "municipality", "population", "median_hh_income",
                           "pct_hh_no_vehicle", "geometry"]].merge(by_month, on="GEOID")
    tract_months["trips_per_1k"] = (tract_months["trips"] / tract_months["population"] * 1000).round(1)

    has_trips = tract_months["trips_per_1k"] > 0
    groups, edges = pd.qcut(tract_months.loc[has_trips, "trips_per_1k"], q=5, labels=False, retbins=True)
    tract_months["class"] = 0                          # class 0: no trips
    tract_months.loc[has_trips, "class"] = groups + 1  # classes 1 to 5: quantiles of the rest

    class_names = ["0", f"above 0 to {edges[1]:,.0f}"]
    for i in range(1, 5):
        class_names.append(f"{edges[i]:,.0f} to {edges[i + 1]:,.0f}")

    layer = PolygonLayer.from_geopandas(
        tract_months,
        get_fill_color=TRIP_RAMP[tract_months["class"]],     # one color per row, by class
        get_line_color=[255, 255, 255],
        line_width_min_pixels=0.3,
        opacity=1,                                           # opaque, so only the top month shows
        pickable=True,
        extensions=[DataFilterExtension(filter_size=1)],     # turn on filtering (Lab 11)
        get_filter_value=tract_months["month_num"],          # filter rows by their month
        filter_range=[1, 7],                                 # January to July: July is drawn on top
    )
    month_map = Map(layer, view_state=MAP_VIEW, show_tooltip=True)
    month_map.height = "600px"

    # the left end stays at January; only the right end moves, and it is the month shown
    slider = IntRangeSlider(value=(1, 7), min=1, max=12, description="Month", readout_format="02d")
    slider.add_class("one-value-slider")
    link = jsdlink((slider, "value"), (layer, "filter_range"))    # the slider sets the filter

    title = HTML(
        one_value_slider_css(digits=2)
        + "<b>Bluebikes trips started per 1,000 residents, by census tract and month, station network, "
        + str(STUDY_YEAR) + "</b><br>"
        "Drag the slider to pick a month (01 = January, 12 = December). "
        "Hover over a tract for its income and trips.<br><br>"
        + color_legend("Trips started per 1,000 residents (quantile classes, 0 shown separately)", class_names, TRIP_RAMP)
        + "<br><small>" + DATA_SOURCES + "</small>"
    )
    print(len(tracts), "tracts x 12 months =", len(tract_months), "rows; classes:", class_names)
    return save_map_page([title, slider, month_map], [link], "fig10_trips_by_month_map.html",
                         "Bluebikes trips per 1,000 residents by month")


# ---------------------------------------------------------------------------
# Figure 11: trips per station on top of neighborhood income
# ---------------------------------------------------------------------------

def fig11_station_income_map():
    """Figure 11: every station, sized by 2024 trips, on tracts colored by income fifth, with an income slider.

    Tract classification: quantiles (five groups with the same number of tracts), the same
    classes as Figure 8. Station circles: the five fixed trip classes in analysis/config.py.
    The slider shows only the tracts and stations in the income groups picked.
    """
    tracts = load.area_tracts("network").to_crs(4326)
    groups, edges = pd.qcut(tracts["median_hh_income"], q=5, labels=False, retbins=True)
    tracts["income_group"] = (groups + 1).fillna(0).astype(int)    # 1 to 5, and 0 for no estimate
    income_names = [str(i + 1) + ": $" + str(round(edges[i] / 1000)) + "k to $" + str(round(edges[i + 1] / 1000)) + "k"
                    for i in range(5)]

    income_layer = PolygonLayer.from_geopandas(
        tracts[["GEOID", "NAMELSAD", "municipality", "population", "median_hh_income", "income_group", "geometry"]],
        get_fill_color=INCOME_RAMP[tracts["income_group"]],
        get_line_color=[255, 255, 255],
        line_width_min_pixels=0.3,
        opacity=0.6,
        pickable=True,
        extensions=[DataFilterExtension(filter_size=1)],    # so the income slider can hide tracts
        get_filter_value=tracts["income_group"],
        filter_range=[0, 5],                                # start with every group
    )

    # each station gets the income group of its tract; stations in non-residential tracts get 0
    stations = load.stations_in(load.area_tracts("network", residential_only=False))
    stations = stations.merge(tracts[["GEOID", "median_hh_income", "income_group"]], on="GEOID", how="left")
    stations["income_group"] = stations["income_group"].fillna(0).astype(int)
    stations["casual_trips"] = stations["trips_started"] - stations["member_trips"]
    stations["pct_member"] = (stations["member_trips"] / stations["trips_started"] * 100).round(1)
    stations["trip_class"] = pd.cut(stations["trips_started"], bins=STATION_TRIP_BREAKS, labels=False)
    stations = stations.sort_values("trips_started", ascending=False)    # busiest first, so small circles stay on top

    station_points = gpd.GeoDataFrame(
        stations[["station_name", "trips_started", "member_trips", "casual_trips", "pct_member", "median_hh_income"]],
        geometry=gpd.points_from_xy(stations["lon"], stations["lat"]),
        crs=4326,
    )
    station_layer = ScatterplotLayer.from_geopandas(
        station_points,
        get_radius=CIRCLE_SIZES[stations["trip_class"]],
        radius_units="pixels",    # circles stay the same size when you zoom, so they match the legend
        get_fill_color=CIRCLE_RAMP[stations["trip_class"]],
        stroked=True,
        get_line_color=[255, 255, 255],
        line_width_min_pixels=0.5,
        pickable=True,
        extensions=[DataFilterExtension(filter_size=1)],    # so the income slider can hide stations
        get_filter_value=stations["income_group"],
        filter_range=[0, 5],
    )

    station_map = Map([income_layer, station_layer], view_state=MAP_VIEW, show_tooltip=True)
    station_map.height = "650px"

    # one slider controls both layers
    slider = IntRangeSlider(value=(0, 5), min=0, max=5, description="Income group")
    tract_link = jsdlink((slider, "value"), (income_layer, "filter_range"))
    station_link = jsdlink((slider, "value"), (station_layer, "filter_range"))

    title = HTML(
        "<b>Where Bluebikes trips started, and neighborhood income, station network, " + str(STUDY_YEAR) + "</b><br>"
        "Each circle is a station. Bigger, darker circles had more trips start there. "
        "Move the slider to show only some income groups (0 = no estimate, 1 = lowest fifth, 5 = highest fifth). "
        "Hover over a circle or a tract for details.<br><br>"
        + circle_legend("Trips started at the station in " + str(STUDY_YEAR), STATION_TRIP_NAMES, CIRCLE_SIZES, CIRCLE_RAMP)
        + "<br>" + color_legend("Median household income of the tract (quintiles)", ["0: no estimate"] + income_names, INCOME_RAMP)
        + "<br><small>" + DATA_SOURCES + "</small>"
    )
    print(len(tracts), "tracts,", len(stations), "stations")
    return save_map_page([title, slider, station_map], [tract_link, station_link], "fig11_station_income_map.html",
                         "Where Bluebikes trips started, and neighborhood income")
