#!/usr/bin/env python3
"""Write the STAC metadata, styles and READMEs under catalog/.

    python3 tools/make_catalog.py [--data-dir ../os-opendata-work/publish]

Inputs, all in git:
  tools/products.py      what each collection is built from
  tools/reports/*.json   what tools/build_product.py measured (version, rows,
                         columns, extents, sizes, checksums, profiles)
  tools/os_docs.json     column definitions and code lists quoted from
                         docs.os.uk, with the page each came from
  tools/texts.py         collection prose
  tools/styles.py        the MapLibre styles

With --data-dir it also writes each multi-layer collection's items.parquet
(stac-geoparquet, from the item JSON) into the data dir, beside the
GeoParquet it indexes, so tools/upload_data.py uploads it.

Generated, never hand-edited: catalog.json, every collection.json and item
JSON, styles/*.json and every README.md. The AGENTS.md files are
hand-written; this script never touches them. A second run changes nothing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from products import PRODUCTS, is_single  # noqa: E402
from styles import STYLES  # noqa: E402
from texts import TEXTS  # noqa: E402

CAT = ROOT / "catalog"
REPORTS = ROOT / "tools" / "reports"
SLUG = "os-opendata"
PUBLIC = f"https://data.source.coop/portolan-mirrors/{SLUG}"
HOSTING = f"https://source.coop/portolan-mirrors/{SLUG}"
REPO = f"https://github.com/portolan-mirrors/{SLUG}"
BROWSER = "https://browser.portolan-sdi.org/#/external/"
CONTACT = "nissim@radiant.earth"
SCHEMA = "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json"
FILE_EXT = "https://stac-extensions.github.io/file/v2.1.0/schema.json"
TABLE_EXT = "https://stac-extensions.github.io/table/v1.2.0/schema.json"
PROJ_EXT = "https://stac-extensions.github.io/projection/v2.0.0/schema.json"
RASTER_EXT = "https://stac-extensions.github.io/raster/v2.0.0/schema.json"
WEBMAP_EXT = "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json"
OGL = "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"
OGL_TITLE = "Open Government Licence v3.0"
OS_OPENDATA = "https://www.ordnancesurvey.co.uk/products/open-data"
OS_TERMS = "https://docs.os.uk/os-downloads/resources/site-resources/terms-and-conditions"
API = "https://api.os.uk/downloads/v1/products"
RELATED_CATALOGS = [
    ("https://storage.googleapis.com/carto-open-catalogs/scotland-sdi/main/catalog.json",
     "Scotland SDI catalog (Portolan registry)"),
    ("https://storage.googleapis.com/carto-open-catalogs/wales-datamapwales/main/catalog.json",
     "DataMapWales catalog (Portolan registry)"),
]

PROVIDERS = [
    {"name": "Ordnance Survey",
     "description": "Great Britain's national mapping agency. Produces and publishes OS OpenData "
                    "through the OS Data Hub and the OS Downloads API.",
     "roles": ["producer", "licensor"],
     "url": "https://www.ordnancesurvey.co.uk/"},
    {"name": "Portolan Mirrors",
     "description": "Converts the OS OpenData downloads to GeoParquet, PMTiles and COG, writes "
                    "the documentation and map styles, and hosts the mirror on Source "
                    "Cooperative. Values are copied unchanged; see the processing notes.",
     "roles": ["processor", "host"],
     "url": REPO,
     "email": CONTACT},
]

TYPE_MAP = {"VARCHAR": "string", "BIGINT": "int64", "INTEGER": "int32", "DOUBLE": "float64",
            "BOOLEAN": "boolean", "FLOAT": "float32", "DATE": "date"}


# ------------------------------------------------------------------ helpers

def browser(url: str) -> str:
    return BROWSER + url.removeprefix("https://")


def nav_links(json_url: str, title: str) -> list[dict]:
    return [
        {"rel": "alternate", "href": browser(json_url), "type": "text/html",
         "title": f"{title} in the Portolan data browser"},
        {"rel": "vcs", "href": REPO, "type": "text/html", "title": "Source repository"},
        {"rel": "issues", "href": REPO + "/issues", "type": "text/html", "title": "Issue tracker"},
        {"rel": "about", "href": HOSTING, "type": "text/html",
         "title": "Hosting page on Source Cooperative"},
    ]


def nav_line(json_url: str) -> str:
    return (f"[Open in data browser]({browser(json_url)}) · [Source repository]({REPO}) · "
            f"[Report a problem]({REPO}/issues) · [Hosting page]({HOSTING})")


def multihash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def finfo(path: Path) -> dict:
    return {"file:size": path.stat().st_size, "file:checksum": multihash(path)}


def rinfo(entry: dict) -> dict:
    return {"file:size": entry["size"], "file:checksum": entry["checksum"]}


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def attribution(report: dict) -> str:
    """The copyright lines of the licence.txt in OS's zip, verbatim.

    Terrain 50's file has only "© Crown copyright and database right 2026.";
    OS's general statement, "Contains OS data © Crown copyright and database
    right (year)" (OS product support FAQ), is used there by prefixing
    "Contains OS data", and in full, with the release year, for a product
    whose zip has no licence.txt (Open Zoomstack). A conditional
    acknowledgement ("This product contains ...") is kept with the sentence
    that introduces it.
    """
    raw = [ln.strip() for ln in report["licence_txt"].splitlines()]
    lines = []
    for i, ln in enumerate(raw):
        if ln.startswith(("Contains", "\u00a9")):
            lines.append(ln)
        elif ln.startswith("This product contains"):
            # A conditional acknowledgement (Open USRN's for Scotland): keep
            # OS's sentence that introduces it with it.
            lead = raw[i - 1] if i and raw[i - 1].startswith("Where you use") else ""
            lines.append(f"{lead} {ln}".strip())
    if not lines:
        # Zoomstack's zip holds only the GeoPackage. OS's general statement,
        # with the year of the release.
        if report["licence_txt"].strip():
            raise SystemExit(f"{report['collection']}: no attribution line in licence.txt")
        return f"Contains OS data \u00a9 Crown copyright and database right {report['version'][:4]}."
    lines = [("Contains OS data " + ln) if ln.startswith("\u00a9") else ln for ln in lines]
    return " ".join(ln if ln.endswith(".") else ln + "." for ln in lines)


def col_type(t: str) -> str:
    if t.startswith("GEOMETRY"):
        return "geometry"
    if t.startswith("STRUCT"):
        return "struct"
    return TYPE_MAP.get(t, t.lower())


GEOM_NAMES = {"POINT": "Point", "LINESTRING": "LineString", "POLYGON": "Polygon",
              "MULTIPOINT": "MultiPoint", "MULTILINESTRING": "MultiLineString",
              "MULTIPOLYGON": "MultiPolygon"}


def gtypes(lay: dict) -> str:
    return ", ".join(GEOM_NAMES.get(g.upper(), g) for g in lay["geometry_types"])


def union_bbox(boxes: list[list[float]]) -> list[float]:
    return [min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes)]


def bbox_polygon(b: list[float]) -> dict:
    w, s, e, n = b
    return {"type": "Polygon", "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]}


# ------------------------------------------------------------------ columns

OS_DOCS = json.loads((ROOT / "tools" / "os_docs.json").read_text())

ZOOMSTACK_COLS = {
    "id": "Feature number in this layer of OS's GeoPackage. OS does not document it, so do "
          "not rely on it across releases.",
    "type": "Feature type as OS classifies it in this layer. OS publishes no code list for it; "
            "the layer is described on the [list of layers](https://docs.os.uk/os-downloads/"
            "products/maps-and-imagery-portfolio/os-open-zoomstack/"
            "os-open-zoomstack-technical-specification/list-of-layers) page.",
    "name": "Name of the feature.",
    "number": "Road number, for example A30.",
    "level": "Integer OS gives roads for drawing order; OS does not define its values.",
    "uuid": "Building identifier. OS: \"The identifier will not be persistent between product "
            "versions\".",
    "height": "Contour height in metres.",
    "name1": "Name of the feature.",
    "name1language": "Language of name1, where the name has more than one language.",
    "name2": "Second-language name of the feature, where there is one.",
    "name2language": "Language of name2.",
}


# Columns the OS pages do not define on their own: the GeoPackage splits an
# attribute OS documents (a name with its language, a measure with its unit)
# into two columns. Written by this mirror from the OS definition it points to
# and the values measured in version 2026-10.
DERIVED_COLS = {
    ("OpenRoads", "road_link", "name_1_lang"):
        "Language of `name_1` as a three-digit ISO 639-2 code (`cym` or `gla`); NULL when the "
        "road has one name. OS's definition of `name_1` explains the language codes.",
    ("OpenRoads", "road_link", "name_2_lang"):
        "Language of `name_2` as a three-digit ISO 639-2 code (`eng`); NULL when the road has "
        "one name.",
    ("OpenRoads", "road_link", "length_uom"):
        "Unit of `length`: `m` (metres) on every link. OS: \"The calculated length of the "
        "RoadLink in metres.\"",
}


def _norm(v) -> str:
    return re.sub(r"\s*,\s*", ",", str(v)).strip().lower()


def code_members(code: str) -> list[str]:
    """OS lists some codes as a group in one entry (Boundary-Line's `CPC NCP`:
    Parish); split those. Ordinary values with spaces (`Named Road`) stay whole."""
    if re.fullmatch(r"[A-Z]{2,4}( [A-Z]{2,4})+", code):
        return code.split()
    return [code]


def code_label(code: str, measured: dict, has_null: bool, profiled: bool) -> str:
    """Each code as the data spells it, with OS's spelling where the two differ
    (OS's pages write `Public Park or Garden`; the data has `Public Park Or Garden`).
    A code with no rows says so, when the column was profiled. OS's `NULL` code
    is SQL NULL."""
    out = []
    for m in code_members(code):
        if m.upper() == "NULL":
            out.append("`NULL` (SQL NULL)" if has_null or not profiled
                       else "`NULL` (SQL NULL; no rows in this table)")
            continue
        got = measured.get(_norm(m))
        if got is None:
            out.append(f"`{m}` (no rows in this table)" if profiled else f"`{m}`")
        elif got == m:
            out.append(f"`{m}`")
        else:
            out.append(f"`{got}` (OS writes `{m}`)")
    return ", ".join(out)


def lower_first(text: str) -> str:
    """Lower-case a sentence's first letter for use mid-sentence, unless it
    starts an acronym ("OS's ...")."""
    if len(text) > 1 and text[1].isupper():
        return text
    return text[0].lower() + text[1:]


def describe(pid: str, layer: str, col: str, rtype: str, profile=None) -> str:
    if col == "geometry":
        return ("Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS "
                "supplies it.")
    if col == "bbox":
        return "Bounding box of `geometry` in EPSG:27700 (GeoParquet 1.1 covering column)."
    entry = OS_DOCS["columns"].get(pid, {}).get(layer, {}).get(col.lower())
    if entry:
        text = entry["definition"].strip()
        codes = entry.get("codes") or {}
        if codes:
            measured = {_norm(v): str(v) for v, _n in (profile or []) if v is not None}
            has_null = any(v is None for v, _n in (profile or []))
            text += " Values: " + "; ".join(
                f"{code_label(k, measured, has_null, profile is not None)}: {v}"
                for k, v in codes.items())
            known = {_norm(m) for k in codes for m in code_members(k)}
            extra = [(v, n) for v, n in (profile or [])
                     if v is not None and _norm(v) not in known]
            if extra:
                text = text.rstrip(".") + (". Also in the data, not in OS's list: "
                         + "; ".join(f"`{v}` ({n:,} rows)" for v, n in extra))
        text += f" ([OS definition]({entry['url']}))"
        if entry.get("caveat"):
            text += f" Mirror note: {entry['caveat']}"
        return text
    if (pid, layer, col) in DERIVED_COLS:
        return DERIVED_COLS[(pid, layer, col)]
    if pid == "OpenZoomstack" and col in ZOOMSTACK_COLS:
        return ZOOMSTACK_COLS[col]
    raise SystemExit(f"{pid}/{layer}: no description for column {col}")


# OS's own description of each layer, where its docs give one: Zoomstack's
# list of layers and the Built Up Areas feature types. Keys are OS's names.
LAYER_DOC_NAMES = {
    "OpenZoomstack": {
        "airports": "Airports", "boundaries": "Boundaries", "contours": "Contours",
        "district_buildings": "Building", "local_buildings": "Building", "etl": "ETL",
        "foreshore": "Foreshore", "greenspace": "Greenspace", "land": "Land", "names": "Names",
        "national_parks": "National Parks", "rail": "Rail", "railway_stations": "Railway Stations",
        "roads_local": "Roads", "roads_national": "Roads", "roads_regional": "Roads",
        "sites": "Sites", "surfacewater": "Surface Water", "urban_areas": "Urban Areas",
        "waterlines": "Waterlines", "woodland": "Woodland"},
    "BuiltUpAreas": {
        "os_open_built_up_areas": "Built Up Areas", "os_open_built_up_extents": "Built Up Extents",
        "os_open_non_built_up_extents": "Non Built Up Extents"},
}


def layer_title(layer: str) -> str:
    """OS's table name as words: 'westminster_const' -> 'Westminster const'."""
    words = layer.removeprefix("boundary_line_").removeprefix("os_open_").split("_")
    out = " ".join(LAYER_WORDS.get(w, w) for w in words)
    return out[0].upper() + out[1:]


LAYER_WORDS = {"const": "constituencies", "etl": "ETL", "london": "London",
               "england": "England", "english": "English", "scotland": "Scotland",
               "wales": "Wales", "european": "European"}


def layer_doc(pid: str, layer: str) -> str:
    """' OS: "..." ([source](url))' for a layer OS describes, else ''."""
    name = LAYER_DOC_NAMES.get(pid, {}).get(layer)
    if not name:
        return ""
    prod = OS_DOCS["products"][pid]
    if "layer_descriptions" in prod:
        quote, url = prod["layer_descriptions"]["rows"][name], prod["layer_descriptions"]["url"]
    else:
        entry = prod["feature_descriptions"][name]
        quote, url = entry["quote"], entry["url"]
    return f' OS: "{quote.strip()}" ([source]({url}))'


def merged_profiles(layers: dict, names: list[str]) -> dict:
    """One layer entry whose profiles sum every named layer's, for a README
    schema table that several layers share."""
    merged: dict = {}
    for n in names:
        for col, prof in layers[n].get("profiles", {}).items():
            counts = merged.setdefault(col, {})
            for v, c in prof:
                counts[v] = counts.get(v, 0) + c
    profiles = {col: sorted(([v, c] for v, c in counts.items()), key=lambda x: (-x[1], str(x[0])))
                for col, counts in merged.items()}
    return {**layers[names[0]], "profiles": profiles}


def table_columns(pid: str, layer: str, rep_layer: dict) -> list[dict]:
    return [{"name": c["name"], "type": col_type(c["type"]),
             "description": describe(pid, layer, c["name"], c["type"],
                                     rep_layer.get("profiles", {}).get(c["name"]))}
            for c in rep_layer["columns"]]


# ------------------------------------------------------------------ items.parquet

def write_items_parquet(item_paths: list[Path], out: Path) -> None:
    """stac-geoparquet from the item JSON, one row per item, sorted by id."""
    import duckdb
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; SET threads = 1")
    files = [str(p) for p in sorted(item_paths)]
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.parquet")
    con.execute(f"""
        COPY (
          SELECT type, stac_version, stac_extensions, id,
                 ST_GeomFromGeoJSON(to_json(geometry)) AS geometry,
                 {{'xmin': bbox[1], 'ymin': bbox[2], 'xmax': bbox[3], 'ymax': bbox[4]}} AS bbox,
                 collection, links, assets, properties.*
          FROM read_json(?, format = 'auto', union_by_name = true)
          ORDER BY id
        ) TO '{tmp}' (FORMAT parquet, COMPRESSION zstd)""", [files])
    tmp.replace(out)


# ------------------------------------------------------------------ collections

def style_assets(cid: str, cdir: Path, attrib: str) -> dict:
    out = {}
    for st in STYLES[cid]:
        spath = cdir / "styles" / f"{st['id']}.json"
        obj = st["build"]()
        # Every map drawn from a style credits what licence.txt requires.
        for src in obj["sources"].values():
            src["attribution"] = attrib
        dump(spath, obj)
        out[f"style-{st['id']}"] = {
            "href": f"./styles/{st['id']}.json",
            "type": "application/vnd.mapbox.style+json",
            "title": st["title"],
            "description": obj["metadata"]["portolan:description"],
            "roles": ["style", "default"] if st["default"] else ["style"],
            **finfo(spath),
        }
    return out


def processing_notes(pid: str, spec: dict, rep: dict) -> str:
    src = rep["source"]
    n = [f"Downloaded `{src['file']}` (version {rep['version']}) from the [OS Downloads API]"
         f"({API}/{pid}) and checked it against the API's md5 `{src['md5']}`."]
    if spec["kind"] == "terrain":
        n.append(f"Mosaicked the {rep['tiles']:,} ASCII grid tiles with `gdalbuildvrt` (read as "
                 "Float32, EPSG:27700, -9999 where no tile covers a cell) and wrote one COG with "
                 "`gdal_translate` (DEFLATE, floating-point predictor, 512 px blocks, average "
                 "overviews, embedded statistics). Values are unchanged. The two overview COGs "
                 "are `gdalwarp` to EPSG:3857 at about 76 m (average resampling), then "
                 "`gdaldem color-relief` and `gdaldem hillshade -multidirectional -z 2`.")
    else:
        if spec["kind"] == "uprn-csv":
            n.append("Read the CSV with DuckDB, built points from `X_COORDINATE` and "
                     "`Y_COORDINATE` in EPSG:27700, and kept every column.")
        else:
            n.append("Read each GeoPackage table with DuckDB `ST_Read` and kept every column "
                     "except the GeoPackage's internal `fid`.")
        if spec.get("null_origin_points"):
            n.append("Set the geometry to NULL where OS gives the placeholder point (0, 0) "
                     "(positional quality 90, no coordinates).")
        if spec.get("force_2d"):
            n.append("Dropped the Z coordinate, which is 0 on every vertex.")
        n.append("Wrote Hilbert-sorted GeoParquet 1.1 in the source CRS (EPSG:27700) with a "
                 "`bbox` covering column with gpio 1.8.0. Each file's row "
                 "count is checked against the source feature count.")
        if spec["kind"] == "zoomstack":
            n.append("The PMTiles are OS's own vector tiles (`OS_Open_Zoomstack.mbtiles`), "
                     "converted unchanged with `tile-join`.")
        else:
            n.append("PMTiles built with tippecanoe 2.82.0 (`-Z0 " +
                     " ".join(spec.get("tippecanoe", [])) +
                     "`) from the GeoParquet, reprojected to Web Mercator, with a subset of "
                     "the columns (listed on the `pmtiles` asset).")
    return " ".join(n)


def known_issues(cid: str) -> list[str]:
    t = TEXTS[cid]
    return [f"\"{q}\" ([OS]({u}))" for q, u in t["limitations"]] + t["mirror_notes"]


def product_meta(pid: str) -> dict:
    return json.loads((ROOT / "tools" / "upstream.json").read_text())[pid]


def build_collection(pid: str, spec: dict, rep: dict, data_dir: Path | None) -> dict:
    cid = spec["collection"]
    t = TEXTS[cid]
    cdir = CAT / cid
    url = f"{PUBLIC}/{cid}/collection.json"
    title = spec["title"]
    attrib = attribution(rep)
    release = rep["published"]
    docs_url = spec["cadence_source"]
    exts = [SCHEMA, FILE_EXT, PROJ_EXT, WEBMAP_EXT]
    assets: dict = {}
    item_links: list[dict] = []
    extra: dict = {}

    if spec["kind"] == "terrain":
        exts = [SCHEMA, FILE_EXT, PROJ_EXT, RASTER_EXT]
        r = rep["raster"]
        stats = r["statistics"]
        assets["data"] = {
            "href": f"./{cid}.tif",
            "type": "image/tiff; application=geotiff; profile=cloud-optimized",
            "title": f"{title} grid, 50 m, one COG (EPSG:27700)",
            "description": "Every OS Terrain 50 ASCII grid tile mosaicked into one float32 COG "
                           "in British National Grid. Heights in metres above Ordnance Datum "
                           "Newlyn; -9999 where no OS tile covers the cell.",
            "roles": ["data"],
            **rinfo(r),
            "proj:code": "EPSG:27700",
            "proj:shape": r["shape"],
            "proj:transform": r["transform"],
            "proj:bbox": r["bbox_27700"],
            "bands": [{"name": "height", "description": "Height above Ordnance Datum Newlyn",
                       "data_type": "float32", "nodata": r["nodata"], "unit": "m",
                       "statistics": stats, "raster:spatial_resolution": 50,
                       "raster:sampling": "point"}],
        }
        for kind, label, form in (
                ("relief", "colour relief", "An RGBA (four-band, 8-bit) colour relief image"),
                ("hillshade", "hillshade", "A single-band 8-bit greyscale hillshade image")):
            assets[f"overview-{kind}"] = {
                "href": f"./overview-{kind}.tif",
                "type": "image/tiff; application=geotiff; profile=cloud-optimized",
                "title": f"{title} {label}, about 76 m, Web Mercator (built by this mirror)",
                "description": f"{form} of the grid for maps; the styles draw it. Its pixels "
                               "are display values, not heights: use the data COG for analysis.",
                "roles": ["overview", "visual"],
                "datetime": release,
                **rinfo(rep["overviews"][kind]),
                "proj:code": "EPSG:3857",
            }
        bbox = r["bbox"]
    else:
        exts.insert(2, TABLE_EXT)
        layers = rep["layers"]
        bbox = union_bbox([lay["bbox"] for lay in layers.values()])
        pm = rep["pmtiles"]
        tile_layers = pm["layers"]
        if is_single(spec):
            (layer, lay), = layers.items()
            assets["data"] = {
                "href": f"./{cid}.parquet",
                "type": "application/vnd.apache.parquet",
                "title": f"{title}, GeoParquet (EPSG:27700, every column)",
                "description": "Every row and column OS supplies, Hilbert-sorted, with a bbox "
                               "covering column, in British National Grid.",
                "roles": ["data"],
                **rinfo(lay["file"]),
                "table:primary_geometry": "geometry",
                "table:row_count": lay["rows"],
                "proj:code": "EPSG:27700",
            }
            extra["table:row_count"] = lay["rows"]
            extra["table:columns"] = table_columns(pid, layer, lay)
        else:
            item_paths = []
            for layer, lay in layers.items():
                ipath = cdir / layer / f"{layer}.json"
                human = layer_title(layer)
                item = {
                    "type": "Feature",
                    "stac_version": "1.1.0",
                    "stac_extensions": [FILE_EXT, TABLE_EXT, PROJ_EXT],
                    "id": layer,
                    "collection": cid,
                    "geometry": bbox_polygon(lay["bbox"]),
                    "bbox": lay["bbox"],
                    "properties": {
                        "title": f"{title}: {human} ({layer})",
                        "description": f"The `{layer}` table of OS's {title} GeoPackage, "
                                       f"version {rep['version']}, as GeoParquet in EPSG:27700 "
                                       f"({gtypes(lay)})." + layer_doc(pid, layer),
                        "datetime": release,
                        "os:version": rep["version"],
                        "proj:code": "EPSG:27700",
                        "proj:bbox": lay["bbox_27700"],
                        "table:primary_geometry": "geometry",
                        "table:row_count": lay["rows"],
                        "table:columns": table_columns(pid, layer, lay),
                    },
                    "assets": {"data": {
                        "href": f"./{layer}.parquet",
                        "type": "application/vnd.apache.parquet",
                        "title": f"{human}, GeoParquet (EPSG:27700)",
                        "description": f"Every row and column of OS's `{layer}` table, "
                                       "Hilbert-sorted, with a bbox covering column, in "
                                       "British National Grid.",
                        "roles": ["data"],
                        **rinfo(lay["file"]),
                        "table:row_count": lay["rows"],
                    }},
                    "links": [
                        {"rel": "root", "href": "../../catalog.json", "type": "application/json"},
                        {"rel": "parent", "href": "../collection.json", "type": "application/json"},
                        {"rel": "collection", "href": "../collection.json",
                         "type": "application/json"},
                        {"rel": "self", "href": f"{PUBLIC}/{cid}/{layer}/{layer}.json",
                         "type": "application/geo+json"},
                    ],
                }
                dump(ipath, item)
                item_paths.append(ipath)
                item_links.append({"rel": "item", "href": f"./{layer}/{layer}.json",
                                   "type": "application/geo+json",
                                   "title": f"{human} ({layer})"})
            ip = data_dir / cid / "items.parquet" if data_dir and cid in ONLY else None
            if ip is not None:
                write_items_parquet(item_paths, ip)
                info = finfo(ip)
            else:
                old = json.loads((cdir / "collection.json").read_text())["assets"]["items"]
                info = {k: old[k] for k in ("file:size", "file:checksum")}
            assets["items"] = {
                "href": "./items.parquet",
                "type": "application/vnd.apache.parquet",
                "title": "Item index (stac-geoparquet), one row per layer",
                "description": "A derived copy of the item JSON, for querying the layer list "
                               "with DuckDB; the item JSON is normative.",
                "roles": ["collection-mirror"],
                **info,
            }
        fields = pm.get("fields", {})
        assets["pmtiles"] = {
            "href": f"./{cid}.pmtiles",
            "type": "application/vnd.pmtiles",
            "title": f"{title}, PMTiles (zoom {pm['minzoom']}-{pm['maxzoom']}, "
                     f"{len(tile_layers)} layer{'s' if len(tile_layers) != 1 else ''})",
            "description": ("OS's own vector tiles, converted to PMTiles unchanged. Tile layers: "
                            if spec["kind"] == "zoomstack" else
                            "Vector tiles for the styles. Tile layers and their columns: ") +
                           "; ".join(f"`{name}` ({', '.join(fields.get(name, [])) or 'no attributes'})"
                                     for name in tile_layers) + ". Query the GeoParquet for the rest.",
            "roles": ["visual"],
            **rinfo(pm),
            "pmtiles:layers": tile_layers,
        }

    # Earlier OS versions, archived by tools/sync.py before it replaced them.
    for arc in rep.get("archives", []):
        for f in arc["files"]:
            rel = f["path"].split("/", 1)[1]
            name = Path(rel).stem
            key = f"version-{arc['version']}" + ("" if len(arc["files"]) == 1 else f"-{name}")
            assets[key] = {
                "href": f"./{rel}",
                "type": ("image/tiff; application=geotiff; profile=cloud-optimized"
                         if rel.endswith(".tif") else "application/vnd.apache.parquet"),
                "title": f"OS version {arc['version']}: {name} (earlier release, archived)",
                "description": f"The file this collection served for OS version "
                               f"{arc['version']} (released {arc['published'][:10]}), kept "
                               "unchanged when a newer release replaced it.",
                "roles": ["archive"],
                "file:size": f["size"], "file:checksum": f["checksum"]}
    assets.update(style_assets(cid, cdir, attrib))
    if (cdir / "thumbnail.png").exists():
        if spec["kind"] == "terrain":
            ttitle = f"{title}: the colour relief overview"
            tdesc = "The colour relief overview at the collection's full extent, on white."
        elif cid == "open-zoomstack":
            ttitle = f"{title}: default style over a light basemap"
            tdesc = ("Render of the default style over London: OS's tiles below zoom 6 hold "
                     "only the sea.")
        else:
            ttitle = f"{title}: default style over a light basemap"
            tdesc = ("Render of the default style over England, Wales and southern "
                     "Scotland. The collection also covers the rest of Scotland, which "
                     "is outside this frame.")
        assets["thumbnail"] = {
            "href": "./thumbnail.png", "type": "image/png",
            "title": ttitle,
            "description": tdesc,
            "roles": ["thumbnail"], **finfo(cdir / "thumbnail.png")}
    src = rep["source"]
    assets["source"] = {
        "href": src["url"], "type": "application/zip",
        "title": f"OS Downloads API: {src['file']} ({spec['source_format']}, GB, version "
                 f"{rep['version']})",
        "description": "The file this collection was converted from. The API redirects to a "
                       "short-lived signed URL on OS's file store. The checksum is the API's md5.",
        "roles": ["source"], "file:size": src["size"],
        "file:checksum": "d50110" + src["md5"]}
    if "source_extra" in rep:
        sx = rep["source_extra"]
        assets["source-tiles"] = {
            "href": sx["url"], "type": "application/vnd.mapbox-vector-tile",
            "title": f"OS Downloads API: {sx['file']} (Vector Tiles, MBTiles, GB)",
            "description": "OS's vector tiles, the source of the PMTiles here.",
            "roles": ["source"], "file:size": sx["size"], "file:checksum": "d50110" + sx["md5"]}

    related = [{"rel": "related", "href": f"../{o}/collection.json", "type": "application/json",
                "title": PRODUCTS_BY_CID[o]["title"]} for o in t["related"]]
    links = [
        {"rel": "root", "href": "../catalog.json", "type": "application/json",
         "title": ROOT_TITLE},
        {"rel": "parent", "href": "../catalog.json", "type": "application/json",
         "title": ROOT_TITLE},
        {"rel": "self", "href": url, "type": "application/json", "title": title},
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown",
         "title": "Collection README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown",
         "title": "Collection agent guide"},
        {"rel": "via", "href": docs_url, "type": "text/html",
         "title": f"{title} documentation on docs.os.uk (original source)"},
        {"rel": "via", "href": f"{API}/{pid}", "type": "application/json",
         "title": f"OS Downloads API product record for {pid}"},
        {"rel": "license", "href": OGL, "type": "text/html", "title": OGL_TITLE},
        {"rel": "license", "href": OS_TERMS, "type": "text/html",
         "title": "OS Downloads terms and conditions (OS OpenData under the OGL)"},
    ]
    if "pmtiles" in assets:
        links.append({"rel": "pmtiles", "href": f"./{cid}.pmtiles",
                      "type": "application/vnd.pmtiles", "title": assets["pmtiles"]["title"],
                      "pmtiles:layers": assets["pmtiles"]["pmtiles:layers"]})
    links += item_links + related + nav_links(url, title)

    coll = {
        "type": "Collection",
        "stac_version": "1.1.0",
        "stac_extensions": exts,
        "id": cid,
        "title": title,
        "description": description(pid, spec, rep),
        "license": "OGL-UK-3.0",
        "keywords": ["Ordnance Survey", "OS OpenData", "Great Britain", "United Kingdom",
                     *t["keywords"]],
        "providers": PROVIDERS,
        "attribution": attrib,
        "extent": {"spatial": {"bbox": [bbox]}, "temporal": {"interval": [[release, None]]}},
        "updated": rep["built"],
        "os:version": rep["version"],
        "os:release_date": release,
        "os:update_frequency": spec["cadence"],
        "assets": assets,
        "links": links,
        **extra,
    }
    dump(cdir / "collection.json", coll)
    write_text(cdir / "README.md", collection_readme(pid, spec, coll, rep))
    return coll


