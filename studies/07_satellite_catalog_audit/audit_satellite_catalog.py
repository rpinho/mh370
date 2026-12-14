#!/usr/bin/env python3
"""MH370 Swarm Worker 7: Public Satellite Optical/SAR Catalog Audit (March 8-26, 2014).

Queries live, unauthenticated public satellite metadata & STAC APIs:
  - USGS LandsatLook STAC (landsat-c2l1, landsat-c2l2-sr)
  - Microsoft Planetary Computer STAC (landsat-c2-l1, landsat-c2-l2, aster-l1t)
  - Element84 Earth Search STAC (landsat-c2-l2)
  - NASA CMR (AST_L1T/L1B/L1A, LANDSAT_8_C1, EO1_ALI/HYP, MOD02QKM, MYD02QKM,
              MOD35_L2, MYD35_L2, VNP02IMG, VNP02DNB, MI1B2T)
  - ASF DAAC Public SAR API

Evaluates exact intersection with the MH370 7th Arc +/-150 km corridor (25S-40S),
joins MODIS 250 m L1B radiance granules with exact 250 m cloud cover from MOD35_L2 / MYD35_L2,
and outputs results.json + catalog_modis_viirs_7th_arc.csv.
"""

from __future__ import annotations

import csv
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Study region & time bounds
BBOX = [84.0, -40.0, 106.0, -25.0]  # [min_lon, min_lat, max_lon, max_lat]
BBOX_STR = "84,-40,106,-25"
START_ISO = "2014-03-08T00:00:00Z"
END_ISO = "2014-03-26T23:59:59Z"
DATETIME_STAC = f"{START_ISO}/{END_ISO}"
TEMPORAL_CMR = f"{START_ISO},{END_ISO}"

# Inmarsat-3 F1 sub-satellite point at 00:19:29 UTC on 8 March 2014 (ATSB/DSTG)
SAT_LAT_DEG = -1.64
SAT_LON_DEG = 64.51
ARC_CENTRAL_ANGLE_DEG = 42.68  # ~4,745.8 km great-circle radius on Earth
EARTH_RADIUS_KM = 6371.0088

CORRIDOR_HALF_WIDTH_KM = 150.0
CLOUD_COVER_THRESHOLD_PCT = 40.0

USER_AGENT = "mh370-swarm-worker7-catalog-audit/1.0"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km between two WGS84-sphere points."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def lon_on_7th_arc(lat_deg: float) -> float:
    """Return eastern-branch longitude (deg E) on the 7th Arc for a given latitude."""
    phi1 = math.radians(SAT_LAT_DEG)
    phi2 = math.radians(lat_deg)
    cos_dlon = (
        math.cos(math.radians(ARC_CENTRAL_ANGLE_DEG)) - math.sin(phi1) * math.sin(phi2)
    ) / (math.cos(phi1) * math.cos(phi2))
    cos_dlon = max(-1.0, min(1.0, cos_dlon))
    return SAT_LON_DEG + math.degrees(math.acos(cos_dlon))


def build_7th_arc_polyline(
    lat_min: float = -40.0, lat_max: float = -25.0, step_deg: float = 0.25
) -> list[tuple[float, float]]:
    """Generate (lat, lon) points along the 7th Arc from lat_min to lat_max."""
    pts: list[tuple[float, float]] = []
    n = int(round((lat_max - lat_min) / step_deg))
    for i in range(n + 1):
        lat = lat_min + i * step_deg
        pts.append((round(lat, 4), round(lon_on_7th_arc(lat), 4)))
    return pts


def point_in_polygon(lat: float, lon: float, polygon: list[tuple[float, float]]) -> bool:
    """Ray-casting point-in-polygon test. Polygon is list of (lat, lon) vertices."""
    if len(polygon) < 3:
        return False
    inside = False
    n = len(polygon)
    j = n - 1
    for i in range(n):
        yi, xi = polygon[i]
        yj, xj = polygon[j]
        if ((yi > lat) != (yj > lat)) and (
            lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-15) + xi
        ):
            inside = not inside
        j = i
    return inside


