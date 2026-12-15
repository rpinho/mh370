#!/usr/bin/env python3
"""Download real NASA MODIS Terra & Aqua 250 m imagery via NASA Worldview Snapshot API
and audit March 8-10, 2014 MODIS / VIIRS / MISR granules along the MH370 7th Arc.

Zero synthetic imagery is generated or used anywhere in this pipeline.
No social-media posts about MH370 until the owner's go-ahead.
"""

from __future__ import annotations

import concurrent.futures
import csv
import json
import math
from pathlib import Path
from typing import Any

import requests

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "wvs_250m"
AUDIT_CSV = (
    BASE_DIR.parent
    / "07_satellite_catalog_audit"
    / "catalog_modis_viirs_7th_arc.csv"
)

# Study bounding box covering 33.5S - 38.5S along the 7th Arc plus >=120 km E/W buffer
# 7th Arc is ~94.75E at 33.5S and ~88.00E at 38.5S
BBOX_LAT_MIN = -38.5
BBOX_LAT_MAX = -33.5
BBOX_LON_MIN = 86.5
BBOX_LON_MAX = 96.5

# Native ~250 m resolution: 0.0025 deg/px -> 278 m N-S x 225 m E-W at 36S (0.0625 km^2/px)
IMG_WIDTH = 4000
IMG_HEIGHT = 2000

DATES_PLACEBO = ["2014-03-05", "2014-03-06", "2014-03-07"]
DATES_EVENT = ["2014-03-08", "2014-03-09", "2014-03-10"]
ALL_DATES = DATES_PLACEBO + DATES_EVENT

LAYERS = [
    ("terra", "truecolor", "MODIS_Terra_CorrectedReflectance_TrueColor"),
    ("terra", "bands721", "MODIS_Terra_CorrectedReflectance_Bands721"),
    ("aqua", "truecolor", "MODIS_Aqua_CorrectedReflectance_TrueColor"),
    ("aqua", "bands721", "MODIS_Aqua_CorrectedReflectance_Bands721"),
]

WVS_URL = "https://wvs.earthdata.nasa.gov/api/v1/snapshot"
CMR_URL = "https://cmr.earthdata.nasa.gov/search/granules.json"

# Inmarsat-3F1 7th Arc parameters from 07_satellite_catalog_audit/results.json
SUBSAT_LAT_DEG = -1.64
SUBSAT_LON_DEG = 64.51
ARC_ANGLE_DEG = 42.68
EARTH_RADIUS_KM = 6371.0088


def haversine_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Central angle in degrees between two lat/lon points."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(a))))


def dist_to_7th_arc_km(lat: float, lon: float) -> float:
    """Signed great-circle distance (km) from the Inmarsat-3F1 7th Arc."""
    ang = haversine_deg(SUBSAT_LAT_DEG, SUBSAT_LON_DEG, lat, lon)
    return math.radians(ang - ARC_ANGLE_DEG) * EARTH_RADIUS_KM


def download_one(date_str: str, sat: str, prod: str, layer: str) -> dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DATA_DIR / f"{date_str}_{sat}_{prod}.png"
    if out_path.exists() and out_path.stat().st_size > 100_000:
        return {
            "date": date_str,
            "satellite": sat,
            "product": prod,
            "layer": layer,
            "path": str(out_path),
            "bytes": out_path.stat().st_size,
            "cached": True,
        }

    params = {
        "REQUEST": "GetSnapshot",
        "TIME": date_str,
        "BBOX": f"{BBOX_LAT_MIN},{BBOX_LON_MIN},{BBOX_LAT_MAX},{BBOX_LON_MAX}",
        "CRS": "EPSG:4326",
        "LAYERS": layer,
        "FORMAT": "image/png",
        "WIDTH": IMG_WIDTH,
        "HEIGHT": IMG_HEIGHT,
    }
    resp = requests.get(WVS_URL, params=params, timeout=120)
    resp.raise_for_status()
    if "image/png" not in resp.headers.get("content-type", ""):
        raise RuntimeError(f"Unexpected content-type for {date_str} {layer}: {resp.headers.get('content-type')}")
    out_path.write_bytes(resp.content)
    return {
        "date": date_str,
        "satellite": sat,
        "product": prod,
        "layer": layer,
        "path": str(out_path),
        "bytes": len(resp.content),
        "cached": False,
    }


def parse_polygon_str(poly_str: str) -> list[tuple[float, float]]:
    vals = [float(x) for x in poly_str.split()]
    return [(vals[i], vals[i + 1]) for i in range(0, len(vals) - 1, 2)]


