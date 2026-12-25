"""The OS OpenData products this mirror carries, keyed by OS Downloads API id.

Each entry says what the build reads and writes:

- `collection`: the catalog collection id.
- `source_format`: the Downloads API `format` of the GB-wide file converted.
- `kind`: `gpkg` (GeoPackage layers to GeoParquet), `uprn-csv` (CSV with
  British National Grid coordinates), `zoomstack` (GeoPackage layers plus the
  vector tiles OS ships), or `terrain` (ASCII grid tiles to one COG).
- `layers`: GeoPackage layer -> tile settings. A product with one layer is a
  single-file collection (PORTO-CORE-017); a product with more is one item
  per layer. `attrs` are the columns kept in the tiles, `minzoom` the first
  zoom a layer appears at, and `filter` an optional tippecanoe `-j` filter.
- `cadence` / `cadence_source`: the update frequency OS states, quoted from
  the product page (https://docs.os.uk/os-downloads/products/...).
- `tippecanoe`: extra flags for the product's tiling run.
"""

DOCS = "https://docs.os.uk/os-downloads/products"

# Boundary-Line layers whose columns differ from the administrative areas'.
BL_ATTRS = {
    "boundary_line_ceremonial_counties": ["Name", "Area_Description"],
    "boundary_line_historic_counties": ["Name", "Area_Description"],
    "historic_european_region": ["Name", "Area_Description"],
    "community_ward": ["Name", "Area_Description", "Community"],
    "polling_districts_england": ["PD_ID", "Ward", "Parish", "Distric_Bo", "County"],
    "high_water": ["Feature_Code", "Feature_Description"],
}