def description(pid: str, spec: dict, rep: dict) -> str:
    t = TEXTS[spec["collection"]]
    form = ("one COG" if spec["kind"] == "terrain" else
            "GeoParquet with PMTiles" if is_single(spec) else
            "one GeoParquet item per GeoPackage layer, with PMTiles")
    return (f"[Ordnance Survey]({OS_OPENDATA}) {spec['title']}, version {rep['version']}: "
            f"{lower_first(t['summary'])} Mirrored from the [OS Downloads API]"
            f"({API}/{pid}) as {form}, values unchanged, under the [{OGL_TITLE}]({OGL}). "
            "Read the [agent guide](AGENTS.md) before you query.")


# ------------------------------------------------------------------ READMEs

def columns_md(cols: list[dict]) -> str:
    rows = "\n".join(f"| `{c['name']}` | {c['type']} | {c['description'].replace('|', '/')} |"
                     for c in cols)
    return "| Column | Type | Meaning |\n|---|---|---|\n" + rows


def quickstart(spec: dict, rep: dict) -> str:
    cid = spec["collection"]
    if spec["kind"] == "terrain":
        return f"""```bash
# The height of the cell at the summit of Ben Nevis (British National Grid metres),
# read through HTTP range requests. Prints 1345.09997558594: 1345.1 m stored as float32.
gdallocationinfo -valonly -geoloc /vsicurl/{PUBLIC}/{cid}/{cid}.tif 216675 771275
```"""
    if is_single(spec):
        href = f"{PUBLIC}/{cid}/{cid}.parquet"
        (layer, lay), = rep["layers"].items()
    else:
        layer = next(iter(rep["layers"]))
        href = f"{PUBLIC}/{cid}/{layer}/{layer}.parquet"
    cols = [c["name"] for c in rep["layers"][layer]["columns"]
            if c["name"] not in ("geometry", "bbox")][:4]
    return f"""```sql
INSTALL spatial; LOAD spatial;
SELECT {', '.join(f'"{c}"' for c in cols)}
FROM read_parquet('{href}')
LIMIT 5;
```"""


