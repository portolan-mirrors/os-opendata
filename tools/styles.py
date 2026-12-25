"""MapLibre styles for each collection, written by tools/make_catalog.py.

Each style is a function of nothing but the constants here, so a rebuild
writes the same bytes. `STYLES[cid]` lists, per style: id, title,
description, whether it is the default, and the `match` labels it
colours by (`checks`: data layer, column, labels, style layer id), and values
the data holds but the style never draws (`undrawn`). tests/test_layout.py holds each
`checks` label list to the values tools/build_product.py measured, so a
legend never lists a category the data does not have.

The browser derives a legend only from a `fill` layer whose `fill-color` is
a `match` or `step` expression; line and circle styles have no legend, which
the descriptions say.
"""

from __future__ import annotations

# Sources carry no attribution here: tools/make_catalog.py sets each to the
# statement in the product's licence.txt.


def _src(cid: str, maxzoom: int) -> dict:
    return {cid: {"type": "vector", "url": f"pmtiles://../{cid}.pmtiles",
                  "minzoom": 0, "maxzoom": maxzoom}}


def _match(col: str, pairs: list[tuple], fallback: str) -> list:
    expr: list = ["match", ["get", col]]
    for value, colour in pairs:
        expr += [value, colour]
    return expr + [fallback]


def _style(name: str, desc: str, sources: dict, layers: list) -> dict:
    return {"version": 8, "name": name, "metadata": {"portolan:description": desc},
            "sources": sources, "layers": layers}


# --------------------------------------------------------------------- Open Roads

ROAD_CLASS = [("Motorway", "#1f5fbf"), ("A Road", "#2e9e44"), ("B Road", "#e0861a"),
              ("Classified Unnumbered", "#b04da3"), ("Unclassified", "#7a7a7a"),
              ("Not Classified", "#a8a8a8"), ("Unknown", "#c9b8a0")]
ROAD_FUNCTION = [("Motorway", "#08306b"), ("A Road", "#2171b5"), ("B Road", "#6baed6"),
                 ("Minor Road", "#d94801"), ("Local Road", "#969696"),
                 ("Local Access Road", "#bdbdbd"), ("Restricted Local Access Road", "#e7298a"),
                 ("Secondary Access Road", "#66a61e")]
FORM_OF_WAY = [("Single Carriageway", "#9e9e9e"), ("Dual Carriageway", "#c51b7d"),
               ("Collapsed Dual Carriageway", "#7b3294"), ("Slip Road", "#e66101"),
               ("Roundabout", "#1a9641"), ("Shared Use Carriageway", "#0571b0"),
               ("Guided Busway", "#ca0020")]


def _roads(col: str, pairs, name, desc):
    cid = "open-roads"
    return _style(name, desc, _src(cid, 14), [
        {"id": "road-link", "type": "line", "source": cid, "source-layer": "road_link",
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": _match(col, pairs, "#cccccc"),
                   # "zoom" may only drive a top-level interpolate, so the
                   # class match sits inside each stop.
                   "line-width": ["interpolate", ["exponential", 1.6], ["zoom"],
                                  *[v for z, k in ((5, 0.3), (10, 1), (15, 4))
                                    for v in (z, ["match", ["get", "road_classification"],
                                                  "Motorway", 2.4 * k, "A Road", 1.8 * k,
                                                  "B Road", 1.3 * k, 0.8 * k])]]}},
        {"id": "motorway-junction", "type": "circle", "source": cid,
         "source-layer": "motorway_junction",
         "paint": {"circle-radius": 3, "circle-color": "#ffffff",
                   "circle-stroke-color": "#1f5fbf", "circle-stroke-width": 1.5}},
    ])


# --------------------------------------------------------------------- Boundary-Line

LA_TYPES = [("District", "#a6cee3"), ("Unitary Authority", "#b2df8a"),
            ("Metropolitan District", "#fb9a99"), ("London Borough", "#fdbf6f")]
PARISH_TYPES = [("Civil Parish or Community", "#8dd3c7"),
                ("Non-Civil Parish or Community", "#fdb462")]


