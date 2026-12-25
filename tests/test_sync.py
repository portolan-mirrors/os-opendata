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

# The per-product loop: one product publishes, the next fails part-way.
import os  # noqa: E402
import tempfile  # noqa: E402

with tempfile.TemporaryDirectory() as td:
    t = Path(td)
    cat, reps = t / "catalog", t / "reports"
    (cat / "open-rivers").mkdir(parents=True)
    (cat / "open-roads" / "road_link").mkdir(parents=True)
    reps.mkdir()
    (cat / "catalog.json").write_text("root-v1")
    (cat / "README.md").write_text("readme-v1")
    (cat / "open-rivers" / "collection.json").write_text("rivers-v1")
    (cat / "open-roads" / "collection.json").write_text("roads-v1")
    (cat / "open-roads" / "road_link" / "road_link.json").write_text("item-v1")
    (reps / "open-rivers.json").write_text('{"version": "1"}')
    (reps / "open-roads.json").write_text('{"version": "1"}')
    up = t / "upstream.json"
    up.write_text(json.dumps({p: {"version": "1", "md5": "a"} for p in ("OpenRivers", "OpenRoads")}))
    out = t / "out.txt"
    saved = (sync.CATALOG, sync.REPORTS, sync.UPSTREAM, sync.sync_product, sync.osapi.probe,
             sync.cleanup, list(sys.argv), os.environ.get("GITHUB_OUTPUT"))
    sync.CATALOG, sync.REPORTS, sync.UPSTREAM = cat, reps, up

    def fake_sync(pid, rec, work, dry_run, port):
        state = json.loads(up.read_text())
        state[pid] = rec
        up.write_text(json.dumps(state))
        cid = PRODUCTS[pid]["collection"]
        (cat / cid / "collection.json").write_text(f"{cid}-v2")
        (cat / "catalog.json").write_text(f"root-{cid}")
        (reps / f"{cid}.json").write_text('{"version": "2"}')
        if pid == "OpenRoads":
            (cat / cid / "road_link" / "road_link.json").unlink()
            (cat / cid / "new.json").write_text("new")
            raise RuntimeError("gate failed")

    sync.sync_product = fake_sync
    sync.osapi.probe = lambda: {p: {"version": "2", "md5": "b"} for p in ("OpenRivers", "OpenRoads")}
    sync.cleanup = lambda work, pid: None
    sys.argv = ["sync.py", "--work", str(t / "work"), "--product", "OpenRivers",
                "--product", "OpenRoads"]
    os.environ["GITHUB_OUTPUT"] = str(out)
    try:
        code = sync.main()
    finally:
        (sync.CATALOG, sync.REPORTS, sync.UPSTREAM, sync.sync_product, sync.osapi.probe,
         sync.cleanup, sys.argv, gho) = saved
        if gho is None:
            os.environ.pop("GITHUB_OUTPUT", None)
        else:
            os.environ["GITHUB_OUTPUT"] = gho
    check(code == 1, "a failed product makes the run exit 1")
    check(out.read_text().splitlines()[-1] == "changed=true",
          "changed=true survives a later product's failure")
    state = json.loads(up.read_text())
    check(state == {"OpenRivers": {"version": "2", "md5": "b"},
                   "OpenRoads": {"version": "1", "md5": "a"}},
          "upstream.json keeps the published product and restores the failed one")
    check((cat / "open-rivers" / "collection.json").read_text() == "open-rivers-v2",
          "the published product's metadata stays")
    check((cat / "catalog.json").read_text() == "root-open-rivers",
          "the root is restored to its state after the published product")
    check((cat / "open-roads" / "collection.json").read_text() == "roads-v1"
          and (cat / "open-roads" / "road_link" / "road_link.json").read_text() == "item-v1"
          and not (cat / "open-roads" / "new.json").exists()
          and json.loads((reps / "open-roads.json").read_text()) == {"version": "1"},
          "the failed product's files are restored exactly: edits undone, deletions "
          "back, additions removed")

if failures:
    raise SystemExit(1)
