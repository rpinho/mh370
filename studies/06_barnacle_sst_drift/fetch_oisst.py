"""Download real NOAA OISST v2.1 monthly and daily SST grids for the Indian Ocean (2014-03 to 2015-07)."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import xarray as xr

OUT_DIR = Path(__file__).resolve().parent / "data"
MONTHLY_URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/sst.mon.mean.nc"
DAILY_2014_URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/sst.day.mean.2014.nc"
DAILY_2015_URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/sst.day.mean.2015.nc"

LAT_MIN, LAT_MAX = -45.0, -10.0
LON_MIN, LON_MAX = 40.0, 115.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download_oisst() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    mon_path = OUT_DIR / "oisst_v21_io_monthly_201403_201507.nc"
    day_path = OUT_DIR / "oisst_v21_io_daily_201403_201507.nc"
    prov_path = OUT_DIR / "oisst_provenance.json"

    if not mon_path.exists():
        print(f"Downloading monthly NOAA OISST v2.1 from {MONTHLY_URL} ...")
        ds_mon = xr.open_dataset(MONTHLY_URL)
        sub_mon = ds_mon["sst"].sel(
            time=slice("2014-03-01", "2015-07-31"),
            lat=slice(LAT_MIN, LAT_MAX),
            lon=slice(LON_MIN, LON_MAX),
        ).load()
        sub_mon.to_dataset(name="sst").to_netcdf(mon_path)
        ds_mon.close()
        print(f"Saved {mon_path} ({mon_path.stat().st_size / 1e6:.2f} MB), shape={sub_mon.shape}")

    if not day_path.exists():
        print(f"Downloading daily NOAA OISST v2.1 (2014 & 2015) ...")
        ds14 = xr.open_dataset(DAILY_2014_URL)
        s14 = ds14["sst"].sel(
            time=slice("2014-03-01", "2014-12-31"),
            lat=slice(LAT_MIN, LAT_MAX),
            lon=slice(LON_MIN, LON_MAX),
        ).load()
        ds14.close()

        ds15 = xr.open_dataset(DAILY_2015_URL)
        s15 = ds15["sst"].sel(
            time=slice("2015-01-01", "2015-07-31"),
            lat=slice(LAT_MIN, LAT_MAX),
            lon=slice(LON_MIN, LON_MAX),
        ).load()
        ds15.close()

        sub_day = xr.concat([s14, s15], dim="time")
        sub_day.to_dataset(name="sst").to_netcdf(day_path)
        print(f"Saved {day_path} ({day_path.stat().st_size / 1e6:.2f} MB), shape={sub_day.shape}")

    prov = {
        "downloaded_utc": datetime.now(timezone.utc).isoformat(),
        "source": "NOAA/NCEI 1/4 Degree Daily/Monthly Optimum Interpolation Sea Surface Temperature (OISST) v2.1 via NOAA PSL THREDDS",
        "urls": {
            "monthly": MONTHLY_URL,
            "daily_2014": DAILY_2014_URL,
            "daily_2015": DAILY_2015_URL,
        },
        "domain": {
            "lat_range": [LAT_MIN, LAT_MAX],
            "lon_range": [LON_MIN, LON_MAX],
            "time_range": ["2014-03-01", "2015-07-31"],
        },
        "files": {
            mon_path.name: {
                "size_bytes": mon_path.stat().st_size,
                "sha256": sha256_file(mon_path),
            },
            day_path.name: {
                "size_bytes": day_path.stat().st_size,
                "sha256": sha256_file(day_path),
            },
        },
    }
    prov_path.write_text(json.dumps(prov, indent=2))
    print(f"Wrote provenance to {prov_path}")
    return prov


if __name__ == "__main__":
    download_oisst()
