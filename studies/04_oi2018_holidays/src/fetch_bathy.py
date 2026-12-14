"""Fetch high-resolution GMRT bathymetry tiles along the 7th Arc (25S to 39.5S, +/-40 NM)."""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import rasterio
import requests

DOC_KML = Path("<LOCAL_DATA_DIR>")
EXISTING_BATHY_DIR = Path("<LOCAL_DATA_DIR>")
OUT_DIR = Path("data/bathy")

# 15 contiguous latitude bands covering 25S to 39.5S (using 39-39.5 or 39-40)
SECTORS: List[Tuple[str, float, float]] = [
    ("S25_26", -26.0, -25.0),
    ("S26_27", -27.0, -26.0),
    ("S27_28", -28.0, -27.0),
    ("S28_29", -29.0, -28.0),
    ("S29_30", -30.0, -29.0),
    ("S30_31", -31.0, -30.0),
    ("S31_32", -32.0, -31.0),
    ("S32_33", -33.0, -32.0),
    ("S33_34", -34.0, -33.0),
    ("S34_35", -35.0, -34.0),
    ("S35_36", -36.0, -35.0),
    ("S36_37", -37.0, -36.0),
    ("S37_38", -38.0, -37.0),
    ("S38_39", -39.0, -38.0),
    ("S39_40", -40.0, -39.0),
]


def load_arc7_curve(kml_path: Path = DOC_KML) -> Tuple[np.ndarray, np.ndarray]:
    ns = {"k": "http://www.opengis.net/kml/2.2"}
    root = ET.parse(kml_path).getroot()
    pts = []
    for pm in root.findall(".//k:Placemark", ns):
        if pm.findtext("k:name", "", ns) == "Arc 7 at 20000ft":
            ls = pm.find(".//k:LineString/k:coordinates", ns)
            if ls is not None and ls.text:
                for tok in ls.text.strip().split():
                    parts = tok.split(",")
                    pts.append((float(parts[0]), float(parts[1])))
                break
    arr = np.array(pts, dtype=np.float64)
    mask = (arr[:, 1] >= -42.0) & (arr[:, 1] <= -20.0) & (arr[:, 0] > 70.0)
    seg = arr[mask]
    order = np.argsort(seg[:, 1])
    return seg[order, 1], seg[order, 0]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def needed_lon_bounds(lat_s: float, lat_n: float, arc_lat: np.ndarray, arc_lon: np.ndarray) -> Tuple[float, float]:
    lats = np.linspace(lat_s, lat_n, 21)
    lons = np.interp(lats, arc_lat, arc_lon)
    # 40 NM = 74.08 km; add safety margin for arc tilt -> 1.25 deg lon at 25S, 1.50 deg at 39S
    cos_lat = math.cos(math.radians(min(abs(lat_s), abs(lat_n))))
    half_dlon = max(1.15, (74.08 / (111.32 * cos_lat)) * 1.45)
    west = round(float(lons.min() - half_dlon), 3)
    east = round(float(lons.max() + half_dlon), 3)
    return west, east


def fetch_sector(name: str, lat_s: float, lat_n: float, west: float, east: float) -> Dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / f"bathy_{name}.tif"

    # Check if existing tile already covers needed bounds
    existing = EXISTING_BATHY_DIR / f"bathy_{name}.tif"
    if not dest.exists() and existing.exists():
        with rasterio.open(existing) as ds:
            b = ds.bounds
            # Check if existing covers at least +/- 1.0 deg around arc
            if b.left <= west + 0.45 and b.right >= east - 0.45:
                shutil.copy2(existing, dest)

    if dest.exists() and dest.stat().st_size > 100_000:
        with rasterio.open(dest) as ds:
            return {
                "sector": name,
                "path": str(dest),
                "bytes": dest.stat().st_size,
                "sha256": sha256_file(dest),
                "shape": list(ds.shape),
                "bounds": [ds.bounds.left, ds.bounds.bottom, ds.bounds.right, ds.bounds.top],
                "res_deg": [ds.res[0], ds.res[1]],
                "source": "cached_or_existing_gmrt_med",
            }

    url = (
        f"https://www.gmrt.org/services/GridServer?"
        f"west={west}&east={east}&south={lat_s}&north={lat_n}"
        f"&format=geotiff&resolution=med&layer=topo"
    )
    resp = requests.get(url, timeout=180, stream=True)
    resp.raise_for_status()
    with dest.open("wb") as f:
        for chunk in resp.iter_content(chunk_size=1 << 18):
            if chunk:
                f.write(chunk)
    with rasterio.open(dest) as ds:
        return {
            "sector": name,
            "url": url,
            "path": str(dest),
            "bytes": dest.stat().st_size,
            "sha256": sha256_file(dest),
            "shape": list(ds.shape),
            "bounds": [ds.bounds.left, ds.bounds.bottom, ds.bounds.right, ds.bounds.top],
            "res_deg": [ds.res[0], ds.res[1]],
            "source": "gmrt_gridserver_med_fresh",
        }


def main() -> None:
    arc_lat, arc_lon = load_arc7_curve()
    tasks = []
    for name, lat_s, lat_n in SECTORS:
        west, east = needed_lon_bounds(lat_s, lat_n, arc_lat, arc_lon)
        tasks.append((name, lat_s, lat_n, west, east))

    results = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(fetch_sector, *t): t[0] for t in tasks}
        for fut in as_completed(futs):
            name = futs[fut]
            info = fut.result()
            results[name] = info
            print(f"OK {name}: shape={info['shape']} bounds={[round(x,2) for x in info['bounds']]} ({info['source']})")

    prov = OUT_DIR / "bathy_provenance.json"
    prov.write_text(json.dumps(dict(sorted(results.items())), indent=2) + "\n")
    print(f"Wrote {prov}")


if __name__ == "__main__":
    main()
