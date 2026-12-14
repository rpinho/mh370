"""Download real 2014-03-07/08 NCEP/NCAR Reanalysis 1 upper-air wind & temperature fields.

Source: NOAA Physical Sciences Laboratory (PSL) THREDDS OPeNDAP server
  https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/pressure/
Variables: uwnd.2014.nc (m/s), vwnd.2014.nc (m/s), air.2014.nc (K)
Domain:
  - Time: 2014-03-07 12:00 UTC to 2014-03-08 12:00 UTC (6-hourly, indices 262..266)
  - Pressure levels: 400, 300, 250, 200, 150 hPa (indices 6..10)
  - Latitude: 15.0 N to -50.0 S (2.5 deg grid, indices 30..56)
  - Longitude: 70.0 E to 125.0 E (2.5 deg grid, indices 28..50)
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import requests

BASE_URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/pressure"

# Slice indices verified against uwnd.2014.nc DDS/ASCII coordinate vectors
TIME_SLICE = (262, 266)   # 5 steps: 2014-03-07 12Z, 18Z; 2014-03-08 00Z, 06Z, 12Z
LEVEL_SLICE = (6, 10)     # 5 levels: 400, 300, 250, 200, 150 hPa
LAT_SLICE = (30, 56)      # 27 lats: 15.0 down to -50.0
LON_SLICE = (28, 50)      # 23 lons: 70.0 up to 125.0


def parse_opendap_ascii_grid(
    text: str, var_name: str, shape: Tuple[int, int, int, int]
) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    """Parse OPeNDAP .ascii response for a 4D Grid variable."""
    nt, nl, nlat, nlon = shape
    data = np.full(shape, np.nan, dtype=np.float64)
    coords: Dict[str, np.ndarray] = {}

    lines = text.splitlines()
    # Find separator line "---------------------------------------------"
    sep_idx = None
    for i, line in enumerate(lines):
        if line.startswith("-----"):
            sep_idx = i
            break
    if sep_idx is None:
        raise ValueError(f"Could not find OPeNDAP ASCII separator for {var_name}")

    i = sep_idx + 1
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith(f"{var_name}.{var_name}["):
            # Followed by lines like: [0][0][0], val0, val1, ...
            i += 1
            while i < len(lines) and lines[i].strip().startswith("["):
                parts = lines[i].strip().split(",")
                idx_str = parts[0].strip()
                # Parse [t][l][la]
                idxs = [int(x) for x in idx_str.strip("[]").split("][")]
                vals = [float(x.strip()) for x in parts[1:]]
                data[idxs[0], idxs[1], idxs[2], :] = vals
                i += 1
            continue
        for cname in ("time", "level", "lat", "lon"):
            if line.startswith(f"{var_name}.{cname}[") or line.startswith(f"{cname}["):
                i += 1
                vals = [float(x.strip()) for x in lines[i].strip().split(",")]
                coords[cname] = np.array(vals, dtype=np.float64)
                i += 1
                break
        else:
            i += 1

    if np.isnan(data).any():
        raise ValueError(f"NaN values remaining in parsed {var_name}: {np.isnan(data).sum()}")
    return data, coords


def fetch_variable(var_name: str) -> Tuple[np.ndarray, Dict[str, np.ndarray], str, str]:
    t0, t1 = TIME_SLICE
    l0, l1 = LEVEL_SLICE
    la0, la1 = LAT_SLICE
    lo0, lo1 = LON_SLICE
    query = f"{var_name}[{t0}:1:{t1}][{l0}:1:{l1}][{la0}:1:{la1}][{lo0}:1:{lo1}]"
    url = f"{BASE_URL}/{var_name}.2014.nc.ascii?{query}"
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    raw_bytes = resp.content
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    shape = (t1 - t0 + 1, l1 - l0 + 1, la1 - la0 + 1, lo1 - lo0 + 1)
    arr, coords = parse_opendap_ascii_grid(resp.text, var_name, shape)
    return arr, coords, url, sha256


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)

    arrays: Dict[str, np.ndarray] = {}
    provenance: Dict[str, object] = {
        "source": "NOAA PSL NCEP/NCAR Reanalysis 1 (4xDaily Pressure Levels)",
        "fetched_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "variables": {},
    }
    coords_ref: Dict[str, np.ndarray] | None = None

    for var in ("uwnd", "vwnd", "air"):
        print(f"Fetching {var}.2014.nc from NOAA PSL OPeNDAP...")
        arr, coords, url, sha256 = fetch_variable(var)
        arrays[var] = arr
        provenance["variables"][var] = {
            "url": url,
            "sha256": sha256,
            "shape": list(arr.shape),
            "min": float(arr.min()),
            "max": float(arr.max()),
            "mean": float(arr.mean()),
        }
        if coords_ref is None:
            coords_ref = coords
        else:
            for k in ("time", "level", "lat", "lon"):
                np.testing.assert_allclose(coords_ref[k], coords[k])

    assert coords_ref is not None
    # Convert NCEP time (hours since 1800-01-01 00:00:00 UTC) to UTC ISO & seconds since 2014-03-07 00:00Z
    epoch_1800 = dt.datetime(1800, 1, 1, tzinfo=dt.timezone.utc)
    ref_20140307 = dt.datetime(2014, 3, 7, 0, 0, 0, tzinfo=dt.timezone.utc)
    iso_times = []
    t_sec_20140307 = []
    for hr in coords_ref["time"]:
        ts = epoch_1800 + dt.timedelta(hours=float(hr))
        iso_times.append(ts.isoformat())
        t_sec_20140307.append((ts - ref_20140307).total_seconds())

    t_sec = np.array(t_sec_20140307, dtype=np.float64)
    level_hpa = coords_ref["level"]
    lat = coords_ref["lat"]
    lon = coords_ref["lon"]

    # Ensure strictly ascending axes for RegularGridInterpolator
    # level_hpa is [400, 300, 250, 200, 150] -> reverse to [150, 200, 250, 300, 400]
    if level_hpa[0] > level_hpa[-1]:
        level_hpa = level_hpa[::-1].copy()
        for var in ("uwnd", "vwnd", "air"):
            arrays[var] = arrays[var][:, ::-1, :, :].copy()
    # lat is [15, ..., -50] -> reverse to [-50, ..., 15]
    if lat[0] > lat[-1]:
        lat = lat[::-1].copy()
        for var in ("uwnd", "vwnd", "air"):
            arrays[var] = arrays[var][:, :, ::-1, :].copy()

    npz_path = out_dir / "ncep_20140307_08.npz"
    np.savez_compressed(
        npz_path,
        t_sec=t_sec,
        level_hpa=level_hpa,
        lat=lat,
        lon=lon,
        uwnd=arrays["uwnd"],
        vwnd=arrays["vwnd"],
        air=arrays["air"],
    )

    provenance["timestamps_utc"] = iso_times
    provenance["t_sec_from_2014_03_07_00Z"] = t_sec.tolist()
    provenance["levels_hpa"] = level_hpa.tolist()
    provenance["lat_range"] = [float(lat[0]), float(lat[-1])]
    provenance["lon_range"] = [float(lon[0]), float(lon[-1])]
    provenance["npz_sha256"] = hashlib.sha256(npz_path.read_bytes()).hexdigest()

    prov_path = out_dir / "provenance.json"
    prov_path.write_text(json.dumps(provenance, indent=2) + "\n")

    print("Saved:", npz_path)
    print("Timestamps:", iso_times)
    print("Levels (hPa):", level_hpa)
    print("Lat range:", lat[0], "to", lat[-1])
    print("Lon range:", lon[0], "to", lon[-1])
    # Quick physical sanity check at 2014-03-08 00Z (index 2), 250 hPa (index 2)
    i_t = 2  # 2014-03-08 00Z
    i_p = int(np.argmin(np.abs(level_hpa - 250.0)))
    i_lon = int(np.argmin(np.abs(lon - 90.0)))
    print("\nReal NCEP 2014-03-08 00:00Z @ 250 hPa, lon=90E:")
    for test_lat in [5.0, -5.0, -15.0, -25.0, -30.0, -32.5, -35.0, -37.5, -40.0]:
        i_la = int(np.argmin(np.abs(lat - test_lat)))
        u = arrays["uwnd"][i_t, i_p, i_la, i_lon]
        v = arrays["vwnd"][i_t, i_p, i_la, i_lon]
        T = arrays["air"][i_t, i_p, i_la, i_lon]
        # ISA temp at 250 hPa (~34,000 ft = 10,363 m): 288.15 - 6.5*10.363 = 220.79 K
        disa = T - 220.79
        print(f"  lat={lat[i_la]:6.1f}: u={u:+6.1f} m/s ({u*1.94384:+6.1f} kt), v={v:+6.1f} m/s ({v*1.94384:+6.1f} kt), T={T:5.1f} K (dISA={disa:+5.1f} C)")


if __name__ == "__main__":
    main()