def _bline_fill(layer: str, pairs, name, desc, outline: str):
    cid = "boundary-line"
    return _style(name, desc, _src(cid, 12), [
        {"id": f"{layer}-fill", "type": "fill", "source": cid, "source-layer": layer,
         "paint": {"fill-color": _match("Area_Description", pairs, "#dddddd"),
                   "fill-opacity": 0.75}},
        {"id": f"{layer}-line", "type": "line", "source": cid, "source-layer": layer,
         "paint": {"line-color": outline, "line-width": 0.6}},
        {"id": "high-water", "type": "line", "source": cid, "source-layer": "high_water",
         "paint": {"line-color": "#2b6c9e", "line-width": 0.5}},
    ])


def _bline_westminster():
    cid = "boundary-line"
    return _style(
        "Westminster constituencies over regions",
        "Westminster parliamentary constituency outlines (westminster_const) over English "
        "regions, filled by Area_Description, and the countries of Scotland and Wales, filled "
        "by Name. "
        "The fill gives a legend; the constituency outlines do not.",
        _src(cid, 12), [
            {"id": "english-region-fill", "type": "fill", "source": cid,
             "source-layer": "english_region",
             "paint": {"fill-color": _match("Area_Description", [("English Region", "#e5d8bd")], "#eeeeee"),
                       "fill-opacity": 0.8}},
            {"id": "country-fill", "type": "fill", "source": cid, "source-layer": "country_region",
             "filter": ["in", ["get", "Name"], ["literal", ["Scotland", "Wales"]]],
             "paint": {"fill-color": _match("Name", [("Scotland", "#cbd5e8"), ("Wales", "#f4cae4")],
                                            "#eeeeee"), "fill-opacity": 0.8}},
            {"id": "westminster-line", "type": "line", "source": cid,
             "source-layer": "westminster_const",
             "paint": {"line-color": "#54278f", "line-width": ["interpolate", ["linear"], ["zoom"],
                                                                4, 0.3, 10, 1.5]}},
        ])


# --------------------------------------------------------------------- Open Rivers

RIVER_FORM = [("inlandRiver", "#2c7fb8"), ("tidalRiver", "#41b6c4"),
              ("lake", "#253494"), ("canal", "#d95f0e")]
NODE_CATEGORY = [("source", "#1b9e77"), ("junction", "#7570b3"), ("outlet", "#d95f02")]


def _rivers_form():
    cid = "open-rivers"
    return _style("Watercourses by form",
                  "Watercourse links coloured by form (inlandRiver, tidalRiver, lake, canal). "
                  "Lines carry no legend in the data browser.",
                  _src(cid, 13), [
                      {"id": "watercourse", "type": "line", "source": cid,
                       "source-layer": "watercourse_link",
                       "paint": {"line-color": _match("form", RIVER_FORM, "#999999"),
                                 "line-width": ["interpolate", ["linear"], ["zoom"], 5, 0.4, 12, 2]}}])


def _rivers_nodes():
    cid = "open-rivers"
    return _style("Hydro nodes by category",
                  "Hydro nodes (from zoom 10) coloured by hydro_node_category over light blue "
                  "watercourse links. Nodes with no category are drawn grey.",
                  _src(cid, 13), [
                      {"id": "watercourse", "type": "line", "source": cid,
                       "source-layer": "watercourse_link",
                       "paint": {"line-color": "#9ecae1", "line-width": 1}},
                      {"id": "hydro-node", "type": "circle", "source": cid,
                       "source-layer": "hydro_node",
                       "paint": {"circle-radius": 3,
                                 "circle-color": _match("hydro_node_category", NODE_CATEGORY, "#bbbbbb")}}])


# --------------------------------------------------------------------- Open UPRN / USRN

def _uprn_points():
    cid = "open-uprn"
    return _style("UPRN locations", "Every UPRN point as a small dot. The data has no "
                  "attribute beyond the identifier and its coordinates, so the dots are one colour.",
                  _src(cid, 14), [
                      {"id": "uprn", "type": "circle", "source": cid, "source-layer": cid,
                       "paint": {"circle-color": "#6a3d9a",
                                 "circle-radius": ["interpolate", ["linear"], ["zoom"], 4, 0.6, 14, 3],
                                 "circle-opacity": 0.6}}])


