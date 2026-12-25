#!/usr/bin/env python3
"""Offline checks of tools/sync.py's change detection and archive naming.

No network and no bucket: the probe itself runs in the scheduled workflow.

    python3 tests/test_sync.py
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import sync  # noqa: E402
from products import PRODUCTS  # noqa: E402

state = json.loads((ROOT / "tools" / "upstream.json").read_text())
failures = []


def check(cond: bool, msg: str) -> None:
    print(("ok    " if cond else "FAIL  ") + msg)
    if not cond:
        failures.append(msg)


check(sorted(state) == sorted(PRODUCTS), "upstream.json records every product in tools/products.py")
for pid, rec in state.items():
    check(all(rec.get(k) for k in ("version", "file", "size", "md5", "url", "published")),
          f"{pid}: upstream.json has version, file, size, md5, url and published")
    rep = json.loads((ROOT / "tools" / "reports" / f"{PRODUCTS[pid]['collection']}.json")
                     .read_text())
    check(rep["version"] == rec["version"] and rep["source"]["md5"] == rec["md5"],
          f"{pid}: the build report was built from the release upstream.json records")

check(sync.changed_products(state, copy.deepcopy(state)) == [], "an identical probe is no change")
pid = "OpenRivers"
for field, value in (("version", "2099-01"), ("md5", "0" * 32), ("size", 1),
                     ("file", "other.zip")):
    new = copy.deepcopy(state)
    new[pid][field] = value
    check(sync.changed_products(state, new) == [pid], f"a new {field} is a change of {pid} only")
new = copy.deepcopy(state)
new[pid]["published"] = "2099-01-01T00:00:00Z"
check(sync.changed_products(state, new) == [], "a new release time alone is no change")
new = copy.deepcopy(state)
new["OpenZoomstack"]["extra"]["md5"] = "0" * 32
check(sync.changed_products(state, new) == ["OpenZoomstack"],
      "new Zoomstack vector tiles are a change")
old = copy.deepcopy(state)
del old[pid]
check(sync.changed_products(old, state) == [pid], "a product new to the state is a change")

check(sync.archive_path("terrain-50/terrain-50.tif", "2026-07")
      == "terrain-50/versions/2026-07/terrain-50.tif", "single-file archive path")
check(sync.archive_path("open-roads/road_link/road_link.parquet", "2026-10")
      == "open-roads/versions/2026-10/road_link/road_link.parquet", "layer archive path")
rep = json.loads((ROOT / "tools" / "reports" / "terrain-50.json").read_text())
check([f["path"] for f in sync.data_files(rep)] == ["terrain-50/terrain-50.tif"],
      "the COG is Terrain 50's file of record")
rep = json.loads((ROOT / "tools" / "reports" / "open-roads.json").read_text())
check(sorted(f["path"] for f in sync.data_files(rep))
      == sorted(f"open-roads/{n}/{n}.parquet" for n in PRODUCTS["OpenRoads"]["layers"]),
      "each layer's GeoParquet is archived, and nothing else")
rec = sync.archive(rep, dry_run=True)
check(rec["version"] == rep["version"] and all("/versions/" in f["path"] for f in rec["files"]),
      "a dry-run archive records the versions/ paths and copies nothing")

if failures:
    raise SystemExit(1)
