"""Helper functions for the interactive maps in notebooks 07 and 08.

Notebook 07 and notebook 08 both pick the same tracts, build the same kind of
legend and save their maps the same way, so those steps live here as functions.
"""

from shapely.geometry import MultiPolygon, Polygon
from ipywidgets import VBox
from ipywidgets.embed import dependency_state, embed_minimal_html

DATA_SOURCES = (
    "Data: Bluebikes 2024 trip data (bluebikes.com/system-data); "
    "U.S. Census Bureau, ACS 2020-2024 5-year estimates, via Census Reporter; "
    "U.S. Census Bureau 2023 cartographic boundary files."
)


def one_value_slider_css(digits):
    """Return CSS that makes a range slider look and work like a one-value slider.

    Lonboard's filter needs a range, so the month slider is a range slider whose left end
    stays at the lowest value. This CSS hides the left handle, stops clicks on the bar (so
    only the right handle moves), hides the colored bar between the handles, and trims the
    readout so it shows only the right number, for example "07" instead of "01 - 07".

    It only changes sliders marked with slider.add_class("one-value-slider"), so other
    sliders on the page, such as the two-handle income slider in notebook 08, keep both handles.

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


def network_tracts(all_tracts):
    """Keep the tracts that have a Bluebikes station, plus the tracts surrounded by them.

    This is the same rule notebook 02 uses, so every map covers the same area.

    all_tracts: GeoDataFrame of study-area tracts with a "stations" column,
                in a projected CRS such as EPSG:2249.
    Returns the matching rows of all_tracts.
    """
    network = all_tracts[all_tracts["stations"] > 0].geometry.union_all()

    # fill the holes inside the network, so tracts surrounded by station tracts are kept too
    if isinstance(network, Polygon):
        filled_network = Polygon(network.exterior)
    else:
        filled_network = MultiPolygon([Polygon(p.exterior) for p in network.geoms])

    keep = (all_tracts["stations"] > 0) | all_tracts.geometry.centroid.within(filled_network)
    return all_tracts[keep]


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
    filename: where to save the page
    title:    the browser tab title
    """
    page = VBox(items)
    embed_minimal_html(
        filename,
        views=[page],
        title=title,
        state=dependency_state([page] + links, drop_defaults=False),
        drop_defaults=False,
    )
    print("saved", filename)