def _uprn_heat():
    cid = "open-uprn"
    return _style("UPRN density", "A heatmap of UPRN points: where addressable objects "
                  "cluster. Density, not a count: the tiles thin points at low zoom.",
                  _src(cid, 14), [
                      {"id": "uprn-heat", "type": "heatmap", "source": cid, "source-layer": cid,
                       "paint": {"heatmap-radius": ["interpolate", ["linear"], ["zoom"], 4, 4, 12, 12],
                                 "heatmap-intensity": 0.6,
                                 "heatmap-color": ["interpolate", ["linear"], ["heatmap-density"],
                                                   0, "rgba(255,255,204,0)", 0.2, "#fed976",
                                                   0.4, "#fd8d3c", 0.7, "#e31a1c", 1, "#800026"]}}])


STREET_TYPE = [("Designated Street Name", "#e41a1c"), ("Officially Described Street", "#377eb8"),
               ("Numbered Street", "#4daf4a"), ("Unofficial Street Name", "#984ea3")]


def _usrn():
    cid = "open-usrn"
    return _style("Streets by street type", "USRN street geometries coloured by street_type. "
                  "Lines carry no legend in the data browser.", _src(cid, 14), [
                      {"id": "usrn", "type": "line", "source": cid, "source-layer": cid,
                       "paint": {"line-color": _match("street_type", STREET_TYPE, "#999999"),
                                 "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.3, 14, 2.5]}}])


# --------------------------------------------------------------------- Code-Point Open

PQI = [(10, "#1a9850"), (20, "#91cf60"), (30, "#d9ef8b"), (50, "#fc8d59"), (60, "#d73027")]
COUNTRY = [("E92000001", "#c0392b"), ("S92000003", "#2471a3"), ("W92000004", "#229954")]


def _cpo(col, pairs, name, desc):
    cid = "code-point-open"
    return _style(name, desc, _src(cid, 14), [
        {"id": "postcode", "type": "circle", "source": cid, "source-layer": cid,
         "paint": {"circle-color": _match(col, pairs, "#999999"),
                   "circle-radius": ["interpolate", ["linear"], ["zoom"], 4, 0.8, 14, 4]}}])


# --------------------------------------------------------------------- Open Names

NAME_TYPE = [("populatedPlace", "#e41a1c"), ("transportNetwork", "#377eb8"),
             ("hydrography", "#00bcd4"), ("landform", "#a65628"), ("landcover", "#4daf4a"),
             ("other", "#bdbdbd")]
SETTLEMENT = [("City", "#67000d"), ("Town", "#cb181d"), ("Village", "#fb6a4a"),
              ("Hamlet", "#fcbba1"), ("Suburban Area", "#6a51a3"), ("Other Settlement", "#bcbddc")]


def _names_type():
    cid = "open-names"
    return _style("Names by type", "Every named place coloured by its OS Open Names type. "
                  "Points carry no legend in the data browser.", _src(cid, 14), [
                      {"id": "named-place", "type": "circle", "source": cid, "source-layer": cid,
                       "paint": {"circle-color": _match("type", NAME_TYPE, "#999999"),
                                 "circle-radius": ["interpolate", ["linear"], ["zoom"], 4, 0.8, 14, 4]}}])


def _names_settlements():
    cid = "open-names"
    return _style("Settlements", "Only populated places (type populatedPlace), coloured by "
                  "local_type from City to Hamlet, with their names from zoom 9.",
                  _src(cid, 14), [
                      {"id": "settlement", "type": "circle", "source": cid, "source-layer": cid,
                       "filter": ["==", ["get", "type"], "populatedPlace"],
                       "paint": {"circle-color": _match("local_type", SETTLEMENT, "#999999"),
                                 "circle-radius": ["match", ["get", "local_type"], "City", 6,
                                                   "Town", 4, 2.5],
                                 "circle-stroke-color": "#ffffff", "circle-stroke-width": 0.5}},
                      {"id": "settlement-label", "type": "symbol", "source": cid,
                       "source-layer": cid, "minzoom": 9,
                       "filter": ["==", ["get", "type"], "populatedPlace"],
                       "layout": {"text-field": ["get", "name1"], "text-size": 11,
                                  "text-offset": [0, 0.8]},
                       "paint": {"text-color": "#333333", "text-halo-color": "#ffffff",
                                 "text-halo-width": 1}}])


# --------------------------------------------------------------------- Built Up Areas

BUA_STEPS = [(0, "#fee5d9"), (100, "#fcae91"), (500, "#fb6a4a"), (2000, "#de2d26"), (10000, "#a50f15")]
LANG = [("cym", "#00843d"), ("gla", "#005eb8")]


def _bua_size():
    cid = "open-built-up-areas"
    step: list = ["step", ["get", "areahectares"], BUA_STEPS[0][1]]
    for lo, colour in BUA_STEPS[1:]:
        step += [lo, colour]
    return _style("Built up areas by size (hectares)",
                  "Built up areas filled by areahectares in five bands: under 100, 100-500, "
                  "500-2,000, 2,000-10,000 and 10,000 hectares or more.", _src(cid, 12), [
                      {"id": "bua-fill", "type": "fill", "source": cid,
                       "source-layer": "os_open_built_up_areas",
                       "paint": {"fill-color": step, "fill-opacity": 0.85}},
                      {"id": "bua-line", "type": "line", "source": cid,
                       "source-layer": "os_open_built_up_areas",
                       "paint": {"line-color": "#67000d", "line-width": 0.4}}])


def _bua_language():
    cid = "open-built-up-areas"
    return _style("Names in Welsh or Gaelic",
                  "Built up areas whose first name (name1_language) is Welsh (cym) or Scottish "
                  "Gaelic (gla); areas with an English-only name, which have no language code, "
                  "are grey. OS reports wrong Welsh labels on some names in this release "
                  "(see the collection README).", _src(cid, 12), [
                      {"id": "bua-lang", "type": "fill", "source": cid,
                       "source-layer": "os_open_built_up_areas",
                       "paint": {"fill-color": _match("name1_language", LANG, "#d0d0d0"),
                                 "fill-opacity": 0.85}}])


def _bua_extents():
    cid = "open-built-up-areas"
    return _style("Built up and non-built-up extents",
                  "The extents layers, from zoom 8: built up extents in brown and the "
                  "non-built-up extents inside them in green.", _src(cid, 12), [
                      {"id": "bu-extent", "type": "fill", "source": cid,
                       "source-layer": "os_open_built_up_extents",
                       "paint": {"fill-color": "#8c510a", "fill-opacity": 0.7}},
                      {"id": "nbu-extent", "type": "fill", "source": cid,
                       "source-layer": "os_open_non_built_up_extents",
                       "paint": {"fill-color": "#35978f", "fill-opacity": 0.8}}])


# --------------------------------------------------------------------- Greenspace

GREEN = [("Play Space", "#e41a1c"), ("Public Park Or Garden", "#4daf4a"),
         ("Playing Field", "#a6d854"), ("Religious Grounds", "#984ea3"),
         ("Other Sports Facility", "#ff7f00"), ("Allotments Or Community Growing Spaces", "#a65628"),
         ("Cemetery", "#999999"), ("Tennis Court", "#f781bf"), ("Bowling Green", "#66c2a5"),
         ("Golf Course", "#1b7837")]
ACCESS = [("Pedestrian", "#d95f02"), ("Motor Vehicle And Pedestrian", "#7570b3"),
          ("Motor Vehicle", "#e7298a")]


def _green_function():
    cid = "open-greenspace"
    return _style("Greenspace by function", "Greenspace sites filled by function.",
                  _src(cid, 14), [
                      {"id": "site-fill", "type": "fill", "source": cid,
                       "source-layer": "greenspace_site",
                       "paint": {"fill-color": _match("function", GREEN, "#cccccc"),
                                 "fill-opacity": 0.85}}])


def _green_access():
    cid = "open-greenspace"
    return _style("Access points by type", "Access points (from zoom 12) coloured by "
                  "access_type over pale greenspace sites. Points carry no legend.",
                  _src(cid, 14), [
                      {"id": "site-fill", "type": "fill", "source": cid,
                       "source-layer": "greenspace_site",
                       "paint": {"fill-color": "#c7e9c0", "fill-opacity": 0.8}},
                      {"id": "access", "type": "circle", "source": cid,
                       "source-layer": "access_point",
                       "paint": {"circle-color": _match("access_type", ACCESS, "#999999"),
                                 "circle-radius": 3}}])


# --------------------------------------------------------------------- Zoomstack
# Layer and field names are those of the vector tiles OS ships
# (OS_Open_Zoomstack.mbtiles), which differ from the GeoPackage tables.

ZS_GREEN = [("Public Park Or Garden", "#b8dd9a"), ("Playing Field", "#cfe8a8"),
            ("Golf Course", "#a2cf7f"), ("Allotments Or Community Growing Spaces", "#c9c38a"),
            ("Cemetery", "#c8d5b9"), ("Religious Grounds", "#d5d0bd"),
            ("Play Space", "#e3eeb6"), ("Other Sports Facility", "#d6e9b3"),
            ("Tennis Court", "#d6e9b3"), ("Bowling Green", "#cfe8a8")]
ZS_ROADS = [("Motorway", "#0079c1"), ("Primary", "#2e8b57"), ("A Road", "#d7263d"),
            ("B Road", "#f39c12"), ("Minor", "#f6d860"), ("Local", "#ffffff"),
            ("Restricted", "#e0e0e0"), ("Guided Busway", "#8e44ad"), ("Tunnels", "#bbbbbb")]


def _zs_layers(road_colours: list, emphasis: bool) -> list:
    cid = "open-zoomstack"
    sl = lambda layer: {"source": cid, "source-layer": layer}  # noqa: E731
    layers = [
        {"id": "land", "type": "background", "paint": {"background-color": "#f4f1ea"}},
        {"id": "sea", "type": "fill", **sl("sea"), "paint": {"fill-color": "#c6e2f2"}},
        {"id": "national-parks", "type": "fill", **sl("national_parks"),
         "paint": {"fill-color": "#e3edd5"}},
        {"id": "urban-areas", "type": "fill", **sl("urban_areas"),
         "paint": {"fill-color": "#efe6dc"}},
        {"id": "greenspaces", "type": "fill", **sl("greenspaces"),
         "paint": {"fill-color": _match("type", ZS_GREEN, "#cfe8a8")}},
        {"id": "woodland", "type": "fill", **sl("woodland"), "paint": {"fill-color": "#a9d39e"}},
        {"id": "foreshore", "type": "fill", **sl("foreshore"), "paint": {"fill-color": "#e8e2c8"}},
        {"id": "surfacewater", "type": "fill", **sl("surfacewater"),
         "paint": {"fill-color": "#9ccbe8"}},
        {"id": "waterlines", "type": "line", **sl("waterlines"),
         "paint": {"line-color": "#7fb6dc", "line-width": 0.6}},
        {"id": "buildings", "type": "fill", **sl("buildings"), "paint": {"fill-color": "#d9cfc4"}},
        {"id": "rail", "type": "line", **sl("rail"),
         "paint": {"line-color": "#6b6b6b", "line-width": 1, "line-dasharray": [3, 2]}},
        {"id": "roads-casing", "type": "line", **sl("roads"),
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": "#9a9a9a",
                   "line-width": ["interpolate", ["exponential", 1.5], ["zoom"], 6, 0.6, 16, 14]}},
        {"id": "roads", "type": "line", **sl("roads"),
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": _match("type", road_colours, "#ffffff"),
                   "line-width": ["interpolate", ["exponential", 1.5], ["zoom"], 6,
                                  0.8 if emphasis else 0.4, 16, 12]}},
        {"id": "boundaries", "type": "line", **sl("boundaries"),
         "paint": {"line-color": "#8e6c8a", "line-width": 1, "line-dasharray": [4, 2]}},
        {"id": "names", "type": "symbol", **sl("names"),
         "filter": ["in", ["get", "type"], ["literal", ["Capital", "City", "Town", "Village"]]],
         "layout": {"text-field": ["get", "name1"],
                    "text-size": ["match", ["get", "type"], "Capital", 16, "City", 14, "Town", 12, 10]},
         "paint": {"text-color": "#333333", "text-halo-color": "#ffffff", "text-halo-width": 1.2}},
    ]
    return layers


def _zs_basemap():
    cid = "open-zoomstack"
    s = _style("OS Open Zoomstack basemap",
               "A general basemap over the vector tiles OS ships: land, national parks, urban "
               "areas, greenspace filled by type (the legend), woodland, water, buildings, rail, "
               "roads, boundaries and settlement names.", _src(cid, 14), _zs_layers(ZS_ROADS, False))
    return s


def _zs_roads():
    s = _style("Road network emphasis",
               "The same basemap with roads drawn wider from low zoom, coloured by the tiles' "
               "road type, for reading the network.", _src("open-zoomstack", 14),
               _zs_layers(ZS_ROADS, True))
    for layer in s["layers"]:
        if layer["id"] in ("buildings", "greenspaces", "woodland"):
            layer["paint"]["fill-opacity"] = 0.35
    return s


# --------------------------------------------------------------------- Terrain 50

PUBLIC = "https://data.source.coop/portolan-mirrors/os-opendata"


def _terrain(kind: str):
    cid = "terrain-50"
    url = f"cog://{PUBLIC}/{cid}/overview-{kind}.tif"
    title = {"relief": "Elevation colour relief", "hillshade": "Hillshade"}[kind]
    desc = {"relief": "Colour relief of OS Terrain 50 from the RGBA overview COG "
                      "(overview-relief.tif, about 76 m in Web Mercator): blue at or below 0 m, "
                      "greens to browns up to 900 m, greys and white to 1,345 m. Needs "
                      "maplibre-cog-protocol for cog:// sources.",
            "hillshade": "Multidirectional hillshade of OS Terrain 50 from the overview COG "
                         "(overview-hillshade.tif). Needs maplibre-cog-protocol for cog:// sources."}[kind]
    return _style(title, desc, {cid: {"type": "raster", "url": url, "tileSize": 256}},
                  [{"id": "background", "type": "background",
                    "paint": {"background-color": "#ffffff"}},
                   {"id": cid, "type": "raster", "source": cid}])


# --------------------------------------------------------------------- registry

def _labels(pairs) -> list:
    return [v for v, _c in pairs]


STYLES = {
    "open-roads": [
        {"id": "road-classification", "default": True, "title": "Roads by classification",
         "build": lambda: _roads("road_classification", ROAD_CLASS, "Roads by classification",
                                 "Road links coloured by road_classification: motorways in blue, "
                                 "A roads green, B roads orange, then the unnumbered classes. Main "
                                 "roads draw from zoom 0, B roads from 8, the rest from 11. Lines "
                                 "carry no legend in the data browser."),
         "checks": [("road_link", "road_classification", _labels(ROAD_CLASS), "road-link")]},
        {"id": "road-function", "default": False, "title": "Roads by function",
         "build": lambda: _roads("road_function", ROAD_FUNCTION, "Roads by function",
                                 "Road links coloured by road_function, OS's description of the "
                                 "road's role in the network."),
         "checks": [("road_link", "road_function", _labels(ROAD_FUNCTION), "road-link")]},
        {"id": "form-of-way", "default": False, "title": "Roads by form of way",
         "build": lambda: _roads("form_of_way", FORM_OF_WAY, "Roads by form of way",
                                 "Road links coloured by form_of_way: carriageway type, slip roads "
                                 "and roundabouts."),
         "checks": [("road_link", "form_of_way", _labels(FORM_OF_WAY), "road-link")]},
    ],
    "boundary-line": [
        {"id": "local-authorities", "default": True, "title": "Local authorities by type",
         "build": lambda: _bline_fill("district_borough_unitary", LA_TYPES,
                                      "Local authorities by type",
                                      "District, borough and unitary authority areas filled by "
                                      "Area_Description, with the high water mark.", "#555555"),
         "checks": [("district_borough_unitary", "Area_Description", _labels(LA_TYPES), "district_borough_unitary-fill")]},
        {"id": "parishes", "default": False, "title": "Parishes and communities",
         "build": lambda: _bline_fill("parish", PARISH_TYPES, "Parishes and communities",
                                      "Parish and community areas filled by whether they are "
                                      "civil (Area_Description).", "#4d4d4d"),
         "checks": [("parish", "Area_Description", _labels(PARISH_TYPES), "parish-fill")]},
        {"id": "westminster", "default": False, "title": "Westminster constituencies",
         "build": _bline_westminster,
         "checks": [("country_region", "Name", ["Scotland", "Wales"], "country-fill")]},
    ],
    "open-rivers": [
        {"id": "watercourse-form", "default": True, "title": "Watercourses by form",
         "build": _rivers_form, "checks": [("watercourse_link", "form", _labels(RIVER_FORM), "watercourse")]},
        {"id": "hydro-nodes", "default": False, "title": "Hydro nodes by category",
         "build": _rivers_nodes,
         "checks": [("hydro_node", "hydro_node_category", _labels(NODE_CATEGORY), "hydro-node")]},
    ],
    "open-uprn": [
        {"id": "uprn-points", "default": True, "title": "UPRN locations", "build": _uprn_points,
         "checks": []},
        {"id": "uprn-density", "default": False, "title": "UPRN density", "build": _uprn_heat,
         "checks": []},
    ],
    "open-usrn": [
        {"id": "street-type", "default": True, "title": "Streets by street type", "build": _usrn,
         "checks": [("openUSRN", "street_type", _labels(STREET_TYPE), "usrn")]},
    ],
    "code-point-open": [
        {"id": "positional-quality", "default": True, "title": "Postcodes by positional quality",
         "build": lambda: _cpo("positional_quality_indicator", PQI, "Postcodes by positional quality",
                               "Postcode unit points coloured by positional_quality_indicator: "
                               "10 green (within a building of a matched address) through 60 red. "
                               "PQI 90 postcodes have no coordinates and are not drawn. Points "
                               "carry no legend in the data browser."),
         "checks": [("codepoint", "positional_quality_indicator", _labels(PQI), "postcode")],
         # PQI 90 rows have no coordinates (NULL geometry), so they are never drawn.
         "undrawn": [90]},
        {"id": "country", "default": False, "title": "Postcodes by country",
         "build": lambda: _cpo("country_code", COUNTRY, "Postcodes by country",
                               "Postcode unit points coloured by country_code (GSS codes for "
                               "England, Scotland and Wales)."),
         "checks": [("codepoint", "country_code", _labels(COUNTRY), "postcode")]},
    ],
    "open-names": [
        {"id": "name-type", "default": True, "title": "Names by type", "build": _names_type,
         "checks": [("named_place", "type", _labels(NAME_TYPE), "named-place")]},
        {"id": "settlements", "default": False, "title": "Settlements", "build": _names_settlements,
         "checks": [("named_place", "local_type", _labels(SETTLEMENT), "settlement")]},
    ],
    "open-built-up-areas": [
        {"id": "area-size", "default": True, "title": "Built up areas by size", "build": _bua_size,
         "checks": []},
        {"id": "name-language", "default": False, "title": "Names in Welsh or Gaelic",
         "build": _bua_language,
         "checks": [("os_open_built_up_areas", "name1_language", _labels(LANG), "bua-lang")]},
        {"id": "extents", "default": False, "title": "Built up and non-built-up extents",
         "build": _bua_extents, "checks": []},
    ],
    "open-greenspace": [
        {"id": "function", "default": True, "title": "Greenspace by function",
         "build": _green_function, "checks": [("greenspace_site", "function", _labels(GREEN), "site-fill")]},
        {"id": "access-points", "default": False, "title": "Access points by type",
         "build": _green_access, "checks": [("access_point", "access_type", _labels(ACCESS), "access")]},
    ],
    "open-zoomstack": [
        {"id": "basemap", "default": True, "title": "OS Open Zoomstack basemap",
         "build": _zs_basemap, "checks": [("greenspace", "type", _labels(ZS_GREEN), "greenspaces")]},
        {"id": "roads", "default": False, "title": "Road network emphasis", "build": _zs_roads,
         "checks": [("roads_*", "type", _labels(ZS_ROADS), "roads")]},
    ],
    "terrain-50": [
        {"id": "relief", "default": True, "title": "Elevation colour relief",
         "build": lambda: _terrain("relief"), "checks": []},
        {"id": "hillshade", "default": False, "title": "Hillshade",
         "build": lambda: _terrain("hillshade"), "checks": []},
    ],
}
