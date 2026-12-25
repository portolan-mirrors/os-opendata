#!/usr/bin/env python3
"""Layout, item-mirror and style gates for every collection.

1. A collection built from one GeoPackage layer (or one COG) MUST expose it as
   a collection-level `data` asset with no items (PORTO-CORE-017, rashid
   PTL-COL-001); that is the exemption from the items.parquet rule. A
   collection with item links MUST publish an `items.parquet` stac-geoparquet
   mirror with role `collection-mirror` (PORTO-FMT-040, PORTO-FMT-041), and it
   MUST index exactly the items the collection links; the test fails if one is
   missing. With QUERY_DATA_DIR set, the file itself is read and its rows,
   `stac_version`, `assets`, `bbox` and `geometry` columns are checked.
2. The items are exactly the layers tools/products.py lists, each item's row
   count is the one the build report measured, and every column has a
   description.
3. Each vector collection has one PMTiles link with layers; every collection
   has exactly one default style and a thumbnail.
4. The style assets are exactly the styles in tools/styles.py, with the
   default role where it says so. For every `match` a style layer colours
   by, each label is a value the build measured in that column, and, unless
   the layer is filtered to a subset, every populated value has a colour
   (bar the values tools/styles.py marks `undrawn`).
5. Each style's vector source is the collection's own PMTiles, and every
   source carries the collection's attribution.
6. No file under catalog/ holds the template's TODO(setup) placeholder.

    python3 tests/test_layout.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from products import PRODUCTS, is_single  # noqa: E402
from styles import STYLES  # noqa: E402

failures = []


def fail(msg: str) -> None:
    failures.append(msg)
    print(f"FAIL  {msg}")


def match_labels(layer: dict, column: str) -> list:
    """Every label a `match` on `column` lists in one style layer's paint."""
    out = []

    def walk(expr):
        if isinstance(expr, list):
            if expr and expr[0] == "match" and expr[1] == ["get", column]:
                for lab in expr[2:-1][0::2]:
                    out.extend(lab if isinstance(lab, list) else [lab])
            for x in expr:
                walk(x)
    walk(list(layer.get("paint", {}).values()))
    return out


# The template's placeholders never publish.
for f in sorted((ROOT / "catalog").rglob("*")):
    if f.is_file() and f.suffix in (".md", ".json") and "TODO(setup)" in f.read_text():
        fail(f"{f.relative_to(ROOT)}: still holds a TODO(setup) placeholder")

root = json.loads((ROOT / "catalog" / "catalog.json").read_text())
children = [(ROOT / "catalog" / link["href"]).resolve()
            for link in root["links"] if link["rel"] == "child"]
expected = [(ROOT / "catalog" / s["collection"] / "collection.json").resolve()
            for s in PRODUCTS.values()]
if sorted(children) != sorted(expected) or len(set(children)) != len(children):
    fail(f"root child links {children} are not exactly {expected}")

data_dir = os.environ.get("QUERY_DATA_DIR")

OS_DOCS = json.loads((ROOT / "tools" / "os_docs.json").read_text())


def check_codes(where: str, pid: str, layer: str, columns: list, rep_layer: dict) -> None:
    """A documented code that occurs in the data is printed as the data spells it."""
    docs = OS_DOCS["columns"].get(pid, {}).get(layer, {})
    for c in columns:
        codes = (docs.get(c["name"].lower()) or {}).get("codes") or {}
        prof = rep_layer.get("profiles", {}).get(c["name"])
        if codes and prof is None:
            fail(f"{where}: {c['name']} has an OS code list but the build did not profile it")
            continue
        norm = {" ".join(str(v).replace(",", ", ").split()).lower(): str(v)
                for v, _n in prof or [] if v is not None}
        has_null = any(v is None for v, _n in prof or [])
        for entry in codes:
            members = entry.split() if all(
                t.isupper() and 2 <= len(t) <= 4 for t in entry.split()) and " " in entry else [entry]
            for code in members:
                got = norm.get(" ".join(code.replace(",", ", ").split()).lower())
                if got is not None and f"`{got}`" not in c["description"]:
                    fail(f"{where}: {c['name']} lists {code!r}; the data spells it {got!r}")
                occurs = got is not None or (code.upper() == "NULL" and has_null)
                if occurs and f"`{code}` (no rows" in c["description"]:
                    fail(f"{where}: {c['name']} marks {code!r} as having no rows, but it occurs")
                if occurs and f"`{code}` (SQL NULL; no rows" in c["description"]:
                    fail(f"{where}: {c['name']} marks NULL as having no rows, but it occurs")
        # Every populated value is findable in the description, documented or not.
        for got in norm.values() if codes else ():
            if f"`{got}`" not in c["description"]:
                fail(f"{where}: {c['name']} value {got!r} occurs but is not in the description")


