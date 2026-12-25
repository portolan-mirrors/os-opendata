#!/usr/bin/env python3
"""Keep the mirror in step with the OS Downloads API, one product at a time.

OS releases each product on its own cadence (monthly for Open USRN, every six
weeks for Open UPRN, yearly for Terrain 50), so the job runs daily and almost
always does nothing.

probe (every run, 3 requests per product, a few kB)
    For each product, GET its record (`version`) and its downloads listing
    (the GB file's name, size and md5; for Zoomstack also the vector tiles),
    and HEAD the file's blob for its release time. Compare with
    tools/upstream.json. A product changed when its version, file name, size
    or md5 changed; a new release time alone is not a change (OS re-uploads).

    nothing changed -> changed=false, exit 0.
    some changed    -> changed=<space-separated product ids>.

rebuild (only the changed products, or those named with --product)
    For each product, in API order:
    1. Download its file(s) and check them against the API's size and md5.
    2. tools/build_product.py into <work>/publish/<collection>; its guards stop
       the build when a GeoPackage's layers differ from tools/products.py.
    3. Archive the outgoing data: each GeoParquet (or the COG) the collection
       serves now is copied, server-side in the bucket, to
       <collection>/versions/<old OS version>/<same path>. The copy is checked
       against the size the old build report recorded first. An archive
       already present with that size (a retried run) is kept; one of another
       size stops the run, since an archive is never replaced.
    4. Carry the archive list into the new build report, render the
       thumbnail if a chiitiler server is up (a failed render keeps the old
       image), regenerate the catalog (tools/make_catalog.py writes
       items.parquet into the publish dir), and record the product's new
       probe in tools/upstream.json.
    5. Run the offline gates (tests/run_all.py with CI_LIGHT=1). Only then
       upload the collection's new data and publish the metadata.
    6. Delete the product's work files before the next one, whether it
       published or failed (Zoomstack needs about 20 GB).

    A product that fails is restored in catalog/ and tools/, so the next run
    sees it as changed again; the others carry on, and the run then exits 1 so
    the workflow opens an issue. `changed=true` is written as soon as one
    product published, so the commit job records it even when another failed.

    python3 tools/sync.py --probe-only
    python3 tools/sync.py --work ../os-opendata-work/sync [--product ID ...] [--dry-run]

--dry-run builds, regenerates and gates locally (upstream.json included, so the
gates see a consistent tree) but writes nothing to the bucket; the workflow
commits nothing after a dry run.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import osapi  # noqa: E402
from products import PRODUCTS  # noqa: E402

UPSTREAM = ROOT / "tools" / "upstream.json"
REPORTS = ROOT / "tools" / "reports"
CATALOG = ROOT / "catalog"
COMPARED = ("version", "file", "size", "md5")


def output(**kv) -> None:
    for k, v in kv.items():
        print(f"{k}={v}")
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a") as f:
            for k, v in kv.items():
                f.write(f"{k}={v}\n")


def changed_products(old: dict, new: dict) -> list[str]:
    """Products whose release differs. A product new to the probe is a change."""
    out = []
    for pid, rec in new.items():
        prev = old.get(pid)
        if prev is None or any(prev.get(k) != rec.get(k) for k in COMPARED):
            out.append(pid)
            continue
        pe, ne = prev.get("extra"), rec.get("extra")
        if (pe or ne) and (not pe or not ne or any(pe.get(k) != ne.get(k)
                                                   for k in ("fileName", "size", "md5"))):
            out.append(pid)
    return out


def data_files(report: dict) -> list[dict]:
    """The files of record a collection serves: GeoParquet, or the COG."""
    if "raster" in report:
        return [report["raster"]]
    return [lay["file"] for lay in report["layers"].values()]


def archive_path(path: str, version: str) -> str:
    """terrain-50/terrain-50.tif -> terrain-50/versions/2026-07/terrain-50.tif"""
    cid, rest = path.split("/", 1)
    return f"{cid}/versions/{version}/{rest}"


def bucket_client():
    from publish import aws_session, load_config, split_s3_uri
    config = load_config()
    bucket, prefix = split_s3_uri(config["write_prefix"])
    return aws_session(config).client("s3"), bucket, prefix


def head_size(s3, bucket: str, key: str) -> int | None:
    try:
        return s3.head_object(Bucket=bucket, Key=key)["ContentLength"]
    except s3.exceptions.ClientError as exc:
        if exc.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return None
        raise


def archive(old: dict, dry_run: bool) -> dict:
    """Copy the outgoing data files to versions/<old version>/; return the record."""
    version = old["version"]
    files = []
    for f in data_files(old):
        files.append({"path": archive_path(f["path"], version), "size": f["size"],
                      "checksum": f["checksum"]})
    rec = {"version": version, "published": old["published"], "files": files}
    if dry_run:
        print(f"  dry run: would archive {len(files)} file(s) as version {version}")
        return rec
    from boto3.s3.transfer import TransferConfig
    s3, bucket, prefix = bucket_client()
    for f, a in zip(data_files(old), files):
        src = f"{prefix}/{f['path']}"
        dst = f"{prefix}/{a['path']}"
        have = head_size(s3, bucket, dst)
        if have == f["size"]:
            print(f"  archive present: {a['path']}")
            continue
        if have is not None:
            raise SystemExit(f"{a['path']} exists with {have} bytes, expected {f['size']}; "
                             "an archive is never replaced")
        live = head_size(s3, bucket, src)
        if live != f["size"]:
            raise SystemExit(f"{f['path']}: the bucket holds {live} bytes, the report "
                             f"{f['size']}; refusing to archive bytes the catalog did not record")
        s3.copy({"Bucket": bucket, "Key": src}, bucket, dst,
                Config=TransferConfig(multipart_chunksize=256 << 20, max_concurrency=8))
        print(f"  archived {f['path']} -> {a['path']}")
    return rec


def chiitiler_up(port: int) -> bool:
    try:
        urllib.request.urlopen(f"http://localhost:{port}/health", timeout=5).read()
        return True
    except (OSError, urllib.error.URLError):
        return False


def run(cmd: list, **kw) -> None:
    print("+ " + " ".join(map(str, cmd)), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def snapshot(cid: str) -> dict[Path, bytes | None]:
    """The files a product's sync rewrites, to restore on failure."""
    paths = [REPORTS / f"{cid}.json", UPSTREAM, CATALOG / "catalog.json", CATALOG / "README.md"]
    paths += [p for p in (CATALOG / cid).rglob("*") if p.is_file()]
    return {p: p.read_bytes() if p.exists() else None for p in paths}


