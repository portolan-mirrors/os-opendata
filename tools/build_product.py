#!/usr/bin/env python3
"""Convert one OS OpenData product download into the files this mirror hosts.

    python3 tools/build_product.py --product OpenRivers \\
        --downloads ../os-opendata-work/downloads \\
        --work /scratch/os-opendata-tmp --out ../os-opendata-work/publish

Reads `<downloads>/<product>/<file>` (tools/osapi.py fetches and verifies it
against the API md5) and writes, under `<out>/<collection>/`:

- vector products: one Hilbert-sorted GeoParquet per GeoPackage layer, in the
  source CRS (EPSG:27700), and one PMTiles archive holding every layer;
- OS Terrain 50: one float32 COG in EPSG:27700 plus two overview COGs in
  Web Mercator that the styles draw: an RGBA colour relief and a
  single-band 8-bit greyscale hillshade.

It then writes `tools/reports/<collection>.json`: version, source file,
per-layer row counts, columns, extents, checksums and the category profiles
the styles are checked against. tools/make_catalog.py reads only that report.

Guards: each layer's GeoParquet row count must equal the GeoPackage feature
count (or the CSV line count), and nothing is moved into `<out>` until every
layer of the product has converted.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from products import PRODUCTS, PROFILE, is_single  # noqa: E402

REPORTS = ROOT / "tools" / "reports"


def _gpio() -> list[str]:
    """gpio, through tools/gpio_wrap.py (see its docstring), with gpio's own Python."""
    exe = shutil.which("gpio")
    if not exe:
        raise SystemExit("gpio is not on PATH (uv tool install geoparquet-io==1.8.0)")
    py = Path(os.path.realpath(exe)).parent / "python"
    return [str(py), str(ROOT / "tools" / "gpio_wrap.py")]


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def sha256_multihash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(16 << 20):
            h.update(chunk)
    return "1220" + h.hexdigest()


def extract_member(zpath: Path, suffix: str, dest: Path) -> Path:
    """Stream one member out of a zip. OS zips carry no permission bits, so
    `unzip` writes unreadable files; reading through zipfile avoids that."""
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if n.lower().endswith(suffix)]
        if len(names) != 1:
            raise SystemExit(f"{zpath.name}: expected one *{suffix}, found {names}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with z.open(names[0]) as src, open(dest, "wb") as out:
            shutil.copyfileobj(src, out, 16 << 20)
    return dest


def licence_text(zpath: Path) -> str:
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if n.lower().endswith("licence.txt")]
        if not names:
            return ""
        raw = z.read(names[0])
    # OS writes the copyright sign in cp1252 in some zips, UTF-8 in others.
    for enc in ("utf-8", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())


def gpkg_counts(gpkg: Path) -> dict[str, int]:
    """Rows per feature table, counted with SQL (not gpkg_ogr_contents' cached count)."""
    import sqlite3
    con = sqlite3.connect(f"file:{gpkg}?mode=ro", uri=True)
    try:
        tables = [r[0] for r in con.execute(
            "SELECT table_name FROM gpkg_contents WHERE data_type = 'features'")]
        return {t: con.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0] for t in tables}
    finally:
        con.close()


def csv_rows(path: Path) -> int:
    """Data lines in a CSV with one header line, counted independently of the parser."""
    with open(path, "rb") as f:
        lines = sum(chunk.count(b"\n") for chunk in iter(lambda: f.read(1 << 24), b""))
        f.seek(-1, os.SEEK_END)
        if f.read(1) != b"\n":
            lines += 1  # no newline after the last row
    return lines - 1


def duck():
    import duckdb
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; SET preserve_insertion_order = true")
    return con


