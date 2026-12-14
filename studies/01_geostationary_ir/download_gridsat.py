#!/usr/bin/env python3
"""Download real NOAA NCEI GridSat-B1 NetCDF files for MH370 7th Arc analysis.

Strict provenance: downloads only official NOAA NCEI GridSat-B1 v02r01 NetCDF
files, verifies HTTP 200 and Content-Length, and records a manifest with
SHA-256 checksums and exact byte sizes.
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path

BASE_URL = (
    "https://www.ncei.noaa.gov/data/"
    "geostationary-ir-channel-brightness-temperature-gridsat-b1/access/2014/"
)

# 17 required files:
# - Placebo control days: 2014-03-01 .. 2014-03-07 at 00:00 UTC and 03:00 UTC (14)
# - Pre-event: 2014-03-07 at 21:00 UTC (1)
# - Event day: 2014-03-08 at 00:00 UTC and 03:00 UTC (2)
REQUIRED_STAMPS: list[tuple[str, str]] = (
    [(f"2014.03.{d:02d}", h) for d in range(1, 8) for h in ("00", "03")]
    + [("2014.03.07", "21"), ("2014.03.08", "00"), ("2014.03.08", "03")]
)


def filename_for(date_dot: str, hour: str) -> str:
    return f"GRIDSAT-B1.{date_dot}.{hour}.v02r01.nc"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_one(date_dot: str, hour: str, data_dir: Path) -> dict:
    fname = filename_for(date_dot, hour)
    url = BASE_URL + fname
    dest = data_dir / fname
    tmp = data_dir / (fname + ".part")

    # HEAD to verify HTTP 200 and expected size
    req_head = urllib.request.Request(url, method="HEAD")
    with urllib.request.urlopen(req_head, timeout=60) as resp:
        status = resp.status
        expected_len = int(resp.headers.get("Content-Length", "0"))
    if status != 200 or expected_len <= 0:
        raise RuntimeError(f"HEAD failed for {url}: HTTP {status}, len={expected_len}")

    if dest.exists() and dest.stat().st_size == expected_len:
        return {
            "filename": fname,
            "url": url,
            "http_status": status,
            "bytes": expected_len,
            "sha256": sha256_file(dest),
            "cached": True,
        }

    with urllib.request.urlopen(url, timeout=180) as resp:
        if resp.status != 200:
            raise RuntimeError(f"GET failed for {url}: HTTP {resp.status}")
        with tmp.open("wb") as out:
            while True:
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)

    actual_len = tmp.stat().st_size
    if actual_len != expected_len:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(
            f"Size mismatch for {fname}: got {actual_len}, expected {expected_len}"
        )

    os.replace(tmp, dest)
    return {
        "filename": fname,
        "url": url,
        "http_status": 200,
        "bytes": actual_len,
        "sha256": sha256_file(dest),
        "cached": False,
    }


def main() -> int:
    root = Path(__file__).resolve().parent
    data_dir = root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = {
            ex.submit(download_one, d, h, data_dir): (d, h)
            for d, h in REQUIRED_STAMPS
        }
        for fut in concurrent.futures.as_completed(futs):
            rec = fut.result()
            results.append(rec)
            print(
                f"[OK] {rec['filename']} ({rec['bytes']:,} bytes, "
                f"cached={rec['cached']})",
                flush=True,
            )

    results.sort(key=lambda r: r["filename"])
    manifest_path = data_dir / "manifest.json"
    manifest_path.write_text(json.dumps(results, indent=2) + "\n")
    total_mb = sum(r["bytes"] for r in results) / (1024 * 1024)
    print(f"Downloaded/verified {len(results)} files ({total_mb:.1f} MB) -> {manifest_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