def collection_readme(pid: str, spec: dict, coll: dict, rep: dict) -> str:
    cid = spec["collection"]
    t = TEXTS[cid]
    url = f"{PUBLIC}/{cid}/collection.json"
    if spec["kind"] == "terrain":
        r = rep["raster"]
        st = r["statistics"]
        contents = (f"One float32 COG of {r['shape'][1]:,} by {r['shape'][0]:,} cells at 50 m, "
                    f"from {rep['tiles']:,} OS tiles. Heights range from {st['minimum']} m to "
                    f"{st['maximum']} m (statistics embedded in the COG).")
        schema = ""
    elif is_single(spec):
        (layer, lay), = rep["layers"].items()
        contents = (f"One GeoParquet file of {lay['rows']:,} rows "
                    f"({gtypes(lay)}), with "
                    "every column OS supplies.")
        schema = "## Columns\n\n" + columns_md(coll["table:columns"]) + "\n"
    else:
        rows = "\n".join(
            f"| [`{name}`]({browser(f'{PUBLIC}/{cid}/{name}/{name}.json')}) | "
            f"{gtypes(lay)} | {lay['rows']:,} | "
            f"`{PUBLIC}/{cid}/{name}/{name}.parquet` |"
            for name, lay in rep["layers"].items())
        contents = ("One item per GeoPackage table. Each item's `table:columns` describes its "
                    "columns.\n\n| Layer | Geometry | Rows | GeoParquet |\n|---|---|---|---|\n" + rows)
        # One schema table per distinct column set, so a schema shared by many
        # layers (Boundary-Line) is printed once.
        groups: dict = {}
        for name, lay in rep["layers"].items():
            key = tuple(c["name"] for c in lay["columns"])
            groups.setdefault(key, []).append(name)
        parts = []
        for key, names in groups.items():
            cols = table_columns(pid, names[0], merged_profiles(rep["layers"], names))
            parts.append(f"### {', '.join(f'`{n}`' for n in names)}\n\n" + columns_md(cols))
        schema = "## Columns\n\n" + "\n\n".join(parts) + "\n"
    styles = "\n".join(
        f"| `{st['id']}`{' (default)' if st['default'] else ''} | {st['title']} | "
        f"{coll['assets']['style-' + st['id']]['description']} |" for st in STYLES[cid])
    known = "\n".join(f"- {k}" for k in known_issues(cid))
    rel = ", ".join(f"[{PRODUCTS_BY_CID[o]['title']}](../{o}/README.md)" for o in t["related"])
    if not rep["licence_txt"].strip():
        attrib_source = ("OS's general statement with the release year (the download has no "
                         "`licence.txt`)")
    elif any(ln.strip().startswith("\u00a9") for ln in rep["licence_txt"].splitlines()):
        attrib_source = ("from OS's `licence.txt` in the download, with OS's \"Contains OS "
                         "data\" prefix")
    else:
        attrib_source = "from OS's `licence.txt` in the download"
    return f"""# {coll['title']}

{nav_line(url)}

License: [{OGL_TITLE}]({OGL}). Attribution, {attrib_source}: **{coll['attribution']}**

{coll['description']}

## What the data describes

{t['narrative']}

## Version

OS version **{rep['version']}**, published on the OS download service on {rep['published'][:10]} (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "{spec['cadence']}" ([source]({spec['cadence_source']})). The mirror checks the OS Downloads API every day; see [How this mirror stays current]({REPO}#how-this-mirror-stays-current).

## Contents

{contents}

{schema}
## Quick start

{quickstart(spec, rep)}

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: {rel}.

## Map styles

| Style | Title | What it shows |
|---|---|---|
{styles}

## Known limitations

{known}

## Provenance

- Producer: [Ordnance Survey]({OS_OPENDATA}). Source: the [OS Downloads API]({API}/{pid}) ({spec['source_format']}, GB).
- Processing: {processing_notes(pid, spec, rep)}
- Host: Portolan Mirrors ({CONTACT}), built from the [source repository]({REPO}).
"""