def audit_misr_mar8_10() -> list[dict[str, Any]]:
    """Query NASA CMR for MI1B2T (MISR 275 m) orbits on March 8-10, 2014 intersecting 31S-39S."""
    resp = requests.get(
        CMR_URL,
        params={
            "short_name": "MI1B2T",
            "temporal": "2014-03-08T00:00:00Z,2014-03-10T23:59:59Z",
            "bounding_box": "84,-40,106,-30",
            "page_size": 200,
        },
        timeout=30,
    )
    resp.raise_for_status()
    entries = resp.json().get("feed", {}).get("entry", [])
    orbits: dict[tuple[str, str, str], dict[str, Any]] = {}
    for e in entries:
        title = e.get("title", "")
        parts = title.split("_")
        if len(parts) < 8:
            continue
        date_str = e.get("time_start", "")[:10]
        path_id, orbit_id, camera = parts[5], parts[6], parts[7]
        key = (date_str, path_id, orbit_id)
        if key not in orbits:
            # Find polygon points inside [-40, -30] lat and check min distance to 7th Arc
            min_arc_km = None
            lat_lon_in_band = []
            for poly_group in e.get("polygons", []):
                for poly_str in poly_group:
                    pts = parse_polygon_str(poly_str)
                    for lat, lon in pts:
                        if -40.0 <= lat <= -30.0:
                            lat_lon_in_band.append((round(lat, 2), round(lon, 2)))
                            d = abs(dist_to_7th_arc_km(lat, lon))
                            if min_arc_km is None or d < min_arc_km:
                                min_arc_km = d
            data_links = [
                l.get("href")
                for l in e.get("links", [])
                if l.get("rel", "").endswith("/data#")
            ]
            orbits[key] = {
                "date": date_str,
                "path": path_id,
                "orbit": orbit_id,
                "time_start_utc": e.get("time_start"),
                "time_end_utc": e.get("time_end"),
                "cameras": sorted({camera}),
                "granule_count": 1,
                "sample_granule": title,
                "sample_url": data_links[0] if data_links else None,
                "polygon_pts_30s_40s": lat_lon_in_band[:8],
                "approx_min_dist_to_7th_arc_km": round(min_arc_km, 1) if min_arc_km is not None else None,
            }
        else:
            orbits[key]["granule_count"] += 1
            cams = set(orbits[key]["cameras"])
            cams.add(camera)
            orbits[key]["cameras"] = sorted(cams)
    return [orbits[k] for k in sorted(orbits.keys())]


def load_modis_mar8_10_catalog() -> list[dict[str, Any]]:
    """Extract March 8-10, 2014 Day MODIS 250 m granules intersecting 31S-39S from Wave 1 audit CSV."""
    rows = []
    with AUDIT_CSV.open() as f:
        reader = csv.DictReader(f)
        for r in reader:
            if r["date"] not in DATES_EVENT:
                continue
            if r["day_night"] != "Day":
                continue
            if r["short_name"] not in ("MOD02QKM", "MYD02QKM"):
                continue
            # Check lat range overlap with [-39, -31]
            lat_range = json.loads(r["covered_arc_lat_range"])
            if lat_range[1] < -39.0 or lat_range[0] > -31.0:
                continue
            rows.append(
                {
                    "date": r["date"],
                    "short_name": r["short_name"],
                    "sensor": r["sensor"],
                    "start_utc": r["start_utc"],
                    "end_utc": r["end_utc"],
                    "covered_arc_lat_range": lat_range,
                    "cloud_cover_pct": float(r["cloud_cover_pct"]),
                    "clear_pct": float(r["clear_pct"]),
                    "filename": r["filename"],
                    "download_url": r["download_url"],
                }
            )
    return rows


def main() -> None:
    print("1. Auditing March 8-10 MODIS 250 m & MISR 275 m granules...")
    modis_granules = load_modis_mar8_10_catalog()
    misr_orbits = audit_misr_mar8_10()
    print(f"   MODIS Day granules intersecting 31S-39S (Mar 8-10): {len(modis_granules)}")
    print(f"   MISR MI1B2T orbits intersecting bbox (Mar 8-10): {len(misr_orbits)}")

    print("2. Downloading 24 real NASA MODIS 250 m PNGs via Worldview Snapshot API...")
    tasks = [(d, sat, prod, layer) for d in ALL_DATES for (sat, prod, layer) in LAYERS]
    downloads = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(download_one, *t) for t in tasks]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            downloads.append(res)
            status = "CACHED" if res["cached"] else "DOWNLOADED"
            print(f"   [{status}] {res['date']} {res['satellite']:5s} {res['product']:9s} ({res['bytes']/1e6:.2f} MB)")

    downloads.sort(key=lambda x: (x["date"], x["satellite"], x["product"]))
    manifest = {
        "bbox_lat_lon": [BBOX_LAT_MIN, BBOX_LON_MIN, BBOX_LAT_MAX, BBOX_LON_MAX],
        "image_width_px": IMG_WIDTH,
        "image_height_px": IMG_HEIGHT,
        "deg_per_px": (BBOX_LON_MAX - BBOX_LON_MIN) / IMG_WIDTH,
        "endpoint_access_audit": {
            "nasa_wvs_modis_terra_aqua_250m": "HTTP 200 (zero-auth, real NASA GIBS CorrectedReflectance TrueColor & Bands721, continuous 2000/2002-present)",
            "nasa_gibs_viirs_snpp_truecolor": "Unavailable for 2014-03 (GIBS best layer rolling window only)",
            "nasa_gibs_misr_rgb": "Unavailable for 2014-03 (GIBS MISR archive starts 2020-04-09)",
            "nasa_laads_mod02qkm_hdf": "HTTP 401 (requires NASA Earthdata Login OAuth)",
            "nasa_asdc_mi1b2t_hdf": "HTTP 401 (requires NASA Earthdata Login OAuth)",
        },
        "modis_mar8_10_granules_31s_39s": modis_granules,
        "misr_mar8_10_orbits": misr_orbits,
        "downloaded_files": downloads,
    }
    manifest_path = BASE_DIR / "data" / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2))
    print(f"3. Saved manifest to {manifest_path}")


if __name__ == "__main__":
    main()