for pid, spec in PRODUCTS.items():
    cid = spec["collection"]
    path = ROOT / "catalog" / cid / "collection.json"
    if not path.exists():
        fail(f"{cid}: no collection.json")
        continue
    coll = json.loads(path.read_text())
    rep = json.loads((ROOT / "tools" / "reports" / f"{cid}.json").read_text())
    for ln in rep["licence_txt"].splitlines():
        if ln.strip().startswith(("Contains", "This product contains")) \
                and ln.strip().rstrip(".") not in coll.get("attribution", ""):
            fail(f"{cid}: attribution drops the licence.txt line {ln.strip()!r}")
    assets = coll["assets"]
    items = [link for link in coll["links"] if link["rel"] == "item"]
    data = [k for k, a in assets.items() if "data" in a.get("roles", [])]

    if spec["kind"] == "terrain" or is_single(spec):
        if items or data != ["data"]:
            fail(f"{cid}: a single-file collection needs one collection-level data asset "
                 f"and no items; has items={len(items)} data={data}")
        if spec["kind"] != "terrain":
            if coll.get("table:row_count") != next(iter(rep["layers"].values()))["rows"]:
                fail(f"{cid}: table:row_count does not match the build report")
            for c in coll.get("table:columns", []):
                if not c.get("description"):
                    fail(f"{cid}: column {c['name']} has no description")
            (lname, lrep), = rep["layers"].items()
            check_codes(cid, pid, lname, coll.get("table:columns", []), lrep)
    else:
        mirror = [a for a in assets.values() if "collection-mirror" in a.get("roles", [])
                  and a["href"] == "./items.parquet"]
        if not items:
            fail(f"{cid}: a multi-layer collection has no items")
        if len(mirror) != 1:
            fail(f"{cid}: has {len(items)} items but no items.parquet collection-mirror asset")
        names = sorted(link["href"].split("/")[1] for link in items)
        if names != sorted(spec["layers"]):
            fail(f"{cid}: items {names} are not the layers in tools/products.py")
        for name in names:
            item = json.loads((ROOT / "catalog" / cid / name / f"{name}.json").read_text())
            props = item["properties"]
            if props.get("table:row_count") != rep["layers"][name]["rows"]:
                fail(f"{cid}/{name}: table:row_count does not match the build report")
            for c in props.get("table:columns", []):
                if not c.get("description"):
                    fail(f"{cid}/{name}: column {c['name']} has no description")
            check_codes(f"{cid}/{name}", pid, name, props.get("table:columns", []),
                        rep["layers"][name])
            if list(item["assets"]) != ["data"]:
                fail(f"{cid}/{name}: item assets {list(item['assets'])}, expected data")
        if data_dir and mirror:
            import duckdb
            ip = Path(data_dir) / cid / "items.parquet"
            try:
                rel = duckdb.sql(f"SELECT * FROM read_parquet('{ip}')")
                cols = rel.columns
                ids = sorted(r[0] for r in duckdb.sql(
                    f"SELECT id FROM read_parquet('{ip}')").fetchall())
            except duckdb.Error as exc:
                fail(f"{cid}: items.parquet unreadable: {exc}")
            else:
                for col in ("stac_version", "assets", "bbox", "geometry", "id"):
                    if col not in cols:
                        fail(f"{cid}: items.parquet has no {col} column")
                if ids != names:
                    fail(f"{cid}: items.parquet rows {ids} are not the item links {names}")

    if spec["kind"] != "terrain":
        pm = [link for link in coll["links"] if link["rel"] == "pmtiles"]
        if len(pm) != 1 or not pm[0].get("pmtiles:layers"):
            fail(f"{cid}: needs one pmtiles link with pmtiles:layers")
    defaults = [k for k, a in assets.items() if {"style", "default"} <= set(a.get("roles", []))]
    if len(defaults) != 1:
        fail(f"{cid}: {len(defaults)} default styles")
    if "thumbnail" not in assets:
        fail(f"{cid}: no thumbnail asset")

    styles = {k: a for k, a in assets.items() if "style" in a.get("roles", [])}
    want = {f"style-{st['id']}" for st in STYLES[cid]}
    if set(styles) != want:
        fail(f"{cid}: style assets {sorted(styles)}, expected {sorted(want)}")
    profiles = {name: lay.get("profiles", {}) for name, lay in rep.get("layers", {}).items()}
    for st in STYLES[cid]:
        asset = styles.get(f"style-{st['id']}")
        if asset is None:
            continue
        if asset["href"] != f"./styles/{st['id']}.json":
            fail(f"{cid}/{st['id']}: style asset href {asset['href']}")
        if ("default" in asset["roles"]) != bool(st["default"]):
            fail(f"{cid}/{st['id']}: default role does not match tools/styles.py")
        style = json.loads((path.parent / asset["href"]).read_text())
        for name, src in style["sources"].items():
            if src["type"] == "vector" and src.get("url") != f"pmtiles://../{cid}.pmtiles":
                fail(f"{cid}/{st['id']}: source {name} is {src.get('url')}")
        for name, src in style["sources"].items():
            if src.get("attribution") != coll["attribution"]:
                fail(f"{cid}/{st['id']}: source {name} attribution is not the collection's")
        for layer, column, labels, style_layer in st.get("checks", []):
            # Zoomstack's three road layers are one `roads` tile layer.
            layers = ([n for n in profiles if n.startswith("roads_")]
                      if layer == "roads_*" else [layer])
            present: set = set()
            for n in layers:
                prof = profiles.get(n, {}).get(column)
                if prof is None:
                    fail(f"{cid}/{st['id']}: the build did not profile {n}.{column}")
                    continue
                present |= {v for v, _count in prof if v is not None}
            target = [lay for lay in style["layers"] if lay["id"] == style_layer]
            if len(target) != 1:
                fail(f"{cid}/{st['id']}: no style layer {style_layer!r}")
                continue
            used = set(match_labels(target[0], column))
            if set(labels) != used:
                fail(f"{cid}/{st['id']}: {style_layer} colours {column} by {sorted(used, key=str)}, "
                     f"not the checked list in tools/styles.py")
            for lb in sorted(set(labels) - present, key=str):
                fail(f"{cid}/{st['id']}: legend lists {lb!r}, which {column} does not have")
            # A filtered style layer draws a chosen subset (for example only
            # settlements); one that colours every feature must give every
            # populated value a colour, except values it never draws.
            if "filter" not in target[0]:
                for lb in sorted(present - set(labels) - set(st.get("undrawn", [])), key=str):
                    fail(f"{cid}/{st['id']}: populated {column} value {lb!r} has no colour")
    print(f"ok    {cid}")

if failures:
    raise SystemExit(1)
print("layout, item-mirror and style gates passed")