# ------------------------------------------------------------------ root

ROOT_TITLE = "Ordnance Survey OpenData (Great Britain)"
PRODUCTS_BY_CID = {s["collection"]: s for s in PRODUCTS.values()}
ONLY: set[str] = set()


def root(colls: list[dict]) -> None:
    url = f"{PUBLIC}/catalog.json"
    desc = ("Mirror of [Ordnance Survey OpenData]({}), Great Britain's national open base map: "
            "OS Open Zoomstack, Open Roads, Boundary-Line, Open UPRN, Open USRN, Terrain 50, "
            "Open Rivers, Code-Point Open, Open Names, Open Built Up Areas and Open Greenspace, "
            "converted from the OS Downloads API to GeoParquet (in British National Grid), "
            "PMTiles and COG with OS's column names and values unchanged, under the [{}]({}). "
            "Each collection records the OS version it holds and is refreshed when OS "
            "publishes a new one. Start with the [agent guide](AGENTS.md).").format(
                OS_OPENDATA, OGL_TITLE, OGL)
    links = [
        {"rel": "root", "href": "./catalog.json", "type": "application/json", "title": ROOT_TITLE},
        {"rel": "self", "href": url, "type": "application/json", "title": ROOT_TITLE},
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown",
         "title": "Catalog README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown",
         "title": "Catalog agent guide"},
        {"rel": "icon", "href": "./_assets/icon.png", "type": "image/png",
         "title": "Grid square with contours and a road (not an Ordnance Survey logo)"},
        {"rel": "via", "href": OS_OPENDATA, "type": "text/html",
         "title": "OS OpenData on the Ordnance Survey website (original source)"},
        {"rel": "via", "href": API, "type": "application/json",
         "title": "OS Downloads API product list"},
        {"rel": "license", "href": OGL, "type": "text/html", "title": OGL_TITLE},
        *[{"rel": "child", "href": f"./{c['id']}/collection.json", "type": "application/json",
           "title": c["title"]} for c in colls],
        *[{"rel": "related", "href": h, "type": "application/json", "title": ti}
          for h, ti in RELATED_CATALOGS],
        *nav_links(url, ROOT_TITLE),
    ]
    cat = {"type": "Catalog", "stac_version": "1.1.0", "stac_extensions": [SCHEMA],
           "id": SLUG, "title": ROOT_TITLE, "description": desc,
           "updated": max(c["updated"] for c in colls), "links": links}
    dump(CAT / "catalog.json", cat)

    def size_of(c):
        if "table:row_count" in c:
            return f"{c['table:row_count']:,} rows"
        items = [lk for lk in c["links"] if lk["rel"] == "item"]
        if items:
            return f"{len(items)} layers"
        return "1 COG"
    rows = "\n".join(
        f"| [{c['title']}]({browser(PUBLIC + '/' + c['id'] + '/collection.json')}) | "
        f"{c['os:version']} | {size_of(c)} | {c['os:update_frequency']} | "
        f"[README]({c['id']}/README.md) · [AGENTS.md]({c['id']}/AGENTS.md) |"
        for c in colls)
    related = "\n".join(f"- [{ti}]({browser(h)})" for h, ti in RELATED_CATALOGS)
    third = [c["title"] for c in colls if "Royal Mail" in c["attribution"]]
    extra_rights = (" and ".join(third) if len(third) <= 2
                    else ", ".join(third[:-1]) + " and " + third[-1])
    write_text(CAT / "README.md", f"""# {ROOT_TITLE}

{nav_line(url)}

License: [{OGL_TITLE}]({OGL}). OS: "The terms and conditions on which the OS OpenData Download products are made available are contained within the Open Government Licence" ([terms]({OS_TERMS})). Attribution: **Contains OS data © Crown copyright and database right**, with the year of the release. {extra_rights} carry Royal Mail and National Statistics lines as well. Each collection's `attribution` is the statement from OS's `licence.txt` for that product; Open Zoomstack's download has none, so its attribution is OS's general statement with the release year.

{desc}

OS describes OS OpenData as "a portfolio of free digital geospatial datasets covering Great Britain, available for unrestricted, free commercial and personal reuse under the Open Government Licence (OGL)" ([OS OpenData]({OS_OPENDATA})). The products here are the base layers most other British public data is mapped against: the road and river networks, administrative and electoral boundaries, postcodes, place names, built-up areas, greenspace and terrain, and the UPRN and USRN identifiers that address and street records use.

## Collections

| Collection | OS version | Size | OS update frequency | Docs |
|---|---|---|---|---|
{rows}

Every vector file is GeoParquet in EPSG:27700 (British National Grid, metres), so layers join on geometry without reprojecting; see [AGENTS.md](AGENTS.md) for the joins.

## Not mirrored

OS also lists these open products on the Downloads API; they are outside this catalog's scope (raster maps, products OS publishes for other agencies, and the large detailed vector sets): 1:250 000 Scale Colour Raster, GB Overview Maps, MiniScale, OS OpenMap - Local, OS VectorMap District, OS Open Linked Identifiers, OS Open TOID, and the British Geological Survey products the API also lists. None needs a key or a login.

## Related catalogs

{related}

## Provenance

- Producer: [Ordnance Survey]({OS_OPENDATA}), through the [OS Downloads API]({API}).
- Host: Portolan Mirrors ({CONTACT}), from the [source repository]({REPO}).
- The mirror checks every product's version each day and rebuilds only the products that changed; see [How this mirror stays current]({REPO}#how-this-mirror-stays-current).
""")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data-dir", type=Path, help="write items.parquet here (the publish dir)")
    ap.add_argument("--only", action="append", choices=sorted(PRODUCTS_BY_CID),
                    help="write items.parquet only for these collections (repeatable); the "
                         "others keep the size and checksum their collection.json records")
    a = ap.parse_args()
    ONLY.update(a.only or PRODUCTS_BY_CID)
    missing = [s["collection"] for s in PRODUCTS.values()
               if not (REPORTS / f"{s['collection']}.json").exists()]
    if missing:
        raise SystemExit(f"no build report for {missing}; run tools/build_product.py")
    colls = []
    for pid, spec in PRODUCTS.items():
        rep = json.loads((REPORTS / f"{spec['collection']}.json").read_text())
        colls.append(build_collection(pid, spec, rep, a.data_dir.resolve() if a.data_dir else None))
    root(colls)
    print(f"catalog written: {len(colls)} collections")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
