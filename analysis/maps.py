"""The interactive maps (Figures 6 and 7 on the website), made with lonboard (Labs 9 and 11).

Figure 6 has a month slider and Figure 7 has an income-group slider. Both sliders drive
lonboard's DataFilterExtension (Lab 11), and both maps show details when you hover. Each is
saved as a standalone HTML page in visualizations/, which the website shows in an iframe.
"""

import geopandas as gpd
import numpy as np
import pandas as pd
from ipywidgets import HTML, IntRangeSlider, VBox, jsdlink
from ipywidgets.embed import dependency_state, embed_minimal_html
from lonboard import Map, PolygonLayer, ScatterplotLayer
from lonboard.layer_extension import DataFilterExtension

from analysis import load
from analysis.classify import quantile_groups
from analysis.config import (
    VIS, DATA_SOURCES, NO_DATA_RGB, INCOME_RGB, TRIP_RGB, RATE_RGB, STATION_TRIP_BREAKS, STATION_TRIP_NAMES, STUDY_YEAR,
)

MAP_VIEW = {"longitude": -71.09, "latitude": 42.35, "zoom": 10.8}    # where the maps open
CIRCLE_SIZES = [2.5, 4, 5.5, 7.5, 10]    # station circle radius for each trip class, in screen pixels


# ---------------------------------------------------------------------------
# Helpers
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


