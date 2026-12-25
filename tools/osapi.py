"""Small client for the OS Downloads API (https://api.os.uk/downloads/v1).

The open products need no key. Each product record carries a `version`
(for example "2026-10") and its downloads list carries `size` and `md5` per
file, so a probe costs one request per product and a download can be
verified byte for byte.

Usage:
    python3 tools/osapi.py probe                 # print version per product
    python3 tools/osapi.py download --dest DIR [--product ID ...]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from email.utils import parsedate_to_datetime
from pathlib import Path

API = "https://api.os.uk/downloads/v1/products"
UA = "portolan-os-opendata-mirror/1.0 (+https://github.com/portolan-mirrors/os-opendata)"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from products import PRODUCTS  # noqa: E402


def _get(url: str, attempts: int = 4) -> bytes:
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:  # noqa: BLE001 - retried, then re-raised
            if i == attempts - 1:
                raise
            time.sleep(2 ** (i + 1))
    raise AssertionError("unreachable")


def product(pid: str) -> dict:
    return json.loads(_get(f"{API}/{pid}"))


def downloads(pid: str) -> list[dict]:
    return json.loads(_get(f"{API}/{pid}/downloads"))


def pick_download(pid: str, listing: list[dict] | None = None) -> dict:
    """The GB-wide file in the format this mirror converts from."""
    spec = PRODUCTS[pid]
    listing = listing if listing is not None else downloads(pid)
    hits = [d for d in listing if d["area"] == "GB" and d["format"] == spec["source_format"]]
    if len(hits) != 1:
        raise SystemExit(f"{pid}: expected one GB {spec['source_format']} download, found {len(hits)}")
    return hits[0]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # noqa: D102 - stop at the 307
        return None


def blob_info(url: str) -> dict:
    """Resolve the API redirect and read the file's Last-Modified from the store.

    A GET on the API URL answers 307 with a short-lived signed Azure blob URL
    (a HEAD on the API URL answers 200 with no redirect, so it cannot be used).
    The blob's Last-Modified is the time OS published this file on the
    download service.
    """
    opener = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        opener.open(req, timeout=60).close()
        raise SystemExit(f"{url}: expected a redirect to the file store")
    except urllib.error.HTTPError as e:
        if e.code not in (301, 302, 303, 307, 308):
            raise
        location = e.headers["Location"]
    head = urllib.request.Request(location, method="HEAD", headers={"User-Agent": UA})
    with urllib.request.urlopen(head, timeout=60) as r:
        lm = r.headers.get("Last-Modified")
        return {
            "published": parsedate_to_datetime(lm).strftime("%Y-%m-%dT%H:%M:%SZ") if lm else None,
            "size": int(r.headers.get("Content-Length", 0)),
        }


def probe(pids: list[str] | None = None) -> dict:
    """One record per product: version, the source file's name, size, md5 and date."""
    out = {}
    for pid in pids or list(PRODUCTS):
        meta = product(pid)
        dl = pick_download(pid)
        info = blob_info(dl["url"])
        out[pid] = {
            "version": meta["version"],
            "file": dl["fileName"],
            "size": dl["size"],
            "md5": dl["md5"],
            "url": dl["url"],
            "published": info["published"],
        }
        extra = PRODUCTS[pid].get("extra_download")
        if extra:
            listing = downloads(pid)
            hit = [d for d in listing if d["area"] == "GB" and d["format"] == extra]
            if len(hit) != 1:
                raise SystemExit(f"{pid}: expected one GB {extra} download")
            out[pid]["extra"] = {k: hit[0][k] for k in ("fileName", "size", "md5", "url")}
    return out


def fetch(url: str, dest: Path, size: int, md5: str) -> Path:
    """Download to dest and verify size and md5. Skips a verified existing file."""
    if dest.exists() and dest.stat().st_size == size and _md5(dest) == md5:
        return dest
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    h = hashlib.md5()
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        while chunk := r.read(8 << 20):
            f.write(chunk)
            h.update(chunk)
    if tmp.stat().st_size != size or h.hexdigest() != md5:
        tmp.unlink()
        raise SystemExit(f"{dest.name}: size or md5 does not match the API listing")
    os.replace(tmp, dest)
    return dest


def _md5(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        while chunk := f.read(8 << 20):
            h.update(chunk)
    return h.hexdigest()


def download(pid: str, dest_dir: Path, rec: dict | None = None) -> dict:
    rec = rec or probe([pid])[pid]
    dest_dir.mkdir(parents=True, exist_ok=True)
    paths = {"main": fetch(rec["url"], dest_dir / rec["file"], rec["size"], rec["md5"])}
    if "extra" in rec:
        e = rec["extra"]
        paths["extra"] = fetch(e["url"], dest_dir / e["fileName"], e["size"], e["md5"])
    return paths


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("probe")
    d = sub.add_parser("download")
    d.add_argument("--dest", type=Path, required=True)
    d.add_argument("--product", action="append")
    a = ap.parse_args()
    if a.cmd == "probe":
        print(json.dumps(probe(), indent=1))
        return 0
    for pid in a.product or list(PRODUCTS):
        paths = download(pid, a.dest / pid)
        print(pid, {k: str(v) for k, v in paths.items()}, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