def densify_polygon(
    polygon: list[tuple[float, float]], steps_per_edge: int = 8
) -> list[tuple[float, float]]:
    """Sample intermediate points along polygon edges for accurate distance-to-arc."""
    if len(polygon) < 2:
        return list(polygon)
    out: list[tuple[float, float]] = []
    for i in range(len(polygon)):
        lat1, lon1 = polygon[i]
        lat2, lon2 = polygon[(i + 1) % len(polygon)]
        for s in range(steps_per_edge):
            t = s / steps_per_edge
            out.append((lat1 + t * (lat2 - lat1), lon1 + t * (lon2 - lon1)))
    return out


def min_distance_polygon_to_polyline_km(
    polygon: list[tuple[float, float]], polyline: list[tuple[float, float]]
) -> tuple[float, list[float]]:
    """Compute minimum distance (km) from a polygon to a polyline.

    Returns (min_dist_km, covered_latitudes_within_corridor).
    If any polyline vertex lies inside the polygon, min_dist_km is 0.0.
    """
    if not polygon or not polyline:
        return float("inf"), []

    covered_lats: list[float] = []
    min_d = float("inf")
    dense_poly = densify_polygon(polygon, steps_per_edge=6)

    for alat, alon in polyline:
        if point_in_polygon(alat, alon, polygon):
            min_d = 0.0
            covered_lats.append(alat)
            continue
        # Otherwise compute min distance from this arc point to polygon boundary
        d_pt = min(haversine_km(alat, alon, plat, plon) for plat, plon in dense_poly)
        if d_pt < min_d:
            min_d = d_pt
        if d_pt <= CORRIDOR_HALF_WIDTH_KM:
            covered_lats.append(alat)

    return round(min_d, 2), covered_lats


def http_json(
    url: str, payload: dict[str, Any] | None = None, timeout: int = 45
) -> tuple[dict[str, Any] | list[Any], dict[str, str]]:
    """Perform GET or POST returning (parsed_json, lowercased_headers)."""
    headers = {"User-Agent": USER_AGENT}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                body = json.loads(resp.read().decode("utf-8"))
                return body, resp_headers
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt == 2:
                raise RuntimeError(f"HTTP request failed for {url}: {exc}") from exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Unreachable HTTP error for {url}")


def query_stac_all(
    endpoint: str, collections: list[str], bbox: list[float], dt: str, limit: int = 100
) -> dict[str, Any]:
    """Query a STAC /search endpoint and collect all matching features."""
    payload = {
        "collections": collections,
        "bbox": bbox,
        "datetime": dt,
        "limit": limit,
    }
    body, _ = http_json(endpoint, payload=payload)
    assert isinstance(body, dict)
    features = list(body.get("features", []))
    matched = body.get("numberMatched")
    if matched is None and isinstance(body.get("context"), dict):
        matched = body["context"].get("matched")
    return {
        "endpoint": endpoint,
        "collections": collections,
        "bbox": bbox,
        "datetime": dt,
        "matched": matched if matched is not None else len(features),
        "returned": len(features),
        "features": features,
    }


def query_cmr_umm_all(
    short_name: str,
    version: str | None = None,
    bbox_str: str = BBOX_STR,
    temporal: str = TEMPORAL_CMR,
    page_size: int = 200,
    max_pages: int = 10,
) -> tuple[int, list[dict[str, Any]]]:
    """Fetch all UMM-JSON granule records for a NASA CMR short_name."""
    all_items: list[dict[str, Any]] = []
    total_hits = 0
    for page in range(1, max_pages + 1):
        q: dict[str, Any] = {
            "short_name": short_name,
            "bounding_box": bbox_str,
            "temporal": temporal,
            "page_size": page_size,
            "page_num": page,
        }
        if version is not None:
            q["version"] = version
        params = urllib.parse.urlencode(q)
        url = f"https://cmr.earthdata.nasa.gov/search/granules.umm_json?{params}"
        body, headers = http_json(url)
        assert isinstance(body, dict)
        if page == 1:
            total_hits = int(headers.get("cmr-hits", body.get("hits", 0)))
        items = body.get("items", [])
        all_items.extend(items)
        if len(all_items) >= total_hits or not items:
            break
    return total_hits, all_items