def one_value_slider_css(digits):
    """Return CSS that makes a range slider look and work like a one-value slider.

    Lonboard's filter needs a range, so the month slider is a range slider whose left end
    stays at the lowest value. This CSS hides the left handle, stops clicks on the bar (so
    only the right handle moves), hides the colored bar between the handles, and trims the
    readout so it shows only the right number, for example "07" instead of "01 - 07".
    It only changes sliders marked with slider.add_class("one-value-slider").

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
# Figure 6: trips per 1,000 residents, by tract and month (month slider)
# ---------------------------------------------------------------------------

def fig06_trips_by_month_map():
    """Figure 6: trips started per 1,000 residents in each network tract, with a month slider.

    Classification: quantiles, with zero as its own class. Many tract-months have no trips at
    all, while a few downtown tracts pass several thousand trips per 1,000 residents, so an
    equal-interval scale would put almost every tract in the lowest color. Tract-months with
    zero trips get their own gray class, and the rest are split into five classes with the
    same number of tract-months in each. The classes are set over all 12 months together,
    so a color means the same thing in every month.

    How the slider shows one month: lonboard's filter (DataFilterExtension, Lab 11) only
    accepts a range, so the slider is really a range that always starts at January (see
    one_value_slider_css). Each tract is drawn 12 times, January first, and the layer is
    opaque, so the month picked is drawn on top and is the only one you see. With the slider
    on 7, the filter keeps January to July, and July covers the other six.
    """
    tracts = load.area_tracts("network").to_crs(4326)    # lonboard wants longitude and latitude
    by_month = load.tract_trips_by_month(tracts)
    by_month["month_num"] = by_month["month"].str[-2:].astype(int)    # "2024-07" becomes 7

    tract_months = tracts[["GEOID", "NAMELSAD", "municipality", "population", "median_hh_income",
                           "geometry"]].merge(by_month, on="GEOID")
    tract_months = tract_months.sort_values("month_num", kind="stable")    # January first, December last
    tract_months["trips_per_1k"] = (tract_months["trips"] / tract_months["population"] * 1000).round(1)

    # class 0: no trips; classes 1 to 5: quantiles of the tract-months that had trips
    has_trips = tract_months["trips_per_1k"] > 0
    groups, edges = quantile_groups(tract_months.loc[has_trips, "trips_per_1k"], k=5)
    tract_months["trip_class"] = 0
    tract_months.loc[has_trips, "trip_class"] = groups

    class_names = ["0 (no trips)", f"above 0 to {edges[1]:,.0f}"]
    for i in range(1, 5):
        class_names.append(f"{edges[i]:,.0f} to {edges[i + 1]:,.0f}")
    class_colors = [NO_DATA_RGB] + RATE_RGB    # blue, like the other tract maps

    layer = PolygonLayer.from_geopandas(
        tract_months,
        get_fill_color=np.array([class_colors[c] for c in tract_months["trip_class"]], dtype="uint8"),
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
        + legend_html("Trips started per 1,000 residents (quantile classes, 0 shown separately)",
                      class_names, class_colors)
        + "<br><small>" + DATA_SOURCES + "</small>"
    )
    print(len(tracts), "tracts x 12 months =", len(tract_months), "rows; classes:", class_names)
    return save_map_page([title, slider, month_map], [link], "fig06_trips_by_month_map.html",
                         "Bluebikes trips per 1,000 residents by month")


# ---------------------------------------------------------------------------
# Figure 7: trips per station on top of neighborhood income
# ---------------------------------------------------------------------------

def fig07_station_income_map():
    """Figure 7: every station, sized by 2024 trips, on tracts colored by income fifth, with an income slider.

    Tract classification: quantiles (five groups with the same number of tracts), the same
    classes as Figure 3. Station circles: the five fixed trip classes in analysis/config.py.
    Hover over a tract or a station for its details.

    The slider has two handles and picks a range of income groups, for example 1 to 2 for the
    two lowest fifths. It filters the tracts and the stations together: each station gets the
    income group of the tract it sits in. Group 0 is tracts with no income estimate, plus
    stations in tracts with no residents (parks, the airport), so nothing is left out of the map.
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
        extensions=[DataFilterExtension(filter_size=1)],    # turn on filtering (Lab 11)
        get_filter_value=tracts["income_group"],            # filter tracts by their income group
        filter_range=[0, 5],                                # start with every group showing
    )

    # station details for the hover box, and a trip class (0 to 4) for each circle's size and color
    stations = load.stations_in(load.area_tracts("network", residential_only=False))
    stations["casual_trips"] = stations["trips_started"] - stations["member_trips"]
    stations["pct_member"] = (stations["member_trips"] / stations["trips_started"] * 100).round(1)
    stations["trip_class"] = pd.cut(stations["trips_started"], bins=STATION_TRIP_BREAKS, labels=False)
    # each station gets its tract's income group; stations in tracts with no residents get 0
    group_of_tract = dict(zip(tracts["GEOID"], tracts["income_group"]))
    stations["income_group"] = stations["GEOID"].map(group_of_tract).fillna(0).astype(int)
    stations = stations.sort_values("trips_started", ascending=False)    # busiest first, so small circles stay on top

    station_points = gpd.GeoDataFrame(
        stations[["station_name", "trips_started", "member_trips", "casual_trips", "pct_member", "income_group"]],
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
        extensions=[DataFilterExtension(filter_size=1)],
        get_filter_value=stations["income_group"],          # filter stations by their tract's income group
        filter_range=[0, 5],
    )

    station_map = Map([income_layer, station_layer], view_state=MAP_VIEW, show_tooltip=True)
    station_map.height = "650px"

    # one two-handle slider moves the filter on both layers, so tracts and stations stay in step
    slider = IntRangeSlider(value=(0, 5), min=0, max=5, description="Income group")
    links = [jsdlink((slider, "value"), (income_layer, "filter_range")),
             jsdlink((slider, "value"), (station_layer, "filter_range"))]

    title = HTML(
        "<b>Where Bluebikes trips started, and neighborhood income, station network, " + str(STUDY_YEAR) + "</b><br>"
        "Each circle is a station. Bigger, darker circles had more trips start there. "
        "Drag the two ends of the slider to show a range of income groups (1 = lowest fifth, "
        "5 = highest fifth, 0 = no estimate or no residents). Hover over a circle or a tract for details.<br><br>"
        + legend_html("Trips started at the station in " + str(STUDY_YEAR), STATION_TRIP_NAMES, TRIP_RGB, round_dots=True)
        + "<br>" + legend_html("Median household income of the tract (quintiles)", ["0: no estimate"] + income_names,
                               [NO_DATA_RGB] + INCOME_RGB)
        + "<br><small>" + DATA_SOURCES + "</small>"
    )
    print(len(tracts), "tracts,", len(stations), "stations; stations by income group:",
          stations["income_group"].value_counts().sort_index().to_dict())
    return save_map_page([title, slider, station_map], links, "fig07_station_income_map.html",
                         "Where Bluebikes trips started, and neighborhood income")