def restore(snap: dict[Path, bytes | None], cid: str) -> None:
    for p in [p for p in (CATALOG / cid).rglob("*") if p.is_file()]:
        if p not in snap:
            p.unlink()
    for p, data in snap.items():
        if data is None:
            p.unlink(missing_ok=True)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)


def sync_product(pid: str, rec: dict, work: Path, dry_run: bool, port: int) -> None:
    spec = PRODUCTS[pid]
    cid = spec["collection"]
    downloads, build_work, publish = work / "downloads", work / "build", work / "publish"
    print(f"\n== {pid} ({cid}): {rec['version']}", flush=True)
    osapi.download(pid, downloads / pid, rec)
    probe_file = work / "probe.json"
    probe_file.write_text(json.dumps({pid: rec}, indent=1))
    run([sys.executable, ROOT / "tools" / "build_product.py", "--product", pid,
         "--downloads", downloads, "--work", build_work, "--out", publish,
         "--upstream", probe_file])
    new_path = REPORTS / f"{cid}.json"
    new = json.loads(new_path.read_text())
    old = SNAPSHOT_REPORTS.get(cid)
    archives = list(old.get("archives", [])) if old else []
    if old and old["version"] != new["version"]:
        if any(a["version"] == old["version"] for a in archives):
            raise SystemExit(f"{cid}: version {old['version']} is already archived")
        archives.append(archive(old, dry_run))
    elif old:
        print(f"  same OS version {new['version']} with a new file: the files are replaced "
              "and no archive is made")
    new["archives"] = archives
    new_path.write_text(json.dumps(new, indent=1, sort_keys=True, default=str) + "\n")

    if chiitiler_up(port) or cid == "terrain-50":
        # A render that fails its blank check, or a basemap error, keeps the
        # previous thumbnail; it never holds back a new release.
        got = subprocess.run([str(c) for c in (sys.executable, ROOT / "tools" / "thumbnail.py",
                                               "--data-dir", publish, "--port", port,
                                               "--only", cid)])
        if got.returncode != 0:
            print("  thumbnail not replaced: the previous image stays")
    else:
        print("  no chiitiler: the previous thumbnail stays")
    run([sys.executable, ROOT / "tools" / "make_catalog.py", "--data-dir", publish,
         "--only", cid])
    # Record the release before the gates, which hold each report to
    # upstream.json. A failure from here on restores both.
    state = json.loads(UPSTREAM.read_text())
    state[pid] = rec
    UPSTREAM.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    # The offline gates, before anything is written to the bucket: a new
    # category without a colour, a missing items.parquet or a rashid error
    # stops this product, not the published catalog.
    # The gates are offline: they get none of the job's AWS settings (the
    # credentials action exports AWS_REGION, which the publisher tests'
    # profile fixtures must not see).
    gate_env = {k: v for k, v in os.environ.items() if not k.startswith("AWS_")}
    run([sys.executable, ROOT / "tests" / "run_all.py"], env={**gate_env, "CI_LIGHT": "1"})
    if not dry_run:
        # The publish dir holds this product only: each product's files are
        # deleted once it is done, so the upload sends nothing else.
        run([sys.executable, ROOT / "tools" / "upload_data.py", "--confirm", "--force",
             "--data-dir", publish])
        run([sys.executable, ROOT / "tools" / "publish.py", "--confirm"])


