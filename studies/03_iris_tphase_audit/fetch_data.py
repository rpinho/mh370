#!/usr/bin/env python3
"""Download real IRIS/EarthScope FDSN waveforms, StationXML responses, and USGS ComCat catalog
for the MH370 2014-03-08 00:00-01:30 UTC audit (plus 30-min pre-impact baseline 23:30-00:00 UTC).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
import requests
from obspy import UTCDateTime
from obspy.clients.fdsn import Client

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

START_TIME = UTCDateTime("2014-03-07T23:30:00")
END_TIME = UTCDateTime("2014-03-08T01:30:00")

# Curated Western Australia + Indian Ocean island broadband stations
# (network, station, location, channel, region_label)
TARGET_STATIONS = [
    ("IU", "NWAO", "00", "BHZ", "WA-SW (Narrogin Borehole)"),
    ("IU", "NWAO", "10", "BHZ", "WA-SW (Narrogin Surface)"),
    ("AU", "RKGY", "", "HHZ", "WA-SW (Rocky Gully / Cape Leeuwin)"),
    ("AU", "MUN", "", "BHZ", "WA-SW (Mundaring)"),
    ("AU", "BLDU", "", "BHZ", "WA-SW (Ballidu)"),
    ("AU", "MORW", "", "BHZ", "WA-W (Morawa)"),
    ("AU", "MEEK", "", "BHZ", "WA-W (Meekatharra)"),
    ("AU", "GIRL", "", "BHZ", "WA-NW (Giralia / NW Cape)"),
    ("IU", "MBWA", "00", "BHZ", "WA-NW (Marble Bar Borehole)"),
    ("II", "COCO", "10", "BHZ", "IO-North (Cocos/Keeling Is.)"),
    ("II", "DGAR", "10", "BHZ", "IO-NW (Diego Garcia)"),
    ("G", "PAF", "00", "BHZ", "IO-SW (Kerguelen Is.)"),
    ("G", "CRZF", "10", "BHZ", "IO-WSW (Crozet Is.)"),
    ("G", "RER", "00", "BHZ", "IO-WNW (La Reunion)"),
    ("G", "RODM", "00", "BHZ", "IO-WNW (Rodrigues Is.)"),
]


def fetch_usgs_catalog() -> Path:
    out_csv = DATA_DIR / "usgs_comcat.csv"
    url = (
        "https://earthquake.usgs.gov/fdsnws/event/1/query"
        "?format=csv"
        "&starttime=2014-03-07T22:30:00"
        "&endtime=2014-03-08T02:00:00"
        "&minmagnitude=2.0"
    )
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    out_csv.write_text(resp.text, encoding="utf-8")
    n_events = max(0, len(resp.text.strip().splitlines()) - 1)
    print(f"[USGS] Saved {n_events} events to {out_csv.name}")
    return out_csv


def fetch_iris_data() -> list[dict]:
    client = Client("IRIS", timeout=45)
    manifest: list[dict] = []

    for net, sta, loc, cha, region in TARGET_STATIONS:
        loc_tag = loc if loc else "--"
        stem = f"{net}.{sta}.{loc_tag}.{cha}"
        mseed_path = DATA_DIR / f"{stem}.mseed"
        xml_path = DATA_DIR / f"{stem}.xml"

        entry = {
            "id": stem,
            "network": net,
            "station": sta,
            "location": loc,
            "channel": cha,
            "region": region,
            "status": "unknown",
        }
        try:
            st = client.get_waveforms(net, sta, loc, cha, START_TIME, END_TIME)
            if len(st) == 0:
                entry["status"] = "no_data"
                print(f"[IRIS] {stem}: NO DATA")
                manifest.append(entry)
                continue

            inv = client.get_stations(
                network=net,
                station=sta,
                location=loc,
                channel=cha,
                starttime=START_TIME,
                endtime=END_TIME,
                level="response",
            )
            st.write(str(mseed_path), format="MSEED")
            inv.write(str(xml_path), format="STATIONXML")

            # Compute coverage
            total_sec = sum(tr.stats.endtime - tr.stats.starttime for tr in st)
            expected_sec = END_TIME - START_TIME
            chan_obj = inv[0][0][0]
            entry.update(
                {
                    "status": "ok",
                    "n_traces": len(st),
                    "sampling_rate_hz": float(st[0].stats.sampling_rate),
                    "coverage_frac": round(min(1.0, total_sec / expected_sec), 4),
                    "latitude": float(chan_obj.latitude),
                    "longitude": float(chan_obj.longitude),
                    "elevation_m": float(chan_obj.elevation),
                    "depth_m": float(chan_obj.depth),
                    "mseed_file": mseed_path.name,
                    "xml_file": xml_path.name,
                }
            )
            print(
                f"[IRIS] {stem}: OK | fs={entry['sampling_rate_hz']} Hz | "
                f"cov={entry['coverage_frac']*100:.1f}% | "
                f"lat={entry['latitude']:.3f}, lon={entry['longitude']:.3f}"
            )
        except Exception as exc:
            entry["status"] = "error"
            entry["error"] = str(exc)
            print(f"[IRIS] {stem}: ERROR ({exc})")
        manifest.append(entry)

    manifest_path = DATA_DIR / "station_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    ok_count = sum(1 for m in manifest if m["status"] == "ok")
    print(f"[IRIS] Complete: {ok_count}/{len(manifest)} stations retrieved.")
    return manifest


if __name__ == "__main__":
    fetch_usgs_catalog()
    fetch_iris_data()