def gpio_from_gpkg(con, gpkg: Path, layer: str, out: Path, null_origin: bool = False,
                   force_2d: bool = False) -> None:
    """GeoPackage layer -> Hilbert-sorted GeoParquet, via a DuckDB stage file.

    DuckDB's ST_Read writes a GeoParquet stage that keeps the EPSG:27700 CRS;
    gpio then sorts, adds the bbox covering and writes the final file. gpio's
    own GeoPackage reader segfaults on the mixed LineString/MultiLineString
    Open USRN layer, so it never reads a GeoPackage here.

    `null_origin`: Code-Point Open gives postcodes with no coordinates (PQI
    90) the point (0, 0). Keep those rows with a NULL geometry, so the extent
    and the map are not dragged to the false origin.

    `force_2d`: Open USRN ships LineString Z geometries whose Z is 0 on every
    vertex; drop the placeholder dimension.
    """
    stage = out.with_suffix(".stage.parquet")
    desc = con.execute(
        "SELECT column_name, column_type FROM (DESCRIBE SELECT * FROM ST_Read(?, layer = ?))",
        [str(gpkg), layer]).fetchall()
    # The GeoPackage names its geometry column (`geometry`, `geom`, ...); find
    # it by type and always write it as `geometry`.
    gcols = [c for c, t in desc if t.startswith("GEOMETRY")]
    if len(gcols) != 1:
        raise SystemExit(f"{gpkg.name}/{layer}: expected one geometry column, got {gcols}")
    g = f'"{gcols[0]}"'
    keep = [c for c, _ in desc if c not in ("fid", gcols[0])]
    select = "".join(f'"{c}", ' for c in keep)
    geom = (f"CASE WHEN ST_X({g}) = 0 AND ST_Y({g}) = 0 THEN NULL ELSE {g} END"
            if null_origin else g)
    con.execute(f"COPY (SELECT {select}{geom} AS geometry FROM ST_Read(?, layer = ?))"
                f" TO '{stage}' (FORMAT parquet)", [str(gpkg), layer])
    run([*_gpio(), "convert", "geoparquet", stage, out, "--overwrite",
         *(["--force-2d"] if force_2d else [])])
    stage.unlink()


def gpio_from_wkt(stage: Path, out: Path) -> None:
    run([*_gpio(), "convert", "geoparquet", stage, out, "--wkt-column", "wkt",
         "--crs", "EPSG:27700", "--overwrite"])
    stage.unlink()


OS_DOCS = json.loads((ROOT / "tools" / "os_docs.json").read_text())


def profile_columns(pid: str, cid: str, layer: str, columns: list[str]) -> list[str]:
    """The styled columns, plus every column OS documents a code list for, so
    the catalog can print each code as the data spells it."""
    docs = OS_DOCS["columns"].get(pid, {}).get(layer, {})
    coded = [c for c in columns if (docs.get(c.lower()) or {}).get("codes")]
    styled = PROFILE.get(cid, {}).get(layer, [])
    return styled + [c for c in coded if c not in styled]


def profile_layer(con, path: Path, cols: list[str]) -> dict:
    prof = {}
    for col in cols:
        rows = con.execute(
            f'SELECT "{col}", count(*) FROM read_parquet(?) GROUP BY 1 ORDER BY 2 DESC, 1',
            [str(path)]).fetchall()
        prof[col] = [[v, n] for v, n in rows]
    return prof


def describe_layer(con, path: Path) -> dict:
    """Rows, columns, geometry types and extents of one GeoParquet file."""
    p = str(path)
    rows = con.execute("SELECT count(*) FROM read_parquet(?)", [p]).fetchone()[0]
    cols = [(r[0], r[1]) for r in con.execute(
        "SELECT column_name, column_type FROM (DESCRIBE SELECT * FROM read_parquet(?))", [p]).fetchall()]
    gtypes = sorted(r[0] for r in con.execute(
        "SELECT DISTINCT ST_GeometryType(geometry)::VARCHAR FROM read_parquet(?) "
        "WHERE geometry IS NOT NULL", [p]).fetchall())
    xmin, ymin, xmax, ymax = con.execute(
        "SELECT min(bbox.xmin), min(bbox.ymin), max(bbox.xmax), max(bbox.ymax) "
        "FROM read_parquet(?)", [p]).fetchone()
    return {
        "rows": rows,
        "columns": [{"name": n, "type": t} for n, t in cols if n != "bbox"],
        "geometry_types": gtypes,
        "bbox_27700": [xmin, ymin, xmax, ymax],
        "bbox": wgs84_extent(con, p),
    }


def wgs84_extent(con, p: str) -> list[float]:
    """Exact WGS 84 extent of every vertex (EPSG:27700 -> 4326, lon/lat order)."""
    box = con.execute(
        "SELECT ST_XMin(e), ST_YMin(e), ST_XMax(e), ST_YMax(e) FROM (SELECT ST_Extent_Agg("
        "ST_Transform(geometry, 'EPSG:27700', 'EPSG:4326', always_xy := true)) e"
        " FROM read_parquet(?))", [p]).fetchone()
    return [round(v, 6) for v in box]