PRODUCTS = {
    "OpenZoomstack": {
        "collection": "open-zoomstack",
        "title": "OS Open Zoomstack",
        "source_format": "GeoPackage",
        "extra_download": "Vector Tiles",
        "kind": "zoomstack",
        "cadence": "This product is updated every six months in June and December.",
        "cadence_source": f"{DOCS}/maps-and-imagery-portfolio/os-open-zoomstack",
        "layers": {name: {} for name in (
            "airports", "boundaries", "contours", "district_buildings", "etl", "foreshore",
            "greenspace", "land", "local_buildings", "names", "national_parks", "rail",
            "railway_stations", "roads_local", "roads_national", "roads_regional", "sites",
            "surfacewater", "urban_areas", "waterlines", "woodland")},
    },
    "OpenRoads": {
        "collection": "open-roads",
        "title": "OS Open Roads",
        "source_format": "GeoPackage",
        "kind": "gpkg",
        "cadence": "This product is updated every six months in April and October.",
        "cadence_source": f"{DOCS}/transport-network-portfolio/os-open-roads",
        "layers": {
            "road_link": {
                "attrs": ["id", "road_classification", "road_function", "form_of_way",
                          "road_classification_number", "name_1", "primary_route", "trunk_road"],
                "minzoom": 0,
                # Main roads first, the whole network from zoom 11.
                "filter": ["any",
                           ["in", "road_classification", "Motorway", "A Road"],
                           ["all", [">=", "$zoom", 8], ["==", "road_classification", "B Road"]],
                           [">=", "$zoom", 11]],
            },
            "road_node": {"attrs": ["id", "form_of_road_node"], "minzoom": 13},
            "motorway_junction": {"attrs": ["id", "junction_number"], "minzoom": 8},
        },
        # -r1: points appear in full from their minzoom; only oversized tiles thin.
        "tippecanoe": ["-z14", "-r1", "--drop-densest-as-needed"],
    },
    "BoundaryLine": {
        "collection": "boundary-line",
        "title": "Boundary-Line",
        "source_format": "GeoPackage",
        "kind": "gpkg",
        "cadence": "Boundary-Line is updated and released twice a year, in May and October.",
        "cadence_source": f"{DOCS}/areas-and-zones-portfolio/boundary-line/additional-product-details",
        # The tile columns per layer, in the GeoPackage's capitalisation.
        # tools/build_product.py stops when one is not in the layer.
        "layers": {name: {"attrs": BL_ATTRS.get(name, ["Name", "Area_Code", "Area_Description",
                                                       "Census_Code"]),
                          "minzoom": 0}
                   for name in (
            "country_region", "english_region", "scotland_and_wales_region", "county",
            "district_borough_unitary", "county_electoral_division",
            "unitary_electoral_division", "district_borough_unitary_ward", "parish",
            "community_ward", "westminster_const", "scotland_and_wales_const",
            "greater_london_const", "boundary_line_ceremonial_counties",
            "boundary_line_historic_counties", "historic_european_region",
            "polling_districts_england", "high_water")},
        "tippecanoe": ["-z12", "--detect-shared-borders", "--coalesce-smallest-as-needed"],
    },
    "OpenUPRN": {
        "collection": "open-uprn",
        "title": "OS Open UPRN",
        "source_format": "CSV",
        "kind": "uprn-csv",
        "cadence": "This product is updated every six weeks, in-line with the AddressBase Epoch dates",
        "cadence_source": f"{DOCS}/addresses-and-names-portfolio/os-open-uprn",
        "layers": {"open-uprn": {"attrs": ["UPRN"], "minzoom": 0}},
        "tippecanoe": ["-z14", "-B12", "-r2", "--drop-densest-as-needed"],
    },
    "Terrain50": {
        "collection": "terrain-50",
        "title": "OS Terrain 50",
        "source_format": "ASCII Grid and GML (Grid)",
        "kind": "terrain",
        "cadence": "This product is updated annually in July.",
        "cadence_source": f"{DOCS}/land-and-terrain-portfolio/os-terrain-50",
        "layers": {},
    },
    "OpenRivers": {
        "collection": "open-rivers",
        "title": "OS Open Rivers",
        "source_format": "GeoPackage",
        "kind": "gpkg",
        "cadence": "This product is updated every six months in April and October.",
        "cadence_source": f"{DOCS}/water-portfolio/os-open-rivers",
        "layers": {
            "watercourse_link": {"attrs": ["id", "form", "watercourse_name", "flow_direction"],
                                 "minzoom": 0},
            "hydro_node": {"attrs": ["id", "hydro_node_category"], "minzoom": 10},
        },
        "tippecanoe": ["-z13", "-r1", "--drop-densest-as-needed"],
    },
    "OpenUSRN": {
        "collection": "open-usrn",
        "title": "OS Open USRN",
        "source_format": "GeoPackage",
        "kind": "gpkg",
        "cadence": "This product is updated monthly.",
        # Every vertex has Z = 0 (measured on the 2026-12 release); dropped.
        "force_2d": True,
        "cadence_source": f"{DOCS}/transport-network-portfolio/os-open-usrn",
        "layers": {"openUSRN": {"attrs": ["usrn", "street_type"], "minzoom": 0}},
        "tippecanoe": ["-z14", "--drop-densest-as-needed"],
    },
    "CodePointOpen": {
        "collection": "code-point-open",
        "title": "Code-Point Open",
        "source_format": "GeoPackage",
        "kind": "gpkg",
        "cadence": "This product is updated quarterly in February, May, August and November.",
        "cadence_source": f"{DOCS}/areas-and-zones-portfolio/code-point-open",
        # PQI 90 rows carry the placeholder point (0, 0); see build_product.py.
        "null_origin_points": True,
        "layers": {"codepoint": {"attrs": ["postcode", "positional_quality_indicator",
                                           "country_code", "admin_district_code"],
                                 "minzoom": 0}},
        "tippecanoe": ["-z14", "-B12", "-r2", "--drop-densest-as-needed"],
    },
    "OpenNames": {
        "collection": "open-names",
        "title": "OS Open Names",
        "source_format": "GeoPackage",
        "kind": "gpkg",
        "cadence": "This product is updated quarterly in January, April, July, October.",
        "cadence_source": f"{DOCS}/addresses-and-names-portfolio/os-open-names",
        "layers": {"named_place": {"attrs": ["id", "name1", "type", "local_type", "country"],
                                   "minzoom": 0}},
        "tippecanoe": ["-z14", "-B12", "-r2", "--drop-densest-as-needed"],
    },
    "BuiltUpAreas": {
        "collection": "open-built-up-areas",
        "title": "OS Open Built Up Areas",
        "source_format": "GeoPackage",
        "kind": "gpkg",
        "cadence": "This product is updated every two years.",
        "cadence_source": f"{DOCS}/areas-and-zones-portfolio/os-open-built-up-areas",
        "layers": {
            "os_open_built_up_areas": {"attrs": ["gsscode", "name1_text", "name1_language",
                                                 "areahectares"], "minzoom": 0},
            # The extents are detail inside an area: from zoom 8, so the
            # national zooms carry only the areas.
            "os_open_built_up_extents": {"attrs": ["relatedtogsscode", "name1_text",
                                                   "areahectares"], "minzoom": 8},
            "os_open_non_built_up_extents": {"attrs": ["relatedtogsscode", "name1_text",
                                                       "areahectares"], "minzoom": 8},
        },
        "tippecanoe": ["-z12", "--drop-densest-as-needed"],
    },
    "OpenGreenspace": {
        "collection": "open-greenspace",
        "title": "OS Open Greenspace",
        "source_format": "GeoPackage",
        "kind": "gpkg",
        "cadence": "This product is updated every six months in April and October.",
        "cadence_source": f"{DOCS}/land-and-terrain-portfolio/os-open-greenspace",
        "layers": {
            "greenspace_site": {"attrs": ["id", "function", "distinctive_name_1"], "minzoom": 0},
            "access_point": {"attrs": ["id", "access_type", "ref_to_greenspace_site"],
                             "minzoom": 12},
        },
        "tippecanoe": ["-z14", "-r1", "--coalesce-smallest-as-needed"],
    },
}

# Columns that the styles colour by, profiled into the build report so that
# tests/test_layout.py can hold every legend entry to the data.
PROFILE = {
    "open-roads": {"road_link": ["road_classification", "road_function", "form_of_way"]},
    "boundary-line": {"district_borough_unitary": ["Area_Description"],
                      "parish": ["Area_Description"], "country_region": ["Name"]},
    "open-rivers": {"watercourse_link": ["form"], "hydro_node": ["hydro_node_category"]},
    "open-usrn": {"openUSRN": ["street_type"]},
    "code-point-open": {"codepoint": ["positional_quality_indicator", "country_code"]},
    "open-names": {"named_place": ["type", "local_type"]},
    "open-built-up-areas": {"os_open_built_up_areas": ["name1_language"]},
    "open-greenspace": {"greenspace_site": ["function"], "access_point": ["access_type"]},
    "open-zoomstack": {"woodland": ["type"], "roads_local": ["type"],
                       "roads_regional": ["type"], "roads_national": ["type"],
                       "greenspace": ["type"], "surfacewater": ["type"]},
}


def by_collection(cid: str) -> tuple[str, dict]:
    for pid, spec in PRODUCTS.items():
        if spec["collection"] == cid:
            return pid, spec
    raise KeyError(cid)


def is_single(spec: dict) -> bool:
    """One GeoParquet or one COG: a collection-level asset, no items."""
    return len(spec["layers"]) <= 1
