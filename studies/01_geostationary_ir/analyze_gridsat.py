#!/usr/bin/env python3
"""NOAA NCEI GridSat-B1 Geostationary IR / WV / VIS Analysis along MH370 7th Arc.

No social-media posts about MH370 until the owner's go-ahead.
Uses only real NOAA NCEI GridSat-B1 v02r01 NetCDF4 files verified by manifest.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import h5py
import numpy as np
from scipy import ndimage, stats

# Bounding box around 7th Arc
LAT_MIN, LAT_MAX = -42.0, -22.0
LON_MIN, LON_MAX = 84.0, 106.0

# Inmarsat-3F1 7th Arc (00:19:29 UTC, 8 Mar 2014) spherical range ring
# Passes within <0.15 deg of published ATSB/IG 7th Arc waypoints.
SAT_LAT_DEG = -0.35
SAT_LON_DEG = 64.51
ARC7_THETA_DEG = 43.55

CONTROL_DAYS = [f"2014.03.{d:02d}" for d in range(1, 8)]
EVENT_DAY = "2014.03.08"

CORRIDORS = {
    "29S_30S": {
        "label": "29.0°S–30.0°S (Northern 7th Arc)",
        "lat_min": -30.0,
        "lat_max": -29.0,
    },
    "31.8S_32.2S_ForkB": {
        "label": "31.8°S–32.2°S (Fork B SOFAR corridor)",
        "lat_min": -32.2,
        "lat_max": -31.8,
    },
    "34.5S_35.6S_ForkA": {
        "label": "34.5°S–35.6°S (Fork A / CSIRO-ATSB zone)",
        "lat_min": -35.6,
        "lat_max": -34.5,
    },
    "37.36S": {
        "label": "37.36°S (±0.25° band: 37.11°S–37.61°S)",
        "lat_min": -37.61,
        "lat_max": -37.11,
    },
    "full_7th_arc_25S_40S": {
        "label": "25.0°S–40.0°S (Full 7th Arc ±0.5°)",
        "lat_min": -40.0,
        "lat_max": -25.0,
    },
}


def arc7_lon_for_lat(lat_deg: np.ndarray | float) -> np.ndarray | float:
    """Compute 7th Arc longitude (deg E) for given latitude(s) (deg N, negative for S)."""
    p1 = math.radians(SAT_LAT_DEG)
    p2 = np.radians(lat_deg)
    cos_dl = (math.cos(math.radians(ARC7_THETA_DEG)) - math.sin(p1) * np.sin(p2)) / (
        math.cos(p1) * np.cos(p2)
    )
    cos_dl = np.clip(cos_dl, -1.0, 1.0)
    return SAT_LON_DEG + np.degrees(np.arccos(cos_dl))


def load_gridsat_bbox(nc_path: Path) -> dict[str, Any]:
    """Load and unpack irwin_cdr, irwvp, vschn, and primary satid over the 7th Arc bbox."""
    with h5py.File(nc_path, "r") as f:
        lat = f["lat"][:].astype(np.float64)
        lon = f["lon"][:].astype(np.float64)
        ilat = np.where((lat >= LAT_MIN) & (lat <= LAT_MAX))[0]
        ilon = np.where((lon >= LON_MIN) & (lon <= LON_MAX))[0]
        lat_sub = lat[ilat]
        lon_sub = lon[ilon]

        def unpack(var: str) -> np.ndarray:
            ds = f[var]
            raw = ds[0, ilat[0] : ilat[-1] + 1, ilon[0] : ilon[-1] + 1].astype(np.float64)
            fv = float(ds.attrs["_FillValue"][0])
            sf = float(ds.attrs["scale_factor"][0])
            ao = float(ds.attrs["add_offset"][0])
            vr = ds.attrs.get("valid_range", None)
            arr = raw * sf + ao
            arr[raw == fv] = np.nan
            if vr is not None:
                arr[(arr < float(vr[0])) | (arr > float(vr[1]))] = np.nan
            return arr

        ir = unpack("irwin_cdr")
        wv = unpack("irwvp")
        vs = unpack("vschn")

        raw_sid = f["satid_ir"][0, ilat[0] : ilat[-1] + 1, ilon[0] : ilon[-1] + 1].astype(
            np.int32
        )
        # Positive packed values: primary = raw_sid // 15; negative wrap: +128 first
        unpacked = np.where(raw_sid < 0, raw_sid + 128, raw_sid)
        primary_satid = unpacked // 15

        sn = f["satname"][0]
        satnames = [
            b"".join(sn[i]).decode("ascii", errors="ignore").strip()
            for i in range(sn.shape[0])
        ]

    return {
        "lat": lat_sub,
        "lon": lon_sub,
        "ir": ir,
        "wv": wv,
        "vs": vs,
        "primary_satid": primary_satid,
        "satnames": satnames,
    }


def build_arc_mask(
    lat: np.ndarray,
    lon: np.ndarray,
    lat_min: float,
    lat_max: float,
    half_width_lon_deg: float = 0.5,
) -> np.ndarray:
    """Boolean mask (nlat, nlon) for pixels within ±half_width_lon_deg of the 7th Arc."""
    lon2d, lat2d = np.meshgrid(lon, lat)
    arc_lon = arc7_lon_for_lat(lat2d)
    return (
        (lat2d >= lat_min)
        & (lat2d <= lat_max)
        & (np.abs(lon2d - arc_lon) <= half_width_lon_deg)
    )


def seam_mask(primary_satid: np.ndarray, dilation_px: int = 2) -> np.ndarray:
    """Identify pixels within dilation_px of a geostationary satellite seam."""
    gx = np.abs(np.diff(primary_satid, axis=1, prepend=primary_satid[:, :1])) > 0
    gy = np.abs(np.diff(primary_satid, axis=0, prepend=primary_satid[:1, :])) > 0
    seam = gx | gy
    if dilation_px > 0:
        seam = ndimage.binary_dilation(seam, iterations=dilation_px)
    return seam


def highpass_field(arr: np.ndarray, size: int = 7) -> np.ndarray:
    """Subtract a spatial median filter (7x7 ~ 50 km) to isolate compact anomalies."""
    filled = np.where(np.isfinite(arr), arr, np.nanmedian(arr))
    bg = ndimage.median_filter(filled, size=size)
    out = arr - bg
    out[~np.isfinite(arr)] = np.nan
    return out


def gradient_magnitude(arr: np.ndarray) -> np.ndarray:
    """Compute |grad(arr)| in K / pixel using central differences."""
    gy, gx = np.gradient(arr)
    return np.hypot(gx, gy)


def max_linear_cold_score(
    hp_field: np.ndarray,
    corridor_mask: np.ndarray,
    exclude_mask: np.ndarray,
    length_px: int = 11,
    n_angles: int = 12,
) -> float:
    """Strongest negative (cold) oriented line-average anomaly inside corridor_mask.

    length_px=11 at 0.07 deg/px corresponds to ~75-85 km contrail/plume segments.
    Returns the most negative line-mean value (K) found across all orientations.
    """
    valid = np.isfinite(hp_field) & (~exclude_mask)
    field_zero = np.where(valid, hp_field, 0.0)
    valid_f = valid.astype(np.float64)

    half = length_px // 2
    best_min = 0.0
    for k in range(n_angles):
        theta = math.pi * k / n_angles
        # Build 2D line kernel
        ker = np.zeros((length_px, length_px), dtype=np.float64)
        for s in np.linspace(-half, half, length_px * 2 + 1):
            r = int(round(half + s * math.sin(theta)))
            c = int(round(half + s * math.cos(theta)))
            if 0 <= r < length_px and 0 <= c < length_px:
                ker[r, c] = 1.0
        n_pts = ker.sum()
        if n_pts == 0:
            continue
        num = ndimage.convolve(field_zero, ker, mode="constant", cval=0.0)
        den = ndimage.convolve(valid_f, ker, mode="constant", cval=0.0)
        # Require at least 80% valid non-seam pixels along the segment
        ok = corridor_mask & (~exclude_mask) & (den >= 0.8 * n_pts)
        if np.any(ok):
            line_mean = num[ok] / den[ok]
            m = float(np.min(line_mean))
            if m < best_min:
                best_min = m
    return best_min


def compare_against_placebo(
    event_val: float,
    ctrl_vals: list[float],
    tail: str = "two_sided",
) -> dict[str, float]:
    """Compute z-score, Student-t p-value (df=N-1), and empirical p-value vs placebo controls.

    tail:
      - 'lower': anomaly is more negative than controls (e.g. cold-top cooling / contrail)
      - 'upper': anomaly is more positive than controls (e.g. sharp gradient magnitude)
      - 'two_sided': either direction
    """
    arr = np.asarray(ctrl_vals, dtype=np.float64)
    n = len(arr)
    mu = float(np.mean(arr))
    sd = float(np.std(arr, ddof=1))
    z = (event_val - mu) / sd if sd > 0 else 0.0

    # Predictive t-statistic accounting for finite N=7 control sample:
    # t = (x - mu) / (sd * sqrt(1 + 1/n)) with df = n - 1
    t_stat = (event_val - mu) / (sd * math.sqrt(1.0 + 1.0 / n)) if sd > 0 else 0.0
    if tail == "lower":
        p_t = float(stats.t.cdf(t_stat, df=n - 1))
        n_extreme = int(np.sum(arr <= event_val))
        p_emp = (1 + n_extreme) / (n + 1)
    elif tail == "upper":
        p_t = float(stats.t.sf(t_stat, df=n - 1))
        n_extreme = int(np.sum(arr >= event_val))
        p_emp = (1 + n_extreme) / (n + 1)
    else:
        p_t = float(2.0 * stats.t.sf(abs(t_stat), df=n - 1))
        n_extreme = int(np.sum(np.abs(arr - mu) >= abs(event_val - mu)))
        p_emp = (1 + n_extreme) / (n + 1)

    return {
        "event": float(event_val),
        "ctrl_mean": mu,
        "ctrl_std": sd,
        "ctrl_min": float(np.min(arr)),
        "ctrl_max": float(np.max(arr)),
        "z_score": float(z),
        "t_stat_df6": float(t_stat),
        "p_student_t": p_t,
        "p_empirical": float(p_emp),
        "n_ctrl": n,
    }


def summarize_cloud_state(
    ir: np.ndarray,
    wv: np.ndarray,
    vs: np.ndarray,
    t_clear: np.ndarray,
    mask: np.ndarray,
) -> dict[str, Any]:
    """Compute brightness temperature stats and clear-sky / cloud fractions inside mask."""
    ir_m = ir[mask]
    wv_m = wv[mask]
    vs_m = vs[mask]
    tc_m = t_clear[mask]

    valid_ir = np.isfinite(ir_m) & np.isfinite(tc_m)
    ir_v = ir_m[valid_ir]
    tc_v = tc_m[valid_ir]
    diff_clear = ir_v - tc_v  # ~0 K when clear, negative when cloudy

    clear_mask = diff_clear >= -4.0
    high_cloud = ir_v < 260.0
    deep_conv = ir_v < 235.0
    low_mid_cloud = (~clear_mask) & (~high_cloud)

    vs_v = vs_m[np.isfinite(vs_m)]
    wv_v = wv_m[np.isfinite(wv_m)]

    return {
        "n_pixels": int(valid_ir.sum()),
        "ir_mean_K": float(np.mean(ir_v)),
        "ir_median_K": float(np.median(ir_v)),
        "ir_min_K": float(np.min(ir_v)),
        "ir_p10_K": float(np.percentile(ir_v, 10)),
        "ir_p90_K": float(np.percentile(ir_v, 90)),
        "t_clear_baseline_median_K": float(np.median(tc_v)),
        "wv_mean_K": float(np.mean(wv_v)) if len(wv_v) else None,
        "wv_median_K": float(np.median(wv_v)) if len(wv_v) else None,
        "wv_min_K": float(np.min(wv_v)) if len(wv_v) else None,
        "vs_valid_frac": float(len(vs_v) / max(1, len(vs_m))),
        "vs_median": float(np.median(vs_v)) if len(vs_v) else None,
        "clear_sky_frac": float(np.mean(clear_mask)),
        "clear_sky_fixed285K_frac": float(np.mean(ir_v >= 285.0)),
        "low_mid_cloud_frac": float(np.mean(low_mid_cloud)),
        "high_cloud_lt260K_frac": float(np.mean(high_cloud)),
        "deep_convection_lt235K_frac": float(np.mean(deep_conv)),
    }


def run_analysis(base_dir: Path) -> dict[str, Any]:
    data_dir = base_dir / "data"
    manifest_path = data_dir / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing {manifest_path}; run download_gridsat.py first.")
    manifest = json.loads(manifest_path.read_text())

    def load_stamp(date_dot: str, hour: str) -> dict[str, Any]:
        p = data_dir / f"GRIDSAT-B1.{date_dot}.{hour}.v02r01.nc"
        if not p.exists():
            raise FileNotFoundError(f"Missing NetCDF file: {p}")
        return load_gridsat_bbox(p)

    # Load all 7 control days (00Z & 03Z), plus 2014.03.07 21Z, plus 2014.03.08 00Z & 03Z
    ctrl_data: dict[str, dict[str, dict[str, Any]]] = {}
    for d in CONTROL_DAYS:
        ctrl_data[d] = {"00": load_stamp(d, "00"), "03": load_stamp(d, "03")}

    ev_21 = load_stamp("2014.03.07", "21")
    ev_00 = load_stamp(EVENT_DAY, "00")
    ev_03 = load_stamp(EVENT_DAY, "03")

    lat = ev_00["lat"]
    lon = ev_00["lon"]

    # Empirical clear-sky ocean baseline T_clear(lat, lon):
    # 95th percentile of irwin_cdr across all 14 control frames (Mar 1-7, 00Z & 03Z)
    ctrl_ir_stack = np.stack(
        [ctrl_data[d][h]["ir"] for d in CONTROL_DAYS for h in ("00", "03")], axis=0
    )
    t_clear = np.nanpercentile(ctrl_ir_stack, 95, axis=0)

    # Satellite coverage summary for event 00Z
    sat_counts = {}
    uniq, cnts = np.unique(ev_00["primary_satid"], return_counts=True)
    for u, c in zip(uniq, cnts):
        name = ev_00["satnames"][u] if u < len(ev_00["satnames"]) else f"ID_{u}"
        sat_counts[name] = int(c)

    # 1. Corridor-level cloud state at 07 21Z, 08 00Z, 08 03Z, and interpolated 00:19Z
    corridor_cloud: dict[str, Any] = {}
    for cid, spec in CORRIDORS.items():
        m05 = build_arc_mask(lat, lon, spec["lat_min"], spec["lat_max"], half_width_lon_deg=0.5)
        m10 = build_arc_mask(lat, lon, spec["lat_min"], spec["lat_max"], half_width_lon_deg=1.0)
        # 00:19 UTC is 19/180 = 0.1056 of the way from 00:00Z to 03:00Z
        w03 = 19.0 / 180.0
        w00 = 1.0 - w03
        ir_0019 = w00 * ev_00["ir"] + w03 * ev_03["ir"]
        wv_0019 = w00 * ev_00["wv"] + w03 * ev_03["wv"]

        s21 = summarize_cloud_state(ev_21["ir"], ev_21["wv"], ev_21["vs"], t_clear, m05)
        s00 = summarize_cloud_state(ev_00["ir"], ev_00["wv"], ev_00["vs"], t_clear, m05)
        s03 = summarize_cloud_state(ev_03["ir"], ev_03["wv"], ev_03["vs"], t_clear, m05)
        s0019 = summarize_cloud_state(ir_0019, wv_0019, ev_00["vs"], t_clear, m05)
        s00_w10 = summarize_cloud_state(ev_00["ir"], ev_00["wv"], ev_00["vs"], t_clear, m10)

        arc_mid_lat = 0.5 * (spec["lat_min"] + spec["lat_max"])
        corridor_cloud[cid] = {
            "label": spec["label"],
            "arc_center_lat": arc_mid_lat,
            "arc_center_lon": float(arc7_lon_for_lat(arc_mid_lat)),
            "2014-03-07_21Z": s21,
            "2014-03-08_00Z": s00,
            "2014-03-08_0019Z_interp": s0019,
            "2014-03-08_03Z": s03,
            "2014-03-08_00Z_wide_1deg": s00_w10,
        }

    # 2. 1-degree latitude profile along the 7th Arc (25°S to 40°S) for 00:19 UTC visibility
    lat_profile = []
    for lat_north in range(-25, -40, -1):
        lat_south = lat_north - 1
        m = build_arc_mask(lat, lon, float(lat_south), float(lat_north), half_width_lon_deg=0.5)
        s00 = summarize_cloud_state(ev_00["ir"], ev_00["wv"], ev_00["vs"], t_clear, m)
        s03 = summarize_cloud_state(ev_03["ir"], ev_03["wv"], ev_03["vs"], t_clear, m)
        c_00 = s00["clear_sky_frac"]
        c_03 = s03["clear_sky_frac"]
        c_0019 = (1.0 - 19.0 / 180.0) * c_00 + (19.0 / 180.0) * c_03
        if c_0019 >= 0.75:
            sky_class = "MOSTLY_CLEAR"
        elif c_0019 >= 0.40:
            sky_class = "PARTLY_CLOUDY"
        elif c_0019 >= 0.15:
            sky_class = "MOSTLY_CLOUDY"
        else:
            sky_class = "OVERCAST"
        mid = lat_north - 0.5
        lat_profile.append(
            {
                "lat_band": f"{abs(lat_north)}°S–{abs(lat_south)}°S",
                "lat_mid": mid,
                "arc_lon": round(float(arc7_lon_for_lat(mid)), 2),
                "ir_median_00Z_K": round(s00["ir_median_K"], 2),
                "ir_median_03Z_K": round(s03["ir_median_K"], 2),
                "t_clear_K": round(s00["t_clear_baseline_median_K"], 2),
                "clear_frac_00Z": round(c_00, 3),
                "clear_frac_03Z": round(c_03, 3),
                "clear_frac_0019Z_est": round(c_0019, 3),
                "high_cloud_00Z": round(s00["high_cloud_lt260K_frac"], 3),
                "sky_class_0019Z": sky_class,
            }
        )

    # 3. Placebo-controlled anomaly tests (ΔT_B = 03Z - 00Z, gradients, high-pass, linear contrail)
    def extract_day_metrics(d00: dict[str, Any], d03: dict[str, Any]) -> dict[str, dict[str, float]]:
        dt_ir = d03["ir"] - d00["ir"]
        dt_wv = d03["wv"] - d00["wv"]
        hp_ir00 = highpass_field(d00["ir"], size=7)
        hp_ir03 = highpass_field(d03["ir"], size=7)
        hp_dt = highpass_field(dt_ir, size=7)
        grad_dt = gradient_magnitude(dt_ir)
        grad_ir00 = gradient_magnitude(d00["ir"])

        # Mask Meteosat-7 / MTSAT-1R satellite seam so sensor boundaries cannot trigger false anomalies
        seam = seam_mask(d00["primary_satid"], dilation_px=2) | seam_mask(
            d03["primary_satid"], dilation_px=2
        )

        out: dict[str, dict[str, float]] = {}
        for cid, spec in CORRIDORS.items():
            cmask = build_arc_mask(
                lat, lon, spec["lat_min"], spec["lat_max"], half_width_lon_deg=0.5
            )
            valid = cmask & (~seam) & np.isfinite(dt_ir)
            dt_v = dt_ir[valid]
            dwv_v = dt_wv[valid & np.isfinite(dt_wv)]
            gdt_v = grad_dt[valid & np.isfinite(grad_dt)]
            gir_v = grad_ir00[valid & np.isfinite(grad_ir00)]
            hp_dt_v = hp_dt[valid & np.isfinite(hp_dt)]

            out[cid] = {
                "dt_ir_mean_K": float(np.mean(dt_v)),
                "dt_ir_p01_K": float(np.percentile(dt_v, 1)),
                "dt_ir_min_K": float(np.min(dt_v)),
                "dt_wv_mean_K": float(np.mean(dwv_v)),
                "grad_dt_p99_K_per_px": float(np.percentile(gdt_v, 99)),
                "grad_ir00_p99_K_per_px": float(np.percentile(gir_v, 99)),
                "hp_dt_min_K": float(np.min(hp_dt_v)),
                "linear_contrail_00Z_K": max_linear_cold_score(hp_ir00, cmask, seam),
                "linear_contrail_03Z_K": max_linear_cold_score(hp_ir03, cmask, seam),
                "linear_contrail_dt_K": max_linear_cold_score(hp_dt, cmask, seam),
            }
        return out

    ev_metrics = extract_day_metrics(ev_00, ev_03)
    ctrl_metrics = {d: extract_day_metrics(ctrl_data[d]["00"], ctrl_data[d]["03"]) for d in CONTROL_DAYS}

    # Define directional hypothesis tails for each metric
    metric_tails = {
        "dt_ir_mean_K": "two_sided",
        "dt_ir_p01_K": "lower",            # anomalous cooling
        "dt_ir_min_K": "lower",            # strongest localized cooling
        "dt_wv_mean_K": "two_sided",
        "grad_dt_p99_K_per_px": "upper",   # sharp ΔT_B gradient
        "grad_ir00_p99_K_per_px": "upper", # sharp 00Z gradient
        "hp_dt_min_K": "lower",            # compact cold plume emergence
        "linear_contrail_00Z_K": "lower",  # linear cold contrail at 00Z
        "linear_contrail_03Z_K": "lower",  # linear cold contrail at 03Z
        "linear_contrail_dt_K": "lower",   # linear cold contrail emerging 00Z->03Z
    }

    placebo_tests: dict[str, dict[str, Any]] = {}
    any_significant = False
    n_tests = len(CORRIDORS) * len(metric_tails)
    bonf_alpha = 0.05 / n_tests

    for cid in CORRIDORS:
        placebo_tests[cid] = {}
        for mname, tail in metric_tails.items():
            cvals = [ctrl_metrics[d][cid][mname] for d in CONTROL_DAYS]
            res = compare_against_placebo(ev_metrics[cid][mname], cvals, tail=tail)
            res["tail"] = tail
            res["survives_bonferroni_005"] = bool(res["p_student_t"] < bonf_alpha)
            res["nominal_p_lt_005"] = bool(res["p_student_t"] < 0.05)
            if res["survives_bonferroni_005"]:
                any_significant = True
            placebo_tests[cid][mname] = res

    # Pre-event 2014-03-07 21:00 UTC causality audit (3h prior to MH370 00:19 UTC crossing)
    seam_21 = seam_mask(ev_21["primary_satid"], dilation_px=2)
    grad_21 = gradient_magnitude(ev_21["ir"])
    hp_21 = highpass_field(ev_21["ir"], size=7)
    pre_event_21z_audit: dict[str, Any] = {}
    for cid, spec in CORRIDORS.items():
        cmask = build_arc_mask(
            lat, lon, spec["lat_min"], spec["lat_max"], half_width_lon_deg=0.5
        )
        valid = cmask & (~seam_21) & np.isfinite(ev_21["ir"])
        g21 = grad_21[valid]
        pre_event_21z_audit[cid] = {
            "ir_min_21Z_K": float(np.min(ev_21["ir"][valid])),
            "grad_ir21_p99_K_per_px": float(np.percentile(g21, 99)),
            "grad_ir21_max_K_per_px": float(np.max(g21)),
            "linear_contrail_21Z_K": max_linear_cold_score(hp_21, cmask, seam_21),
        }

    # Check if ANY post-00Z emergence anomaly (ΔT_B, 03Z contrail, high-pass ΔT_B) survives Bonferroni
    post_event_metrics = {
        "dt_ir_mean_K",
        "dt_ir_p01_K",
        "dt_ir_min_K",
        "dt_wv_mean_K",
        "grad_dt_p99_K_per_px",
        "hp_dt_min_K",
        "linear_contrail_03Z_K",
        "linear_contrail_dt_K",
    }
    any_post_event_bonf = any(
        placebo_tests[cid][m]["survives_bonferroni_005"]
        for cid in CORRIDORS
        for m in post_event_metrics
    )

    return {
        "metadata": {
            "dataset": "NOAA NCEI GridSat-B1 v02r01 (CDR 11um IR, 6.7um WV, 0.6um VIS)",
            "source_url": "https://www.ncei.noaa.gov/data/geostationary-ir-channel-brightness-temperature-gridsat-b1/access/2014/",
            "n_files_verified": len(manifest),
            "total_bytes": int(sum(r["bytes"] for r in manifest)),
            "bbox": {"lat_min": LAT_MIN, "lat_max": LAT_MAX, "lon_min": LON_MIN, "lon_max": LON_MAX},
            "grid_shape": [int(len(lat)), int(len(lon))],
            "pixel_spacing_deg": 0.07,
            "arc7_model": {
                "sat_lat_deg": SAT_LAT_DEG,
                "sat_lon_deg": SAT_LON_DEG,
                "central_angle_deg": ARC7_THETA_DEG,
                "corridor_half_width_lon_deg": 0.5,
            },
            "primary_satellites_in_bbox_00Z": sat_counts,
            "control_days": CONTROL_DAYS,
            "event_day": EVENT_DAY,
            "n_hypothesis_tests": n_tests,
            "bonferroni_alpha": bonf_alpha,
            "any_anomaly_survives_placebo_bonferroni": any_significant,
            "any_post_00Z_emergence_anomaly_survives_bonferroni": any_post_event_bonf,
        },
        "corridor_cloud_state": corridor_cloud,
        "lat_profile_25S_40S": lat_profile,
        "placebo_controlled_tests": placebo_tests,
        "pre_event_2014_03_07_21Z_audit": pre_event_21z_audit,
    }


def main() -> int:
    base_dir = Path(__file__).resolve().parent
    results = run_analysis(base_dir)
    out_json = base_dir / "results.json"
    out_json.write_text(json.dumps(results, indent=2) + "\n")
    print(f"Wrote {out_json}")

    # Concise stdout summary
    print("\n=== 7TH ARC CORRIDOR CLOUD STATE (2014-03-08) ===")
    for cid, c in results["corridor_cloud_state"].items():
        s00 = c["2014-03-08_00Z"]
        s03 = c["2014-03-08_03Z"]
        s19 = c["2014-03-08_0019Z_interp"]
        print(
            f"{cid:22s} | 00Z: med={s00['ir_median_K']:6.2f}K clear={s00['clear_sky_frac']*100:5.1f}% "
            f"| 00:19Z est: clear={s19['clear_sky_frac']*100:5.1f}% "
            f"| 03Z: med={s03['ir_median_K']:6.2f}K clear={s03['clear_sky_frac']*100:5.1f}%"
        )

    print("\n=== 1-DEGREE LATITUDE PROFILE (00:19 UTC VISIBILITY) ===")
    for row in results["lat_profile_25S_40S"]:
        print(
            f"{row['lat_band']:10s} (lon {row['arc_lon']:5.2f}E) | "
            f"00Z={row['ir_median_00Z_K']:6.2f}K clear={row['clear_frac_00Z']*100:5.1f}% | "
            f"03Z={row['ir_median_03Z_K']:6.2f}K clear={row['clear_frac_03Z']*100:5.1f}% | "
            f"00:19Z={row['clear_frac_0019Z_est']*100:5.1f}% [{row['sky_class_0019Z']}]"
        )

    print("\n=== PLACEBO-CONTROLLED ANOMALY TESTS (Event vs 7 Controls) ===")
    for cid, tests in results["placebo_controlled_tests"].items():
        print(f"\n[{cid}]")
        for mname, r in tests.items():
            flag = " ***BONF***" if r["survives_bonferroni_005"] else (" *nom<0.05*" if r["nominal_p_lt_005"] else "")
            print(
                f"  {mname:24s}: ev={r['event']:+7.2f} | ctrl={r['ctrl_mean']:+7.2f}±{r['ctrl_std']:5.2f} "
                f"| z={r['z_score']:+5.2f} | p_t={r['p_student_t']:.4f} | p_emp={r['p_empirical']:.3f}{flag}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