def bng_to_wgs84(con, xmin, ymin, xmax, ymax) -> list[float]:
    """WGS 84 bbox of a British National Grid box, from 41 points per edge.

    always_xy keeps lon/lat order. The bbox is of the densified outline, so it
    contains every feature; it can exceed the features' own extent slightly."""
    pts = []
    for i in range(41):
        t = i / 40
        x, y = xmin + (xmax - xmin) * t, ymin + (ymax - ymin) * t
        pts += [(x, ymin), (x, ymax), (xmin, y), (xmax, y)]
    values = ",".join(f"({x},{y})" for x, y in pts)
    lon0, lat0, lon1, lat1 = con.execute(
        "SELECT min(ST_X(g)), min(ST_Y(g)), max(ST_X(g)), max(ST_Y(g)) FROM ("
        " SELECT ST_Transform(ST_Point(x, y), 'EPSG:27700', 'EPSG:4326', always_xy := true) g"
        f" FROM (VALUES {values}) t(x, y))").fetchone()
    return [round(lon0, 6), round(lat0, 6), round(lon1, 6), round(lat1, 6)]


def file_entry(path: Path, out_root: Path) -> dict:
    return {"path": path.relative_to(out_root).as_posix(), "size": path.stat().st_size,
            "checksum": sha256_multihash(path)}


# --------------------------------------------------------------------------- vectors


def tile(spec: dict, layer_files: dict[str, Path], work: Path, out: Path) -> None:
    """All layers of a product into one PMTiles archive, reprojected to Web Mercator."""
    args = ["tippecanoe", "-o", out, "--force", "-Z0", "-P", "--quiet"]
    args += spec.get("tippecanoe", [])
    filters, attrs = {}, set()
    for layer, path in layer_files.items():
        cfg = spec["layers"][layer]
        cols = {r[0] for r in duck().execute(
            "SELECT name FROM parquet_schema(?)", [str(path)]).fetchall()}
        absent = [c for c in cfg.get("attrs", []) if c not in cols]
        if absent:
            raise SystemExit(f"{layer}: tile columns {absent} are not in the layer; "
                             "fix its attrs in tools/products.py")
        name = spec["collection"] if is_single(spec) else layer
        seq = work / f"{name}.geojsonseq"
        with open(seq, "wb") as f:
            run([*_gpio(), "convert", "geojson", path], stdout=f)
        args += ["-L", f"{name}:{seq}"]
        attrs.update(cfg.get("attrs", []))
        conds = []
        if cfg.get("minzoom"):
            conds.append([">=", "$zoom", cfg["minzoom"]])
        if cfg.get("filter"):
            conds.append(cfg["filter"])
        if conds:
            filters[name] = conds[0] if len(conds) == 1 else ["all", *conds]
    for a in sorted(attrs):
        args += ["-y", a]
    if filters:
        args += ["-j", json.dumps(filters)]
    run(args)
    for seq in work.glob("*.geojsonseq"):
        seq.unlink()


def pmtiles_meta(path: Path) -> dict:
    """minzoom, maxzoom and vector layer names from the PMTiles header and metadata."""
    import gzip
    with open(path, "rb") as f:
        head = f.read(127)
        if head[:7] != b"PMTiles" or head[7] != 3:
            raise SystemExit(f"{path} is not a PMTiles v3 archive")
        off = int.from_bytes(head[24:32], "little")
        ln = int.from_bytes(head[32:40], "little")
        f.seek(off)
        raw = f.read(ln)
    if head[97] == 2:  # internal compression gzip
        raw = gzip.decompress(raw)
    meta = json.loads(raw)
    return {"minzoom": head[100], "maxzoom": head[101],
            "layers": [v["id"] for v in meta.get("vector_layers", [])],
            "fields": {v["id"]: sorted(v.get("fields", {})) for v in meta.get("vector_layers", [])}}


