#!/usr/bin/env python3
"""Behaviour of tools/build_product.py's conversion on a tiny GeoPackage.

No download. The test writes a three-row GeoPackage whose geometry column is
named `geom` (as some OS GeoPackages name it) and converts it the way the
build does. It checks that the column comes out as `geometry` in EPSG:27700,
the GeoPackage `fid` is dropped and every other column kept, Code-Point's
(0, 0) placeholder becomes a NULL geometry while the row stays, a Z of 0 is
dropped with force_2d, and the layer description counts rows and measures a
WGS84 bbox. It also checks that licence_text reads a cp1252 copyright sign.

Needs gpio (uv tool install geoparquet-io==1.8.0) and ogr2ogr; skips without
them, as the light CI job does. The sync workflow has both.

    python3 tests/test_build.py
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

if importlib.util.find_spec("duckdb") is None:
    print("skip: duckdb not installed (pip install -r requirements.txt)")
    raise SystemExit(0)
if not (shutil.which("gpio") and shutil.which("ogr2ogr")):
    print("skip: gpio or ogr2ogr not on PATH")
    raise SystemExit(0)

import build_product as bp  # noqa: E402

errors: list[str] = []


def ok(cond: bool, msg: str) -> None:
    print(("ok    " if cond else "FAIL  ") + msg)
    if not cond:
        errors.append(msg)


def features(geoms: list[dict]) -> dict:
    return {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"code": f"C{i}", "n": i}, "geometry": g}
        for i, g in enumerate(geoms)]}


with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    pts = tmp / "pts.geojson"
    pts.write_text(json.dumps(features([
        {"type": "Point", "coordinates": [0, 0]},
        {"type": "Point", "coordinates": [400000, 300000]},
        {"type": "Point", "coordinates": [530000, 180000]}])))
    lines = tmp / "lines.geojson"
    lines.write_text(json.dumps(features([
        {"type": "LineString", "coordinates": [[400000, 300000, 0], [400100, 300100, 0]]}])))
    gpkg = tmp / "t.gpkg"
    for src, layer, extra in ((pts, "pts", []), (lines, "lines", ["-update"])):
        subprocess.run(["ogr2ogr", "-q", *extra, "-f", "GPKG", "-a_srs", "EPSG:27700",
                        "-lco", "GEOMETRY_NAME=geom", "-nln", layer, str(gpkg), str(src)],
                       check=True)
    con = bp.duck()

    out = tmp / "pts.parquet"
    bp.gpio_from_gpkg(con, gpkg, "pts", out, null_origin=True)
    d = bp.describe_layer(con, out)
    names = [c["name"] for c in d["columns"]]
    ok(names == ["code", "n", "geometry"], f"columns kept, fid dropped, geometry named: {names}")
    ok(d["rows"] == 3, "every row kept, including the (0, 0) placeholder")
    nulls = con.execute(f"SELECT count(*) FROM read_parquet('{out}') WHERE geometry IS NULL"
                        ).fetchone()[0]
    ok(nulls == 1, "the (0, 0) point became a NULL geometry")
    ok(d["bbox_27700"] == [400000.0, 180000.0, 530000.0, 300000.0],
       f"the extent ignores the placeholder: {d['bbox_27700']}")
    w, s, e, n = d["bbox"]
    ok(-3 < w < 0 and 51 < s < 53 and -1 < e < 0 and 52 < n < 53,
       f"the WGS84 bbox is in England: {d['bbox']}")
    meta = json.loads(con.execute(
        f"SELECT decode(value) FROM parquet_kv_metadata('{out}') WHERE key = 'geo'").fetchone()[0])
    crs = meta["columns"]["geometry"].get("crs", {})
    ok("27700" in json.dumps(crs), "the GeoParquet records EPSG:27700")

    out = tmp / "lines.parquet"
    bp.gpio_from_gpkg(con, gpkg, "lines", out, force_2d=True)
    has_z = con.execute(f"SELECT ST_HasZ(geometry) FROM read_parquet('{out}')").fetchone()[0]
    ok(has_z is False, "force_2d drops the placeholder Z")

    ok(bp.gpkg_counts(gpkg) == {"pts": 3, "lines": 1}, "gpkg_counts counts each table's rows")
    csv = tmp / "u.csv"
    csv.write_text("UPRN,X\n1,2\n3,4")
    ok(bp.csv_rows(csv) == 2, "csv_rows counts data lines without a trailing newline")
    csv.write_text("UPRN,X\n1,2\n3,4\n")
    ok(bp.csv_rows(csv) == 2, "csv_rows counts data lines with a trailing newline")

    z = tmp / "src.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("doc/licence.txt", "Contains OS data \xa9 Crown copyright".encode("cp1252"))
    ok("\u00a9 Crown" in bp.licence_text(z), "licence_text decodes a cp1252 copyright sign")

if errors:
    raise SystemExit(1)
print("build behaviour checks passed")
