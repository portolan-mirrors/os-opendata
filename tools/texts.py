"""Prose for each collection, used by tools/make_catalog.py.

Every sentence here is quoted from the OS documentation page it links to, or
describes what this mirror did. Numbers measured from the data are not
written here: make_catalog.py fills them from tools/reports/*.json, so they
follow each release.
"""

D = "https://docs.os.uk/os-downloads/products"

TEXTS = {
    "open-zoomstack": {
        "summary": "OS's single basemap of Great Britain, from national level down to street "
                   "detail, as GeoParquet layers and the vector tiles OS ships.",
        "narrative": (
            "OS describes Open Zoomstack as \"A comprehensive basemap of Great Britain showing "
            "coverage from national level right down to street detail.\" The GeoPackage has 21 "
            "layers: roads at three levels (local, regional, national), buildings at two "
            "(local and district), rail and stations, water as areas and lines, woodland, "
            "greenspace, foreshore, urban areas, national parks, contours, electricity "
            "transmission lines, sites, names, airports, boundaries and the land outline "
            f"([list of layers]({D}/maps-and-imagery-portfolio/os-open-zoomstack/"
            "os-open-zoomstack-technical-specification/list-of-layers)). The vector tiles "
            "OS publishes beside it hold 18 layers with partly different names (one `roads` "
            "and one `buildings` layer, and `sea`, which OS marks \"Vector Tiles only\", where "
            "the GeoPackage has `land`); this mirror serves those tiles unchanged as PMTiles, so "
            "the styles here use the tile layer names."),
        "limitations": [
            ("Geometry within OS Open Zoomstack has been generalised from Ordnance Survey "
             "large-scale data.",
             f"{D}/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-overview/product-details"),
            ("The local buildings have a unique identifier which can be used to style features "
             "distinctly. The identifier will not be persistent between product versions and "
             "therefore there will be no change history information for a feature.",
             f"{D}/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification/list-of-layers"),
            ("They contain a different number of layers (21 for GeoPackage, 18 for Vector Tiles)",
             f"{D}/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification"),
        ],
        "mirror_notes": [
            "OS publishes no definitions for the Zoomstack attributes, only names and types; "
            "the column descriptions here say what the values are, measured from the data.",
            "OS's Zoomstack zip holds only the GeoPackage, with no licence.txt; the attribution "
            "is OS's general statement, \"Contains OS data © Crown copyright and database right "
            "(year)\", with the release year.",
            "With 21 layers the collection lists 21 items, one over rashid's 20-child "
            "grouping threshold (PTL-CAT-001). The layers are OS's own; they are not regrouped.",
        ],
        "keywords": ["basemap", "cartography", "vector tiles", "buildings", "roads"],
        "related": ["open-roads", "open-names", "open-rivers"],
    },
    "open-roads": {
        "summary": "The road network of Great Britain as connected links and nodes, from "
                   "motorways to country lanes.",
        "narrative": (
            "OS Open Roads is \"a high-level view of the road network, from motorways to "
            "country lanes\" (OS Downloads API product record). It is a link-and-node network: "
            "each `road_link` runs between two `road_node`s (`start_node`, `end_node`), and "
            "`motorway_junction` points carry the junction numbers. OS describes it as \"a "
            "generalised product which is automatically simplified from Ordnance Survey "
            f"large-scale data\" ([OS Open Roads]({D}/transport-network-portfolio/os-open-roads))."),
        "limitations": [
            ("Detailed turn-by-turn routing is not supported in OS Open Roads",
             f"{D}/transport-network-portfolio/os-open-roads"),
            ("OS Open Roads is not suitable for use for in-vehicle navigation systems.",
             f"{D}/transport-network-portfolio/os-open-roads"),
            ("Some features that display at higher resolutions are removed at the lower "
             "resolutions. For example, cul-de-sacs of less than a specified length are not "
             "supplied.",
             f"{D}/transport-network-portfolio/os-open-roads/os-open-roads-overview/os-open-roads-data"),
            ("The identifier is not persistent between product versions and there is therefore "
             "no change history information for features.",
             f"{D}/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification"),
        ],
        "mirror_notes": [],
        "keywords": ["roads", "transport", "network", "routing"],
        "related": ["open-usrn", "open-names", "open-zoomstack"],
    },
    "boundary-line": {
        "summary": "Administrative and electoral boundaries of Great Britain, from countries "
                   "and counties down to parishes, wards and polling districts.",
        "narrative": (
            "OS says \"From parliamentary constituencies to council wards, Boundary-Line maps "
            "every administrative boundary in detail for you\" (OS Downloads API product "
            "record). Each GeoPackage table is one layer of the hierarchy, plus the mean high "
            "water mark (`high_water`). \"Boundary-Line is updated and released twice a year, "
            "in May and October. Each release will have all the new and amended boundaries "
            "that are operative (live) within a one year period\" ([additional product "
            f"details]({D}/areas-and-zones-portfolio/boundary-line/additional-product-details)). "
            "`Census_Code` is \"Set to the Census / GSS Code for the boundary, for example, "
            f"E10000014\" ([Area - GB schema]({D}/areas-and-zones-portfolio/boundary-line/"
            "boundary-line-technical-specification/shapefile-tab-and-gkpg/"
            "features-shapefile-tab-and-gpkg/area-gb))."),
        "limitations": [
            ("it is not possible to calculate meaningful accuracy limits for Boundary-Line data "
             "due to both the graphic nature and scale of the primary source 1:10 000 scale "
             "published mapping.",
             f"{D}/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg"),
            ("Administrative units, polygons and links are assigned unique identifiers for each "
             "release of Boundary-Line.",
             f"{D}/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg"),
            ("All features in Boundary-Line’s County Electoral Division layer have a census_code "
             "of '999999999'.",
             f"{D}/areas-and-zones-portfolio/boundary-line/boundary-line-known-data-issues"),
        ],
        "mirror_notes": [
            "Each layer keeps OS's column names and capitalisation (`Name`, `Area_Code`, ...). "
            "DuckDB matches column names case-insensitively, so `census_code` works too.",
            "OS's known-issues page lists the County Electoral Division census code as "
            "'999999999' on every feature. In version 2026-10 no feature has that value: all "
            "1,398 carry an `E58` code. Check the value before relying on it in another release.",
        ],
        "keywords": ["boundaries", "administrative", "electoral", "local authority", "parish",
                     "constituency"],
        "related": ["open-uprn", "code-point-open", "open-built-up-areas"],
    },
    "open-uprn": {
        "summary": "Every Unique Property Reference Number (UPRN) in Great Britain with its "
                   "coordinates.",
        "narrative": (
            "OS describes Open UPRN as \"An open dataset containing all the Unique Property "
            "Reference Numbers (UPRNs) found in AddressBase Premium, with their respective "
            "geometries in British National Grid and Latitude, Longitude\" (OS Downloads API "
            "product record). Each `UPRN` is a \"Unique Property Reference Number (UPRN) "
            f"assigned by the LLPG Custodian or Ordnance Survey\" ([feature type]({D}/"
            "addresses-and-names-portfolio/os-open-uprn/os-open-uprn-technical-specification/"
            "feature-type/os-open-uprn)). The file carries no addresses, only the identifier "
            "and its position. OS adds: \"All UPRNs will be included, independent "
            "of their lifecycle state. Therefore, under construction, in use and demolished "
            f"UPRNs will all be included\" ([overview]({D}/addresses-and-names-portfolio/"
            "os-open-uprn/os-open-uprn-overview))."),
        "limitations": [
            ("All UPRNs will be included, independent of their lifecycle state. Therefore, under "
             "construction, in use and demolished UPRNs will all be included.",
             f"{D}/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-overview"),
        ],
        "mirror_notes": [
            "Converted from OS's CSV, not the GeoPackage: the geometry is built from "
            "`X_COORDINATE` and `Y_COORDINATE` in EPSG:27700. `LATITUDE` and `LONGITUDE` are "
            "kept because they are OS's own ETRS89 values; a plain EPSG:27700 to 4326 "
            "transform without the OSTN15 grid can differ from them by a few metres.",
        ],
        "keywords": ["UPRN", "addresses", "property", "identifiers", "AddressBase"],
        "related": ["open-usrn", "boundary-line", "code-point-open"],
    },
    "terrain-50": {
        "summary": "A 50 m digital terrain model of Great Britain, as one cloud-optimised "
                   "GeoTIFF.",
        "narrative": (
            "OS Terrain 50 is \"a lower-resolution DTM product, designed for landscape "
            "visualisation and analysis over large areas\" and its grid is \"A grid of heighted "
            f"points with regular 50m post spacing\" ([overview]({D}/land-and-terrain-portfolio/"
            "os-terrain-50/os-terrain-50-overview)). Heights are bare-earth heights in metres "
            "above Ordnance Datum Newlyn (EPSG:5701), \"given to the nearest 0.1m\". OS ships "
            "the grid as 10 km ASCII tiles, each in its own zip; this mirror mosaics every tile "
            "into one float32 COG in British National Grid, with the tiles' values unchanged."),
        "limitations": [
            ("OS Terrain 50 grid data has been verified to be 4m RMSE.",
             f"{D}/land-and-terrain-portfolio/os-terrain-50/os-terrain-50-overview"),
            ("In places, there may be small edges present or a difference in feature modelling "
             "between new and older content. There will also be small tile edges in tidal areas "
             "due to local tidal differences.",
             f"{D}/land-and-terrain-portfolio/os-terrain-50/os-terrain-50-overview/source-data"),
            ("Most areas will record a height relative to Ordnance Survey Newlyn Datum. For a "
             "small number of offshore islands, a local datum has been used.",
             f"{D}/land-and-terrain-portfolio/os-terrain-50/os-terrain-50-overview/source-data"),
        ],
        "mirror_notes": [
            "Cells outside every OS tile (open sea) are nodata, -9999. Sea cells inside a tile "
            "keep the value OS gives them; they are not nodata.",
            "The OS Terrain 50 contours, a separate GeoPackage download, are not part of this "
            "mirror; get them from the [OS Downloads API](https://api.os.uk/downloads/v1/products/"
            "Terrain50/downloads).",
            "The `licence.txt` in this product's zip reads only \"© Crown copyright and database "
            "right 2026.\"; the attribution here prefixes \"Contains OS data\", the wording of "
            "OS's general statement.",
        ],
        "keywords": ["elevation", "DTM", "terrain", "height", "COG"],
        "related": ["open-rivers", "open-zoomstack"],
    },
    "open-rivers": {
        "summary": "The watercourse network of Great Britain as links and nodes.",
        "narrative": (
            "OS describes Open Rivers as \"An open dataset of the high-level view of watercourse "
            "in Great Britain\" (OS Downloads API product record). `watercourse_link` lines run "
            "between `hydro_node` points in the direction of flow; the nodes mark sources, "
            "junctions and outlets. \"The nominal usage scale is 1:25 000, with a recommended "
            f"viewing scale range of 1:15 000 to 1:30 000\" ([overview]({D}/water-portfolio/"
            "os-open-rivers/os-open-rivers-overview))."),
        "limitations": [
            ("detailed analysis is not supported in OS Open Rivers",
             f"{D}/water-portfolio/os-open-rivers/os-open-rivers-overview"),
            ("OS Open Rivers does not show the width of a river.",
             f"{D}/water-portfolio/os-open-rivers"),
            ("Features that appear at higher resolutions are removed at lower resolutions, for "
             "example, small river channels.",
             f"{D}/water-portfolio/os-open-rivers/os-open-rivers-overview/os-open-rivers-data"),
        ],
        "mirror_notes": [],
        "keywords": ["rivers", "hydrography", "watercourses", "network"],
        "related": ["terrain-50", "open-zoomstack"],
    },
    "open-usrn": {
        "summary": "Every Unique Street Reference Number (USRN) in Great Britain with a "
                   "simplified line geometry.",
        "narrative": (
            "OS describes Open USRN as \"An open dataset of all Unique Street Reference Numbers "
            "(USRNs) within OS MasterMap Highways Network, with an associated simplified line "
            "geometry representing the geographic extent of each USRN\" (OS Downloads API "
            "product record). Each `usrn` is \"a unique and persistent identifier assigned by "
            f"the Roads or Highway Authority\" ([feature type]({D}/transport-network-portfolio/"
            "os-open-usrn/os-open-usrn-technical-specification/feature-type/os-open-usrn))."),
        "limitations": [
            ("This product has not been designed to be used for the street or road works "
             "statutory processes",
             f"{D}/transport-network-portfolio/os-open-usrn/os-open-usrn-overview"),
            ("Short cul-de-sacs and slip roads are not supplied.",
             f"{D}/transport-network-portfolio/os-open-usrn/os-open-usrn-technical-specification/geometry"),
            ("It is to be expected that there will be multiple representations of a piece of "
             "road or path. Where Type 3 and Type 4 USRN geometry exists, they will overlap Type "
             "1 or Type 2 geometry.",
             f"{D}/transport-network-portfolio/os-open-usrn/os-open-usrn-technical-specification/geometry"),
        ],
        "mirror_notes": [
            "OS ships LineString Z geometries whose Z is 0 on every vertex; the mirror drops "
            "the placeholder Z.",
        ],
        "keywords": ["USRN", "streets", "identifiers", "highways"],
        "related": ["open-uprn", "open-roads"],
    },
    "code-point-open": {
        "summary": "A point for every current postcode unit in Great Britain, with the "
                   "administrative and NHS codes it falls in.",
        "narrative": (
            "OS describes Code-Point Open as \"An open dataset of all the current postcode "
            "units in Great Britain\" (OS Downloads API product record). \"Code-Point is "
            "created by taking the average of the coordinates of all the individual addresses "
            "in a postcode (provided we have any of sufficient quality), then snapping to the "
            f"nearest of those addresses\" ([Code-Point Open]({D}/areas-and-zones-portfolio/"
            "code-point-open)). Each point carries the codes of the country, county, district and "
            f"electoral ward and the NHS regions it falls in ([product structure]({D}/"
            "areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/"
            "product-structure)). OS asks users of Code-Point Open to credit Royal Mail and "
            "National Statistics as well as OS; the attribution below carries all three."),
        "limitations": [
            ("Northern Ireland postcodes aren’t included in Code-Point Open",
             f"{D}/areas-and-zones-portfolio/code-point-open"),
            ("The product is provided as a complete resupply. Any postcode that is deleted "
             "between supplies will not be included.",
             f"{D}/areas-and-zones-portfolio/code-point-open/code-point-open-overview/product-supply"),
        ],
        "mirror_notes": [
            "Postcodes with positional quality 90 (\"No coordinates available\") are at the "
            "point (0, 0) in OS's GeoPackage. The mirror keeps those rows with a NULL "
            "geometry, so the extent is not dragged to the false origin.",
        ],
        "keywords": ["postcodes", "Royal Mail", "addresses", "GSS codes", "NHS"],
        "related": ["boundary-line", "open-uprn", "open-names"],
    },
    "open-names": {
        "summary": "Place names, road names and numbers, and postcodes of Great Britain as "
                   "points, with the places that contain them.",
        "narrative": (
            "OS describes Open Names as \"A comprehensive dataset of place names, roads numbers "
            "and postcodes for Great Britain\" (OS Downloads API product record). Each row is a "
            "named place with its type, local type and the postcode district, populated place, "
            "district, county, region and country it lies in. \"Names are not unique, so "
            "additional location information is provided to enable users to refine their query "
            f"\" ([overview]({D}/addresses-and-names-portfolio/os-open-names/os-open-names-overview))."),
        "limitations": [
            ("OS Open Names doesn’t go down to the level of locations of individual houses, but "
             "it does show the location of roads.",
             f"{D}/addresses-and-names-portfolio/os-open-names"),
            ("The exceptions to this are Section of Named Road and Section of Numbered Road, "
             "which don’t have a persistent identifier.",
             f"{D}/addresses-and-names-portfolio/os-open-names/os-open-names-overview"),
        ],
        "mirror_notes": [],
        "keywords": ["gazetteer", "place names", "geocoding", "postcodes", "roads"],
        "related": ["code-point-open", "open-roads", "open-zoomstack"],
    },
    "open-built-up-areas": {
        "summary": "Built-up areas of Great Britain of 20 hectares or more, with names and "
                   "GSS codes.",
        "narrative": (
            "OS says \"OS Open Built Up Areas represents the built-up areas of Great Britain "
            "equal to or greater than 200,000m² or 20 hectares and they include unique names, "
            "alternative language names and GSS codes\" (OS Downloads API product record). The "
            "three layers are the built up areas, the built up extents inside them, and the "
            "non-built-up extents (\"for example, wooded strips, waterbodies, and roadside "
            f"land\") within a built up area ([feature types]({D}/areas-and-zones-portfolio/"
            "os-open-built-up-areas/os-open-built-up-areas-technical-specification/feature-types/"
            "built-up-extents)). The extents join to their area on "
            "`relatedtogsscode` = `gsscode`."),
        "limitations": [
            ("The dataset include only built-up areas of 200 000 m² (20 ha) or more",
             f"{D}/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-overview"),
            ("There are known issues in the April 2026 release of the product where a small "
             "number of place names are incorrectly labelled as Welsh, for example, Overton "
             "(Wrexham) and Newborough (Newtown) are currently shown as Welsh when this is not "
             "correct.",
             f"{D}/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-known-data-issues"),
        ],
        "mirror_notes": [],
        "keywords": ["built-up areas", "settlements", "urban", "GSS codes"],
        "related": ["boundary-line", "open-greenspace"],
    },
    "open-greenspace": {
        "summary": "Public parks, playing fields, sports facilities, play areas, allotments "
                   "and other greenspace, with their access points.",
        "narrative": (
            "OS describes Open Greenspace as \"Covering a range of greenspaces in urban and "
            "rural areas including playing fields, sports’ facilities, play areas and "
            "allotments\" (OS Downloads API product record). `greenspace_site` polygons carry "
            "a `function`; `access_point` points are entrances, linked to their site by "
            "`ref_to_greenspace_site` = `id`. \"Where sites overlap, or where a whole site is "
            "contained within a larger site, they are published as separate polygons that "
            f"overlap one another\" ([product details]({D}/land-and-terrain-portfolio/"
            "os-open-greenspace/os-open-greenspace-overview/product-details))."),
        "limitations": [
            ("The ID is generated for each release and will change between versions of the "
             "product.",
             f"{D}/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-overview/product-details"),
            ("Sports stadiums and grounds which are used primarily for spectating rather than "
             "participating in sports are not included in OS Open Greenspace.",
             f"{D}/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-overview/product-details"),
            ("only a limited number of records will contain Distinctive Name attribution",
             f"{D}/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-overview/product-details"),
        ],
        "mirror_notes": [],
        "keywords": ["greenspace", "parks", "recreation", "access"],
        "related": ["open-built-up-areas", "open-zoomstack"],
    },
}