def cleanup(work: Path, pid: str) -> None:
    """Free the product's disk before the next one, whether it published or failed."""
    cid = PRODUCTS[pid]["collection"]
    for d in (work / "downloads" / pid, work / "build" / pid, work / "publish" / cid,
              work / "publish" / ".staging" / cid):
        shutil.rmtree(d, ignore_errors=True)


SNAPSHOT_REPORTS: dict[str, dict] = {}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--probe-only", action="store_true")
    ap.add_argument("--work", type=Path)
    ap.add_argument("--product", action="append", choices=sorted(PRODUCTS),
                    help="rebuild these whatever the probe says (repeatable)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--port", type=int, default=int(os.environ.get("CHIITILER_PORT", 13654)))
    a = ap.parse_args()

    old = json.loads(UPSTREAM.read_text())
    new = osapi.probe()
    todo = a.product or changed_products(old, new)
    for pid in todo:
        o, n = old.get(pid, {}), new[pid]
        print(f"{pid}: {o.get('version')} -> {n['version']}"
              f" ({o.get('md5')} -> {n['md5']})")
    if a.probe_only:
        output(changed=" ".join(todo) if todo else "false")
        return 0
    if not todo:
        print("nothing changed upstream")
        output(changed="false")
        return 0
    if a.work is None:
        ap.error("--work is required to rebuild")
    work = a.work.resolve()
    for p in REPORTS.glob("*.json"):
        SNAPSHOT_REPORTS[p.stem] = json.loads(p.read_text())
    failed = []
    for pid in todo:
        cid = PRODUCTS[pid]["collection"]
        snap = snapshot(cid)
        try:
            sync_product(pid, new[pid], work, a.dry_run, a.port)
        except (Exception, SystemExit) as exc:  # noqa: BLE001 - one product's failure
            print(f"!! {pid} failed: {exc}; its files are restored", flush=True)
            restore(snap, cid)
            failed.append(pid)
            continue
        finally:
            cleanup(work, pid)
        output(changed="dry-run" if a.dry_run else "true")
    if failed:
        print("failed: " + " ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