def parse_cmr_polygon(umm: dict[str, Any]) -> list[tuple[float, float]]:
    """Extract primary (lat, lon) polygon from CMR UMM-JSON SpatialExtent."""
    geom = (
        umm.get("SpatialExtent", {})
        .get("HorizontalSpatialDomain", {})
        .get("Geometry", {})
    )
    gpolys = geom.get("GPolygons", [])
    if gpolys:
        pts = gpolys[0].get("Boundary", {}).get("Points", [])
        poly = [(float(p["Latitude"]), float(p["Longitude"])) for p in pts]
        # Remove closing duplicate if present
        if len(poly) > 1 and poly[0] == poly[-1]:
            poly = poly[:-1]
        return poly
    bboxes = geom.get("BoundingRectangles", [])
    if bboxes:
        b = bboxes[0]
        return [
            (float(b["SouthBoundingCoordinate"]), float(b["WestBoundingCoordinate"])),
            (float(b["SouthBoundingCoordinate"]), float(b["EastBoundingCoordinate"])),
            (float(b["NorthBoundingCoordinate"]), float(b["EastBoundingCoordinate"])),
            (float(b["NorthBoundingCoordinate"]), float(b["WestBoundingCoordinate"])),
        ]
    return []


def parse_cmr_additional_attrs(umm: dict[str, Any]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for attr in umm.get("AdditionalAttributes", []):
        name = attr.get("Name")
        vals = attr.get("Values", [])
        if name:
            out[name] = vals
    return out


def extract_download_urls(umm: dict[str, Any]) -> dict[str, str]:
    urls: dict[str, str] = {}
    for u in umm.get("RelatedUrls", []):
        utype = u.get("Type", "")
        url = u.get("URL", "")
        if utype == "GET DATA" and url.startswith("https://") and "data" not in urls:
            urls["data"] = url
        elif utype == "USE SERVICE API" and "opendap" in url.lower() and "opendap" not in urls:
            urls["opendap"] = url
    return urls


def extract_granule_filename(umm: dict[str, Any]) -> str:
    urls = extract_download_urls(umm)
    if "data" in urls:
        return urls["data"].rsplit("/", 1)[-1]
    return str(umm.get("GranuleUR", ""))


def build_cloud_lookup(cmr_items: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """Map BeginningDateTime -> {cloud_cover_pct, clear_pct} from MOD35_L2 / MYD35_L2."""
    lookup: dict[str, dict[str, float]] = {}
    for item in cmr_items:
        umm = item.get("umm", {})
        t_start = (
            umm.get("TemporalExtent", {})
            .get("RangeDateTime", {})
            .get("BeginningDateTime")
        )
        if not t_start:
            continue
        attrs = parse_cmr_additional_attrs(umm)
        cc_vals = attrs.get("CloudCoverPct250m")
        clr_vals = attrs.get("ClearPct250m")
        if cc_vals:
            lookup[t_start] = {
                "cloud_cover_pct": round(float(cc_vals[0]), 2),
                "clear_pct": round(float(clr_vals[0]), 2) if clr_vals else round(100.0 - float(cc_vals[0]), 2),
            }
    return lookup


def parse_iso_dt(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def process_cmr_sensor(
    short_name: str,
    sensor_label: str,
    resolution_m: int,
    items: list[dict[str, Any]],
    arc_polyline: list[tuple[float, float]],
    march16_arc: list[tuple[float, float]],
    march23_arc: list[tuple[float, float]],
    cloud_lookup: dict[str, dict[str, float]] | None = None,
    proxy_cloud_lookup: list[tuple[datetime, float, list[tuple[float, float]]]] | None = None,
) -> list[dict[str, Any]]:
    """Normalize CMR granules, compute 7th Arc geometry & attach cloud cover."""
    records: list[dict[str, Any]] = []
    for item in items:
        umm = item.get("umm", {})
        t_range = umm.get("TemporalExtent", {}).get("RangeDateTime", {})
        t_start = t_range.get("BeginningDateTime", "")
        t_end = t_range.get("EndingDateTime", "")
        day_night = umm.get("DataGranule", {}).get("DayNightFlag", "Unknown")
        poly = parse_cmr_polygon(umm)
        if not poly or not t_start:
            continue

        min_dist_km, covered_lats = min_distance_polygon_to_polyline_km(poly, arc_polyline)
        intersects_corridor = min_dist_km <= CORRIDOR_HALF_WIDTH_KM

        d_m16, _ = min_distance_polygon_to_polyline_km(poly, march16_arc)
        d_m23, _ = min_distance_polygon_to_polyline_km(poly, march23_arc)

        lats = [p[0] for p in poly]
        lons = [p[1] for p in poly]
        bbox = [round(min(lons), 3), round(min(lats), 3), round(max(lons), 3), round(max(lats), 3)]

        cloud_cover_pct: float | None = None
        clear_pct: float | None = None
        cloud_source = "unavailable"
        if cloud_lookup and t_start in cloud_lookup:
            cloud_cover_pct = cloud_lookup[t_start]["cloud_cover_pct"]
            clear_pct = cloud_lookup[t_start]["clear_pct"]
            cloud_source = "native_250m_cloud_mask"
        elif proxy_cloud_lookup and day_night == "Day":
            dt_curr = parse_iso_dt(t_start)
            best_diff = 5400.0  # 90 minutes
            best_cc: float | None = None
            for dt_ref, cc_ref, _ in proxy_cloud_lookup:
                diff = abs((dt_curr - dt_ref).total_seconds())
                if diff < best_diff:
                    best_diff = diff
                    best_cc = cc_ref
            if best_cc is not None:
                cloud_cover_pct = best_cc
                clear_pct = round(100.0 - best_cc, 2)
                cloud_source = f"aqua_myd35_proxy_dt_{int(best_diff // 60)}m"

        urls = extract_download_urls(umm)
        dt_obj = parse_iso_dt(t_start)
        date_str = dt_obj.strftime("%Y-%m-%d")

        records.append(
            {
                "short_name": short_name,
                "sensor": sensor_label,
                "resolution_m": resolution_m,
                "granule_ur": umm.get("GranuleUR", ""),
                "filename": extract_granule_filename(umm),
                "date": date_str,
                "start_utc": t_start,
                "end_utc": t_end,
                "day_night": day_night,
                "bbox": bbox,
                "footprint_polygon_latlon": [[round(p[0], 4), round(p[1], 4)] for p in poly],
                "min_dist_to_7th_arc_km": min_dist_km,
                "intersects_7th_arc_150km": intersects_corridor,
                "covered_arc_lat_range": (
                    [round(min(covered_lats), 2), round(max(covered_lats), 2)]
                    if covered_lats
                    else None
                ),
                "intersects_mar16_target_150km": d_m16 <= CORRIDOR_HALF_WIDTH_KM,
                "intersects_mar23_target_150km": d_m23 <= CORRIDOR_HALF_WIDTH_KM,
                "in_mar8_12_window": "2014-03-08" <= date_str <= "2014-03-12",
                "cloud_cover_pct": cloud_cover_pct,
                "clear_pct": clear_pct,
                "cloud_source": cloud_source,
                "download_url": urls.get("data", ""),
                "opendap_url": urls.get("opendap", ""),
            }
        )
    records.sort(key=lambda r: r["start_utc"])
    return records


def run_audit(output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    run_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    arc_polyline = build_7th_arc_polyline(-40.0, -25.0, 0.25)
    march16_arc = build_7th_arc_polyline(-32.2, -31.8, 0.1)
    march23_arc = build_7th_arc_polyline(-35.6, -34.5, 0.1)

    print("[1/5] Querying high-resolution STAC catalogs (Landsat 8/7 & ASTER)...", flush=True)
    stac_checks: dict[str, Any] = {}
    stac_targets = [
        ("usgs_landsat_c2l1", "https://landsatlook.usgs.gov/stac-server/search", ["landsat-c2l1"], BBOX, DATETIME_STAC),
        ("usgs_landsat_c2l2_sr", "https://landsatlook.usgs.gov/stac-server/search", ["landsat-c2l2-sr"], BBOX, DATETIME_STAC),
        ("pc_landsat_c2_l1", "https://planetarycomputer.microsoft.com/api/stac/v1/search", ["landsat-c2-l1"], BBOX, DATETIME_STAC),
        ("pc_landsat_c2_l2", "https://planetarycomputer.microsoft.com/api/stac/v1/search", ["landsat-c2-l2"], BBOX, DATETIME_STAC),
        ("pc_aster_l1t", "https://planetarycomputer.microsoft.com/api/stac/v1/search", ["aster-l1t"], BBOX, DATETIME_STAC),
        ("e84_landsat_c2_l2", "https://earth-search.aws.element84.com/v1/search", ["landsat-c2-l2"], BBOX, DATETIME_STAC),
        # Extended-date check (Mar 8 - Apr 30, 2014) to verify whether USGS ever tasked open-ocean Landsat 8 for MH370
        ("usgs_landsat_c2l1_extended_apr30", "https://landsatlook.usgs.gov/stac-server/search", ["landsat-c2l1"], BBOX, "2014-03-08T00:00:00Z/2014-04-30T23:59:59Z"),
        # Positive control over Western Australia land/coast
        ("positive_control_usgs_wa_land", "https://landsatlook.usgs.gov/stac-server/search", ["landsat-c2l1"], [112.0, -35.0, 116.0, -30.0], DATETIME_STAC),
    ]
    for key, ep, cols, bb, dt in stac_targets:
        res = query_stac_all(ep, cols, bb, dt)
        stac_checks[key] = {
            "endpoint": res["endpoint"],
            "collections": res["collections"],
            "bbox": res["bbox"],
            "datetime": res["datetime"],
            "matched": res["matched"],
            "returned": res["returned"],
            "sample_ids": [f.get("id") for f in res["features"][:5]],
        }
        print(f"  {key}: matched={res['matched']}", flush=True)

    print("[2/5] Querying ASF DAAC Public SAR API...", flush=True)
    asf_url = (
        f"https://api.daac.asf.alaska.edu/services/search/param?"
        f"bbox={BBOX_STR}&start={START_ISO}&end={END_ISO}&output=json"
    )
    asf_body, _ = http_json(asf_url)
    asf_granules = asf_body[0] if isinstance(asf_body, list) and asf_body else []
    sar_audit = {
        "asf_endpoint": asf_url,
        "asf_granule_count": len(asf_granules),
        "mission_timeline_notes": {
            "Sentinel-1A": "Launched 2014-04-03 (26 days AFTER MH370; not in orbit during March 8-26, 2014).",
            "Sentinel-2A": "Launched 2015-06-23 (not in orbit in 2014).",
            "ALOS-2_PALSAR-2": "Launched 2014-05-24 (not in orbit in March 2014).",
            "ALOS-1_PALSAR": "Mission ended April 2011.",
            "ENVISAT_ASAR": "Mission ended April 2012.",
            "ERS-2_SAR": "Mission ended July 2011.",
            "Commercial_SAR": "RADARSAT-2, TerraSAR-X, COSMO-SkyMed were active in March 2014 (some tasked via International Charter), but remain commercial/restricted and are absent from public STAC/CMR/ASF catalogs.",
        },
    }
    print(f"  ASF SAR granules: {len(asf_granules)}", flush=True)

    print("[3/5] Querying NASA CMR for high-res optical (ASTER, Landsat 8, EO-1) & MISR...", flush=True)
    cmr_highres_counts: dict[str, int] = {}
    for sn in ["AST_L1T", "AST_L1B", "AST_L1A", "LANDSAT_8_C1", "EO1_ALI", "EO1_HYP", "MI1B2T"]:
        hits, _ = query_cmr_umm_all(sn, page_size=1, max_pages=1)
        cmr_highres_counts[sn] = hits
        print(f"  CMR {sn}: hits={hits}", flush=True)

    print("[4/5] Querying NASA CMR for MODIS Terra/Aqua (250m + Cloud Mask, C6.1) and VIIRS SNPP (375m/DNB, V2)...", flush=True)
    mod35_hits, mod35_items = query_cmr_umm_all("MOD35_L2", version="6.1")
    myd35_hits, myd35_items = query_cmr_umm_all("MYD35_L2", version="6.1")
    mod02_hits, mod02_items = query_cmr_umm_all("MOD02QKM", version="6.1")
    myd02_hits, myd02_items = query_cmr_umm_all("MYD02QKM", version="6.1")
    vnp_img_hits, vnp_img_items = query_cmr_umm_all("VNP02IMG", version="2")
    vnp_dnb_hits, vnp_dnb_items = query_cmr_umm_all("VNP02DNB", version="2")

    print(
        f"  Fetched: MOD02QKM={len(mod02_items)}/{mod02_hits}, MOD35_L2={len(mod35_items)}/{mod35_hits}, "
        f"MYD02QKM={len(myd02_items)}/{myd02_hits}, MYD35_L2={len(myd35_items)}/{myd35_hits}, "
        f"VNP02IMG={len(vnp_img_items)}/{vnp_img_hits}, VNP02DNB={len(vnp_dnb_items)}/{vnp_dnb_hits}",
        flush=True,
    )

    mod35_lookup = build_cloud_lookup(mod35_items)
    myd35_lookup = build_cloud_lookup(myd35_items)

    # Build Aqua cloud proxy list for VIIRS SNPP (Afternoon Train ~13:30 LT)
    aqua_proxy_list: list[tuple[datetime, float, list[tuple[float, float]]]] = []
    for item in myd35_items:
        umm = item.get("umm", {})
        ts = umm.get("TemporalExtent", {}).get("RangeDateTime", {}).get("BeginningDateTime")
        if ts and ts in myd35_lookup:
            aqua_proxy_list.append((parse_iso_dt(ts), myd35_lookup[ts]["cloud_cover_pct"], parse_cmr_polygon(umm)))

    print("[5/5] Computing 7th Arc +/-150 km corridor intersections and rankings...", flush=True)
    modis_terra = process_cmr_sensor(
        "MOD02QKM", "MODIS Terra 250m", 250, mod02_items, arc_polyline, march16_arc, march23_arc, cloud_lookup=mod35_lookup
    )
    modis_aqua = process_cmr_sensor(
        "MYD02QKM", "MODIS Aqua 250m", 250, myd02_items, arc_polyline, march16_arc, march23_arc, cloud_lookup=myd35_lookup
    )
    viirs_img = process_cmr_sensor(
        "VNP02IMG", "VIIRS SNPP 375m I-bands", 375, vnp_img_items, arc_polyline, march16_arc, march23_arc, proxy_cloud_lookup=aqua_proxy_list
    )
    viirs_dnb = process_cmr_sensor(
        "VNP02DNB", "VIIRS SNPP 750m DNB", 750, vnp_dnb_items, arc_polyline, march16_arc, march23_arc, proxy_cloud_lookup=aqua_proxy_list
    )

    all_records = modis_terra + modis_aqua + viirs_img + viirs_dnb
    corridor_records = [r for r in all_records if r["intersects_7th_arc_150km"]]

    # Filter MODIS 250m Daytime over 7th Arc +/-150 km with native cloud cover < 40%
    modis_250m_all = modis_terra + modis_aqua
    modis_250m_corridor_day = [
        r for r in modis_250m_all if r["intersects_7th_arc_150km"] and r["day_night"] == "Day"
    ]
    modis_250m_low_cloud = sorted(
        [
            r
            for r in modis_250m_corridor_day
            if r["cloud_cover_pct"] is not None and r["cloud_cover_pct"] < CLOUD_COVER_THRESHOLD_PCT
        ],
        key=lambda r: (r["cloud_cover_pct"], r["start_utc"]),
    )
    modis_250m_ranked_all = sorted(
        [r for r in modis_250m_corridor_day if r["cloud_cover_pct"] is not None],
        key=lambda r: (r["cloud_cover_pct"], r["start_utc"]),
    )
    modis_250m_ranked_south30 = [
        r
        for r in modis_250m_ranked_all
        if r["covered_arc_lat_range"] is not None and r["covered_arc_lat_range"][0] <= -30.0
    ]

    # Key temporal windows
    mar8_12_modis_day = [r for r in modis_250m_corridor_day if r["in_mar8_12_window"]]
    mar8_12_modis_low_cloud = [
        r for r in modis_250m_low_cloud if r["in_mar8_12_window"]
    ]
    mar8_day_earliest = sorted(
        [r for r in corridor_records if r["date"] == "2014-03-08" and r["day_night"] == "Day"],
        key=lambda r: r["start_utc"],
    )
    mar16_window_hits = sorted(
        [
            r
            for r in corridor_records
            if r["date"] == "2014-03-16"
            and r["day_night"] == "Day"
            and r["intersects_mar16_target_150km"]
        ],
        key=lambda r: (r["cloud_cover_pct"] if r["cloud_cover_pct"] is not None else 999.0, r["start_utc"]),
    )
    mar23_window_hits = sorted(
        [
            r
            for r in corridor_records
            if r["date"] == "2014-03-23"
            and r["day_night"] == "Day"
            and r["intersects_mar23_target_150km"]
        ],
        key=lambda r: (r["cloud_cover_pct"] if r["cloud_cover_pct"] is not None else 999.0, r["start_utc"]),
    )

    # Write flat CSV of all 7th-Arc-intersecting MODIS/VIIRS records
    csv_path = output_dir / "catalog_modis_viirs_7th_arc.csv"
    csv_fields = [
        "short_name",
        "sensor",
        "resolution_m",
        "filename",
        "granule_ur",
        "date",
        "start_utc",
        "end_utc",
        "day_night",
        "min_dist_to_7th_arc_km",
        "covered_arc_lat_range",
        "intersects_mar16_target_150km",
        "intersects_mar23_target_150km",
        "in_mar8_12_window",
        "cloud_cover_pct",
        "clear_pct",
        "cloud_source",
        "bbox",
        "download_url",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=csv_fields)
        writer.writeheader()
        for r in sorted(corridor_records, key=lambda x: (x["start_utc"], x["short_name"])):
            row = {k: r.get(k) for k in csv_fields}
            row["covered_arc_lat_range"] = json.dumps(row["covered_arc_lat_range"])
            row["bbox"] = json.dumps(row["bbox"])
            writer.writerow(row)

    results = {
        "metadata": {
            "audit_timestamp_utc": run_ts,
            "study_bbox": BBOX,
            "study_window_utc": [START_ISO, END_ISO],
            "seventh_arc_model": {
                "inmarsat_3f1_subsat_lat_deg": SAT_LAT_DEG,
                "inmarsat_3f1_subsat_lon_deg": SAT_LON_DEG,
                "central_angle_deg": ARC_CENTRAL_ANGLE_DEG,
                "corridor_half_width_km": CORRIDOR_HALF_WIDTH_KM,
                "sample_waypoints": [
                    {"lat": lat, "lon": round(lon_on_7th_arc(lat), 3)}
                    for lat in [-25.0, -28.0, -30.0, -32.0, -34.5, -35.6, -38.0, -40.0]
                ],
            },
            "cloud_cover_threshold_pct": CLOUD_COVER_THRESHOLD_PCT,
        },
        "high_res_optical_stac_audit": stac_checks,
        "high_res_cmr_counts": cmr_highres_counts,
        "public_sar_audit": sar_audit,
        "medium_res_summary": {
            "MOD02QKM": {
                "cmr_hits_bbox": mod02_hits,
                "corridor_total": sum(1 for r in modis_terra if r["intersects_7th_arc_150km"]),
                "corridor_day": sum(1 for r in modis_terra if r["intersects_7th_arc_150km"] and r["day_night"] == "Day"),
                "corridor_day_cloud_lt_40": sum(
                    1
                    for r in modis_terra
                    if r["intersects_7th_arc_150km"]
                    and r["day_night"] == "Day"
                    and r["cloud_cover_pct"] is not None
                    and r["cloud_cover_pct"] < CLOUD_COVER_THRESHOLD_PCT
                ),
            },
            "MYD02QKM": {
                "cmr_hits_bbox": myd02_hits,
                "corridor_total": sum(1 for r in modis_aqua if r["intersects_7th_arc_150km"]),
                "corridor_day": sum(1 for r in modis_aqua if r["intersects_7th_arc_150km"] and r["day_night"] == "Day"),
                "corridor_day_cloud_lt_40": sum(
                    1
                    for r in modis_aqua
                    if r["intersects_7th_arc_150km"]
                    and r["day_night"] == "Day"
                    and r["cloud_cover_pct"] is not None
                    and r["cloud_cover_pct"] < CLOUD_COVER_THRESHOLD_PCT
                ),
            },
            "VNP02IMG": {
                "cmr_hits_bbox": vnp_img_hits,
                "corridor_total": sum(1 for r in viirs_img if r["intersects_7th_arc_150km"]),
                "corridor_day": sum(1 for r in viirs_img if r["intersects_7th_arc_150km"] and r["day_night"] == "Day"),
                "corridor_day_proxy_cloud_lt_40": sum(
                    1
                    for r in viirs_img
                    if r["intersects_7th_arc_150km"]
                    and r["day_night"] == "Day"
                    and r["cloud_cover_pct"] is not None
                    and r["cloud_cover_pct"] < CLOUD_COVER_THRESHOLD_PCT
                ),
            },
            "VNP02DNB": {
                "cmr_hits_bbox": vnp_dnb_hits,
                "corridor_total": sum(1 for r in viirs_dnb if r["intersects_7th_arc_150km"]),
                "corridor_day": sum(1 for r in viirs_dnb if r["intersects_7th_arc_150km"] and r["day_night"] == "Day"),
                "corridor_night": sum(1 for r in viirs_dnb if r["intersects_7th_arc_150km"] and r["day_night"] == "Night"),
            },
            "MI1B2T_MISR_275m": {
                "cmr_hits_bbox": cmr_highres_counts["MI1B2T"],
                "note": "Multi-angle 275m red-band + 9-camera sun-glint geometry on Terra; shares Terra 10:30 LT overpass with MOD02QKM.",
            },
        },
        "priority_windows": {
            "march_8_first_daylight_passes": mar8_day_earliest,
            "march_8_12_modis_250m_corridor_day_count": len(mar8_12_modis_day),
            "march_8_12_modis_250m_low_cloud_lt40": mar8_12_modis_low_cloud,
            "march_16_31p8S_32p2S_day_hits": mar16_window_hits,
            "march_23_34p5S_35p6S_day_hits": mar23_window_hits,
        },
        "low_cloud_lt40_modis_250m_7th_arc": modis_250m_low_cloud,
        "top_10_clearest_modis_250m_7th_arc": modis_250m_ranked_all[:10],
        "top_10_clearest_modis_250m_south_of_30S": modis_250m_ranked_south30[:10],
        "all_low_cloud_modis_250m_count": len(modis_250m_low_cloud),
        "csv_catalog_path": str(csv_path),
    }

    out_json = output_dir / "results.json"
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Wrote {out_json} and {csv_path}", flush=True)
    return results


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    run_audit(out_dir)