def build_vector(pid: str, spec: dict, src_zip: Path, work: Path, stage: Path, con) -> dict:
    cid = spec["collection"]
    layers = spec["layers"]
    files: dict[str, Path] = {}
    expected: dict[str, int] = {}
    if spec["kind"] == "uprn-csv":
        csv = extract_member(src_zip, ".csv", work / "uprn.csv")
        (layer,) = layers
        target = stage / f"{cid}.parquet"
        st = work / "uprn.stage.parquet"
        con.execute(
            "COPY (SELECT UPRN, X_COORDINATE, Y_COORDINATE, LATITUDE, LONGITUDE,"
            " ST_AsText(ST_Point(X_COORDINATE, Y_COORDINATE)) AS wkt"
            " FROM read_csv(?, header = true, columns = {'UPRN': 'BIGINT',"
            " 'X_COORDINATE': 'DOUBLE', 'Y_COORDINATE': 'DOUBLE', 'LATITUDE': 'DOUBLE',"
            " 'LONGITUDE': 'DOUBLE'})) TO '" + str(st) + "' (FORMAT parquet)", [str(csv)])
        expected[layer] = csv_rows(csv)
        csv.unlink()
        gpio_from_wkt(st, target)
        files[layer] = target
    else:
        gpkg = extract_member(src_zip, ".gpkg", work / f"{pid}.gpkg")
        counts = gpkg_counts(gpkg)
        missing = set(layers) - set(counts)
        extra = set(counts) - set(layers)
        if missing or extra:
            raise SystemExit(f"{pid}: GeoPackage layers changed: missing {sorted(missing)}, "
                             f"new {sorted(extra)}. Review tools/products.py.")
        for layer in layers:
            if is_single(spec):
                target = stage / f"{cid}.parquet"
            else:
                target = stage / layer / f"{layer}.parquet"
                target.parent.mkdir(parents=True, exist_ok=True)
            expected[layer] = counts[layer]
            gpio_from_gpkg(con, gpkg, layer, target, bool(spec.get("null_origin_points")),
                           bool(spec.get("force_2d")))
            files[layer] = target
        gpkg.unlink()

    report_layers = {}
    for layer, path in files.items():
        d = describe_layer(con, path)
        if d["rows"] != expected[layer]:
            raise SystemExit(f"{pid}/{layer}: {d['rows']} rows in GeoParquet, "
                             f"{expected[layer]} in the source")
        d["profiles"] = profile_layer(
            con, path, profile_columns(pid, cid, layer, [c["name"] for c in d["columns"]]))
        d["file"] = file_entry(path, stage.parent)
        report_layers[layer] = d

    pm = stage / f"{cid}.pmtiles"
    if spec["kind"] == "zoomstack":
        mb = work / "zoomstack.mbtiles"
        shutil.copyfile(src_zip.parent / spec["_extra_file"], mb)
        run(["tile-join", "-o", pm, "--force", "--no-tile-size-limit", "--quiet", mb])
        mb.unlink()
    else:
        tile(spec, files, work, pm)
    tiles = {**file_entry(pm, stage.parent), **pmtiles_meta(pm)}
    return {"layers": report_layers, "pmtiles": tiles}


# --------------------------------------------------------------------------- terrain

RELIEF = """\
nv 0 0 0 0
-200 70 130 180 255
0 70 130 180 255
0.1 112 153 89 255
50 145 180 107 255
150 196 205 132 255
300 223 205 140 255
500 201 160 103 255
700 166 121 84 255
900 140 110 100 255
1100 190 180 175 255
1345 255 255 255 255
"""


def build_terrain(spec: dict, src_zip: Path, work: Path, stage: Path) -> dict:
    """2,858 ASCII grid tiles (each in its own zip, inside the product zip) -> COGs."""
    cid = spec["collection"]
    with zipfile.ZipFile(src_zip) as z:
        members = sorted(n for n in z.namelist() if n.endswith(".zip"))
    inputs = []
    for m in members:
        tile_name = Path(m).name.split("_")[0].upper()
        inputs.append(f"/vsizip//vsizip/{src_zip.resolve()}/{m}/{tile_name}.asc")
    lst = work / "tiles.txt"
    lst.write_text("\n".join(inputs) + "\n")
    vrt = work / "terrain.vrt"
    # Some tiles hold only whole metres and would open as Int32; read all as Float32.
    run(["gdalbuildvrt", "-q", "-oo", "DATATYPE=Float32", "-a_srs", "EPSG:27700",
         "-vrtnodata", "-9999", "-input_file_list", lst, vrt])
    n_sources = vrt.read_text().count("<SimpleSource") + vrt.read_text().count("<ComplexSource")
    if n_sources != len(inputs):
        raise SystemExit(f"terrain VRT holds {n_sources} of {len(inputs)} tiles")
    data = stage / f"{cid}.tif"
    run(["gdal_translate", "-q", "-of", "COG", "-co", "COMPRESS=DEFLATE",
         "-co", "PREDICTOR=FLOATING_POINT", "-co", "LEVEL=9", "-co", "BLOCKSIZE=512",
         "-co", "NUM_THREADS=16", "-co", "OVERVIEW_RESAMPLING=AVERAGE",
         "-co", "STATISTICS=YES", vrt, data])
    # Overviews for maps: Web Mercator at about 76 m (zoom 11), uint8.
    merc = work / "terrain-3857.tif"
    run(["gdalwarp", "-q", "-t_srs", "EPSG:3857", "-tr", "76.43702828517625", "76.43702828517625",
         "-r", "average", "-dstnodata", "-9999", "-multi", "-wo", "NUM_THREADS=16",
         "-co", "TILED=YES", "-co", "COMPRESS=DEFLATE", vrt, merc])
    ramp = work / "relief.txt"
    ramp.write_text(RELIEF)
    relief_tmp, shade_tmp = work / "relief.tif", work / "shade.tif"
    run(["gdaldem", "color-relief", "-q", "-alpha", merc, ramp, relief_tmp,
         "-co", "TILED=YES", "-co", "COMPRESS=DEFLATE"])
    run(["gdaldem", "hillshade", "-q", "-multidirectional", "-z", "2", merc, shade_tmp,
         "-co", "TILED=YES", "-co", "COMPRESS=DEFLATE"])
    relief = stage / "overview-relief.tif"
    shade = stage / "overview-hillshade.tif"
    for src, dst in ((relief_tmp, relief), (shade_tmp, shade)):
        run(["gdal_translate", "-q", "-of", "COG", "-co", "COMPRESS=DEFLATE",
             "-co", "BLOCKSIZE=512", "-co", "OVERVIEW_RESAMPLING=AVERAGE", src, dst])
    for p in (merc, relief_tmp, shade_tmp, vrt, lst):
        p.unlink()
    info = json.loads(subprocess.run(["gdalinfo", "-json", "-stats", str(data)], check=True,
                                     capture_output=True, text=True).stdout)
    band = info["bands"][0]
    gt = info["geoTransform"]
    w, h = info["size"]
    con = duck()
    bbox_native = [gt[0], gt[3] + gt[5] * h, gt[0] + gt[1] * w, gt[3]]
    for p in (data.with_suffix(".tif.aux.xml"),):
        if p.exists():
            p.unlink()
    return {
        "tiles": len(inputs),
        "raster": {
            **file_entry(data, stage.parent),
            "shape": [h, w], "transform": [gt[1], gt[2], gt[0], gt[4], gt[5], gt[3]],
            "nodata": band.get("noDataValue"),
            "statistics": {k: round(float(band["metadata"][""][f"STATISTICS_{k.upper()}"]), 3)
                           for k in ("minimum", "maximum", "mean", "stddev")},
            "bbox_27700": bbox_native,
            "bbox": bng_to_wgs84(con, *bbox_native),
        },
        "overviews": {"relief": file_entry(relief, stage.parent),
                      "hillshade": file_entry(shade, stage.parent)},
    }


# --------------------------------------------------------------------------- main


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--product", required=True, choices=sorted(PRODUCTS))
    ap.add_argument("--downloads", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--upstream", type=Path, default=ROOT / "tools" / "upstream.json",
                    help="the probe record this build matches (tools/sync.py writes it)")
    a = ap.parse_args()

    pid = a.product
    spec = dict(PRODUCTS[pid])
    cid = spec["collection"]
    up = json.loads(a.upstream.read_text())[pid]
    src_zip = a.downloads / pid / up["file"]
    if not src_zip.exists() or src_zip.stat().st_size != up["size"]:
        raise SystemExit(f"{src_zip}: missing or not the size the probe recorded; run tools/osapi.py download")
    if "extra" in up:
        spec["_extra_file"] = up["extra"]["fileName"]

    work = a.work / pid
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    # Build into <out>/.staging/<cid>/ so report paths read <cid>/..., then
    # swap the directory in only once every layer converted.
    staging = a.out / ".staging"
    stage = staging / cid
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    final = a.out / cid

    report = {
        "product": pid,
        "collection": cid,
        "version": up["version"],
        "published": up["published"],
        "built": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {k: up[k] for k in ("file", "size", "md5", "url")},
        "licence_txt": licence_text(src_zip),
    }
    if "extra" in up:
        report["source_extra"] = {"file": up["extra"]["fileName"], "size": up["extra"]["size"],
                                  "md5": up["extra"]["md5"], "url": up["extra"]["url"]}
    if spec["kind"] == "terrain":
        report.update(build_terrain(spec, src_zip, work, stage))
    else:
        report.update(build_vector(pid, spec, src_zip, work, stage, duck()))

    # Swap the new build in only now that every layer converted.
    if final.exists():
        shutil.rmtree(final)
    os.rename(stage, final)
    try:
        staging.rmdir()
    except OSError:  # another product is building beside this one
        pass
    shutil.rmtree(work, ignore_errors=True)
    REPORTS.mkdir(exist_ok=True)
    out = REPORTS / f"{cid}.json"
    out.write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + "\n")
    print(f"{cid}: wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
