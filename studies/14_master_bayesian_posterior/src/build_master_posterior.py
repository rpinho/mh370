"""MH370 Wave 2 Worker 6: Master Multi-Physics Bayesian Posterior Integrator.
ZERO X/social posts, ZERO external emails/outreach, ZERO GitHub pushes, ZERO Zenodo uploads.

Synthesizes verified Wave 1 numerical likelihoods into a 2D
(latitude: 25.0S-40.0S in 0.25 deg bins [60 bins],
 cross-arc offset: -40 to +40 NM in 5 NM bins [16 bins], 960 cells total)
Master Bayesian Posterior under three transparent prior regimes:
  - Regime 1 (Zero-Loiter Autopilot): const_true_track from 18:25-18:40Z FMT + steep 00:19Z dive (sigma_cross = 10 NM)
  - Regime 2 (Late-FMT / Delay-Allowed): 0-35 min hold/late FMT before 19:41Z + steep 00:19Z dive (sigma_cross = 10 NM)
  - Regime 3 (Sensitivity Check - Glide/BER-Corruption Edge Case): Regime 2 lat prior + sigma_cross = 45 NM
    (plus R3b: Regime 1 lat prior + sigma_cross = 45 NM for full cross-check)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import rasterio
from pyproj import Geod
from rasterio.features import rasterize
from scipy.special import erf
from shapely.geometry import shape

# Allow importing Worker 4's exact SeventhArc, slope/relief, POD, and polygon loaders
SWARM_ROOT = Path("<LOCAL_DATA_DIR>")
W4_SRC = SWARM_ROOT / "04_oi2018_holidays" / "src"
if str(W4_SRC) not in sys.path:
    sys.path.insert(0, str(W4_SRC))

import audit_oi2018_holidays as w4  # noqa: E402

OUT_DIR = SWARM_ROOT / "14_master_bayesian_posterior"
DATA_DIR = OUT_DIR / "data"
GRID_CACHE_NPZ = DATA_DIR / "grid_2d_coverage_pod.npz"

W4_RESULTS = SWARM_ROOT / "04_oi2018_holidays" / "results.json"
W5_RESULTS = SWARM_ROOT / "05_bfo_ocxo_bayesian" / "results.json"
W6_RESULTS = SWARM_ROOT / "06_barnacle_sst_drift" / "results.json"
W8_RESULTS = SWARM_ROOT / "08_fuel_wind_envelope" / "results.json"

# Inmarsat-3F1 sub-satellite point at 00:19:29 UTC (Ashton et al. 2015 / Worker 6)
SAT_LAT_DEG = 1.58
SAT_LON_DEG = 64.53

EARTH_RADIUS_KM = 6371.0088
NM_TO_KM = 1.852
GEOD = Geod(ellps="WGS84")

# Exact 2D grid specification
LAT_EDGES = np.linspace(-25.0, -40.0, 61)  # 60 bins, 0.25 deg each: [-25.0, -25.25, ..., -40.0]
LAT_CENTERS = 0.5 * (LAT_EDGES[:-1] + LAT_EDGES[1:])  # [-25.125, -25.375, ..., -39.875]
N_LAT = len(LAT_CENTERS)

OFF_EDGES = np.linspace(-40.0, 40.0, 17)  # 16 bins, 5 NM each: [-40, -35, ..., +40]
OFF_CENTERS = 0.5 * (OFF_EDGES[:-1] + OFF_EDGES[1:])  # [-37.5, -32.5, ..., +37.5]
N_OFF = len(OFF_CENTERS)

# 15 tiles covering 25S..40S (note: S39_40 tile covers -40.01 to -38.99!)
TILES_15: List[Tuple[float, float, str]] = [
    (-26.0, -25.0, "S25_26"),
    (-27.0, -26.0, "S26_27"),
    (-28.0, -27.0, "S27_28"),
    (-29.0, -28.0, "S28_29"),
    (-30.0, -29.0, "S29_30"),
    (-31.0, -30.0, "S30_31"),
    (-32.0, -31.0, "S31_32"),
    (-33.0, -32.0, "S32_33"),
    (-34.0, -33.0, "S33_34"),
    (-35.0, -34.0, "S34_35"),
    (-36.0, -35.0, "S35_36"),
    (-37.0, -36.0, "S36_37"),
    (-38.0, -37.0, "S37_38"),
    (-39.0, -38.0, "S38_39"),
    (-40.0, -39.0, "S39_40"),
]


def great_circle_km(lat1: np.ndarray, lon1: np.ndarray, lat2: float, lon2: float) -> np.ndarray:
    """Vectorized spherical great-circle distance (km) from (lat1, lon1) to (lat2, lon2)."""
    p1 = np.radians(lat1)
    p2 = math.radians(lat2)
    dp = p1 - p2
    dl = np.radians(lon1 - lon2)
    a = np.sin(0.5 * dp) ** 2 + np.cos(p1) * math.cos(p2) * np.sin(0.5 * dl) ** 2
    return 2.0 * EARTH_RADIUS_KM * np.arcsin(np.clip(np.sqrt(a), 0.0, 1.0))


def signed_cross_arc_nm(arc: w4.SeventhArc, lat_2d: np.ndarray, lon_2d: np.ndarray) -> np.ndarray:
    """Signed cross-arc distance (NM): negative = NW/inside (toward Inmarsat-3F1), positive = SE/outside."""
    ecef = w4.latlon_to_ecef_km(lat_2d.ravel(), lon_2d.ravel())
    chord_km, idx = arc._tree.query(ecef, workers=-1)
    half_ratio = np.clip(chord_km / (2.0 * EARTH_RADIUS_KM), 0.0, 1.0)
    arc_km = 2.0 * EARTH_RADIUS_KM * np.arcsin(half_ratio)
    unsigned_nm = (arc_km / NM_TO_KM).reshape(lat_2d.shape)

    # Sign: compare range from Inmarsat-3F1 sub-satellite point vs nearest 7th-Arc point
    r_pt = great_circle_km(lat_2d, lon_2d, SAT_LAT_DEG, SAT_LON_DEG)
    near_lat = arc.dense_lat[idx].reshape(lat_2d.shape)
    near_lon = arc.dense_lon[idx].reshape(lat_2d.shape)
    r_arc = great_circle_km(near_lat, near_lon, SAT_LAT_DEG, SAT_LON_DEG)
    sign = np.where(r_pt >= r_arc, 1.0, -1.0)
    return sign * unsigned_nm


def load_geom_list(path: Path, filter_fn=None) -> List[Any]:
    data = json.load(path.open("r", encoding="utf-8"))
    geoms = []
    for feat in data.get("features", []):
        if filter_fn is None or filter_fn(feat):
            g = shape(feat["geometry"])
            if not g.is_empty:
                geoms.append(g)
    return geoms


def rasterize_geom_list(geoms: List[Any], shape_hw: Tuple[int, int], transform) -> np.ndarray:
    if not geoms:
        return np.zeros(shape_hw, dtype=bool)
    H, W = shape_hw
    x0, y0 = transform * (0, H)
    x1, y1 = transform * (W, 0)
    xmin, xmax = min(x0, x1), max(x0, x1)
    ymin, ymax = min(y0, y1), max(y0, y1)
    active = []
    for g in geoms:
        gx0, gy0, gx1, gy1 = g.bounds
        if gx1 >= xmin and gx0 <= xmax and gy1 >= ymin and gy0 <= ymax:
            active.append((g, 1))
    if not active:
        return np.zeros(shape_hw, dtype=bool)
    arr = rasterize(
        active,
        out_shape=shape_hw,
        transform=transform,
        fill=0,
        dtype="uint8",
        all_touched=False,
    )
    return arr.astype(bool)


def load_atsb_mask_fast(sector: str, shape_hw: Tuple[int, int], transform, deeptow_geoms: List[Any]) -> np.ndarray:
    mask = rasterize_geom_list(deeptow_geoms, shape_hw, transform)
    mosaic_path = w4.SONAR_RAW_DIR / f"mosaic5m_z10_{sector}.tif"
    if mosaic_path.exists():
        from rasterio.warp import Resampling, reproject
        with rasterio.open(mosaic_path) as mds:
            dst = np.zeros(shape_hw, dtype=np.uint8)
            reproject(
                source=rasterio.band(mds, 1),
                destination=dst,
                src_transform=mds.transform,
                src_crs=mds.crs,
                dst_transform=transform,
                dst_crs="EPSG:4326",
                resampling=Resampling.nearest,
            )
            mask = mask | (dst > 0)
    return mask


def build_or_load_2d_coverage_grid(force_rebuild: bool = False) -> Dict[str, np.ndarray]:
    """Build exact 60x16 2D coverage & terrain-degraded POD grid from Worker 4's real GMRT 200m + sonar layers."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if GRID_CACHE_NPZ.exists() and not force_rebuild:
        z = np.load(GRID_CACHE_NPZ)
        return {k: z[k] for k in z.files}

    arc = w4.SeventhArc(w4.DOC_KML)

    # Load Worker 4's exact vector coverage layers (raw geometry lists for fast exact rasterization)
    oi_covered_geoms = load_geom_list(
        w4.CODEX_OI_DIR / "oi-2018-coverage-traced.geojson",
        lambda f: f["properties"].get("kind") == "covered",
    )
    oi_sites_geoms = load_geom_list(w4.CODEX_OI_DIR / "oi-2018-sites.geojson")
    atsb_deeptow_geoms = load_geom_list(w4.SONAR_RAW_DIR / "phase2_sss_deeptow.geojson")

    # Accumulators on (60, 16)
    area_km2 = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    atsb_km2 = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    oi_km2 = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    oi_box_km2 = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    any_sonar_km2 = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    holiday_km2 = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    eff_cleared_km2 = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    slope_weighted = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    max_slope = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    depth_weighted = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    lat_weighted = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    lon_weighted = np.zeros((N_LAT, N_OFF), dtype=np.float64)

    for lat_s, lat_n, sector in TILES_15:
        tif_path = w4.BATHY_DIR / f"bathy_{sector}.tif"
        with rasterio.open(tif_path) as ds:
            z = ds.read(1).astype(np.float64)
            transform = ds.transform
            H, W = z.shape
            dlon_deg = abs(transform.a)
            dlat_deg = abs(transform.e)
            cols = np.arange(W) + 0.5
            rows = np.arange(H) + 0.5
            lon_1d = transform.c + cols * transform.a
            lat_1d = transform.f + rows * transform.e
            lon_2d, lat_2d = np.meshgrid(lon_1d, lat_1d)

        dy_km = dlat_deg * (math.pi / 180.0) * EARTH_RADIUS_KM
        dx_km_row = dlon_deg * (math.pi / 180.0) * EARTH_RADIUS_KM * np.cos(np.radians(lat_1d))
        pix_area = np.broadcast_to((dy_km * dx_km_row)[:, None], (H, W)).copy()

        s_nm = signed_cross_arc_nm(arc, lat_2d, lon_2d)
        in_tile = (
            (lat_2d >= lat_s)
            & (lat_2d < lat_n)
            & (s_nm >= -40.0)
            & (s_nm < 40.0)
        )
        if not np.any(in_tile):
            continue

        z_clean = w4.fill_border_nans_nearest(z)
        slope_deg, sigma_z_m, _ = w4.compute_slope_and_relief(z_clean, lat_1d, dlon_deg, dlat_deg)

        m_atsb = load_atsb_mask_fast(sector, (H, W), transform, atsb_deeptow_geoms)
        m_oi_cov = rasterize_geom_list(oi_covered_geoms, (H, W), transform)
        m_oi_box = rasterize_geom_list(oi_sites_geoms, (H, W), transform)
        m_any = m_atsb | m_oi_cov

        pod_atsb = w4.compute_effective_pod(slope_deg, sigma_z_m, "atsb_towfish")
        pod_oi = w4.compute_effective_pod(slope_deg, sigma_z_m, "hugin_auv")
        eff_pod = np.zeros((H, W), dtype=np.float64)
        only_atsb = m_atsb & (~m_oi_cov)
        only_oi = m_oi_cov & (~m_atsb)
        both_cov = m_atsb & m_oi_cov
        eff_pod[only_atsb] = pod_atsb[only_atsb]
        eff_pod[only_oi] = pod_oi[only_oi]
        eff_pod[both_cov] = 1.0 - (1.0 - pod_atsb[both_cov]) * (1.0 - pod_oi[both_cov])

        class_b = m_any & ((slope_deg > 15.0) | (sigma_z_m > 150.0) | (eff_pod < 0.50))

        # Vectorized binning into (60, 16)
        sel = in_tile
        lat_sel = lat_2d[sel]
        lon_sel = lon_2d[sel]
        s_sel = s_nm[sel]
        w_sel = pix_area[sel]

        # lat_idx: 0 is [-25.0, -25.25), ..., 59 is [-39.75, -40.0]
        i_lat = np.clip(np.floor((-25.0 - lat_sel) / 0.25).astype(int), 0, N_LAT - 1)
        # off_idx: 0 is [-40, -35), ..., 15 is [+35, +40)
        j_off = np.clip(np.floor((s_sel + 40.0) / 5.0).astype(int), 0, N_OFF - 1)
        flat_idx = i_lat * N_OFF + j_off
        n_cells = N_LAT * N_OFF

        area_km2 += np.bincount(flat_idx, weights=w_sel, minlength=n_cells).reshape(N_LAT, N_OFF)
        atsb_km2 += np.bincount(flat_idx, weights=w_sel * m_atsb[sel], minlength=n_cells).reshape(N_LAT, N_OFF)
        oi_km2 += np.bincount(flat_idx, weights=w_sel * m_oi_cov[sel], minlength=n_cells).reshape(N_LAT, N_OFF)
        oi_box_km2 += np.bincount(flat_idx, weights=w_sel * m_oi_box[sel], minlength=n_cells).reshape(N_LAT, N_OFF)
        any_sonar_km2 += np.bincount(flat_idx, weights=w_sel * m_any[sel], minlength=n_cells).reshape(N_LAT, N_OFF)
        holiday_km2 += np.bincount(flat_idx, weights=w_sel * class_b[sel], minlength=n_cells).reshape(N_LAT, N_OFF)
        eff_cleared_km2 += np.bincount(flat_idx, weights=w_sel * eff_pod[sel], minlength=n_cells).reshape(N_LAT, N_OFF)
        slope_weighted += np.bincount(flat_idx, weights=w_sel * slope_deg[sel], minlength=n_cells).reshape(N_LAT, N_OFF)
        depth_weighted += np.bincount(flat_idx, weights=w_sel * z_clean[sel], minlength=n_cells).reshape(N_LAT, N_OFF)
        lat_weighted += np.bincount(flat_idx, weights=w_sel * lat_sel, minlength=n_cells).reshape(N_LAT, N_OFF)
        lon_weighted += np.bincount(flat_idx, weights=w_sel * lon_sel, minlength=n_cells).reshape(N_LAT, N_OFF)

        # Max slope per cell
        ms_flat = max_slope.ravel()
        np.maximum.at(ms_flat, flat_idx, slope_deg[sel])
        max_slope = ms_flat.reshape(N_LAT, N_OFF)

    safe_area = np.maximum(area_km2, 1e-9)
    pod_eff = np.clip(eff_cleared_km2 / safe_area, 0.0, 1.0)
    atsb_frac = np.clip(atsb_km2 / safe_area, 0.0, 1.0)
    oi_frac = np.clip(oi_km2 / safe_area, 0.0, 1.0)
    oi_box_frac = np.clip(oi_box_km2 / safe_area, 0.0, 1.0)
    any_sonar_frac = np.clip(any_sonar_km2 / safe_area, 0.0, 1.0)
    holiday_frac = np.clip(holiday_km2 / safe_area, 0.0, 1.0)
    mean_slope_deg = slope_weighted / safe_area
    mean_depth_m = depth_weighted / safe_area
    cell_lat = np.where(area_km2 > 0, lat_weighted / safe_area, LAT_CENTERS[:, None])
    cell_lon = np.where(
        area_km2 > 0,
        lon_weighted / safe_area,
        np.array([arc.arc_lon_at_lat(float(la)) for la in LAT_CENTERS])[:, None],
    )

    grid = {
        "lat_edges": LAT_EDGES,
        "lat_centers": LAT_CENTERS,
        "off_edges": OFF_EDGES,
        "off_centers": OFF_CENTERS,
        "area_km2": area_km2,
        "pod_eff": pod_eff,
        "atsb_frac": atsb_frac,
        "oi_frac": oi_frac,
        "oi_box_frac": oi_box_frac,
        "any_sonar_frac": any_sonar_frac,
        "holiday_frac": holiday_frac,
        "mean_slope_deg": mean_slope_deg,
        "max_slope_deg": max_slope,
        "mean_depth_m": mean_depth_m,
        "cell_lat": cell_lat,
        "cell_lon": cell_lon,
    }
    np.savez_compressed(GRID_CACHE_NPZ, **grid)
    return grid


def gaussian_bin_probs(edges: np.ndarray, sigma: float, mu: float = 0.0) -> Tuple[np.ndarray, float]:
    """Exact Gaussian probability mass in each bin [edges[j], edges[j+1]], plus out-of-corridor tail fraction."""
    cdf = 0.5 * (1.0 + erf((edges - mu) / (sigma * math.sqrt(2.0))))
    bin_p = np.diff(cdf)
    in_corridor_mass = float(bin_p.sum())
    tail_outside = max(0.0, 1.0 - in_corridor_mass)
    return bin_p / in_corridor_mass, tail_outside


def load_drift_sst_likelihood(w6: Dict[str, Any], lat_centers: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Load Worker 6 joint Drift x Barnacle SST likelihood (advected_soda, lag14d, sigma=1.0C).

    Returns:
      - l_primary: A_soda_synoptic normalized over lat_centers
      - l_ensemble: equal-weighted 3-model physical ensemble (A_soda_synoptic + B_undrogued + A_gdp_clim)
    """
    arc_lats = np.array(w6["metadata"]["arc_lats"], dtype=np.float64)  # -25.0 down to -40.0
    # np.interp expects ascending x
    order = np.argsort(arc_lats)
    x_asc = arc_lats[order]

    joint = w6["sensitivity_grid"]["advected_soda"]["lag14d_sig1.0C"]["joint"]

    def interp_model(name: str) -> np.ndarray:
        p_raw = np.array(joint[name]["posterior"], dtype=np.float64)[order]
        log_p = np.log(np.maximum(p_raw, 1e-30))
        log_interp = np.interp(lat_centers, x_asc, log_p)
        p = np.exp(log_interp - np.max(log_interp))
        return p / p.sum()

    p_soda = interp_model("A_soda_synoptic")
    p_undrog = interp_model("B_undrogued")
    p_gdp = interp_model("A_gdp_clim")
    p_ens = (p_soda + p_undrog + p_gdp) / 3.0
    p_ens /= p_ens.sum()
    return p_soda, p_ens


def compute_flight_likelihood_regimes(
    w8: Dict[str, Any],
    lat_centers: np.ndarray,
    sigma_fuel_kg: float = 1000.0,
    max_delay_min_r2: float = 35.0,
    sigma_delay_edge_min: float = 5.0,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """Compute exact Regime 1 (Zero-Loiter) and Regime 2 (0-35 min Late-FMT) latitude likelihoods from Worker 8.

    Regime 1: Straight const_true_track from 18:25-18:40Z FMT.
      For each flight level FL in {290, 300, 320, 350, 370, 390, 400}, we combine Worker 8's
      const_mach sweep (M0.78..0.86) with target_latitude_audit (for FLs present there) to get
      smooth functions bto_chi2(lat), bfo_chi2(lat), fuel_margin_kg(lat), and marginalize equally
      over FL:
        L_R1(lat) = mean_FL exp(-0.5 * (bto_chi2 + bfo_chi2 + (fuel_margin_kg / sigma_fuel)^2))

    Regime 2: Allows a 0-35 min hold / late FMT before 19:41Z, then normal cruise (M0.82-0.84) to 00:19Z.
      Uses Worker 8's exact `est_loiter_min_if_m084(lat)` from `target_latitude_audit` (FL350):
        - When t_delay(lat) in [0, 35] min: delay burns the excess fuel (~100-108 kg/min) and reconciles
          intermediate BTO/BFO rings -> flat delay prior = 1.0 (zero penalty inside [0, 35] min).
        - Northward (t_delay > 35 min): smooth Gaussian roll-off exp(-0.5 * ((t_delay - 35) / 5)^2).
        - Southward (beyond 37.36S, where t_delay -> 0 and aircraft approaches zero-loiter Mach/fuel limit):
          smoothly matches the exact zero-loiter southern BTO/BFO/fuel-exhaustion cutoff from Regime 1!
    """
    # Deduplicate const_true_track const_mach sweep rows
    seen = set()
    by_fl: Dict[float, List[Dict[str, Any]]] = {}
    for r in w8["sweep_results"]:
        if r["mode"] == "const_true_track" and r["speed_mode"] == "const_mach":
            fl = float(r["fl_cmd"])
            key = (fl, float(r["mach_cmd"]))
            if key in seen:
                continue
            seen.add(key)
            by_fl.setdefault(fl, []).append(r)

    # Also pull target_latitude_audit northward points (lat > -36.5) per FL to anchor the northern BTO/fuel penalty
    audit_by_fl: Dict[float, List[Dict[str, Any]]] = {}
    for r in w8["target_latitude_audit"]:
        if r["mode"] == "const_true_track":
            fl = float(r["fl"])
            audit_by_fl.setdefault(fl, []).append(r)

    fl_list = sorted(by_fl.keys())
    fl_likes = []

    for fl in fl_list:
        pts: List[Tuple[float, float, float, float]] = []
        for r in by_fl[fl]:
            pts.append((
                float(r["lat_arc7"]),
                float(r["bto_chi2"]),
                float(r["bfo_chi2"]),
                float(r["fuel_margin_kg"]),
            ))
        # Append northern audit points (strictly north of the northernmost sweep point for this FL)
        northmost_sweep = max(p[0] for p in pts)
        for r in audit_by_fl.get(fl, []):
            la = float(r["target_lat"])
            if la > northmost_sweep + 0.15:
                pts.append((
                    la,
                    float(r["bto_chi2"]),
                    float(r["bfo_chi2"]),
                    float(r["fuel_margin_kg"]),
                ))
        pts.sort(key=lambda x: x[0])  # ascending lat (-42 -> -29)
        xs = np.array([p[0] for p in pts], dtype=np.float64)
        bto_c2 = np.array([p[1] for p in pts], dtype=np.float64)
        bfo_c2 = np.array([p[2] for p in pts], dtype=np.float64)
        fuel_m = np.array([p[3] for p in pts], dtype=np.float64)

        bto_i = np.interp(lat_centers, xs, bto_c2)
        bfo_i = np.interp(lat_centers, xs, bfo_c2)
        fuel_i = np.interp(lat_centers, xs, fuel_m)
        # Extrapolate northward penalty gently if north of -29S (linear increase in BTO chi2)
        north_mask = lat_centers > xs[-1]
        if np.any(north_mask):
            slope_bto = (bto_c2[-1] - bto_c2[-2]) / max(xs[-1] - xs[-2], 1e-6)
            bto_i[north_mask] = bto_c2[-1] + max(slope_bto, 0.0) * (lat_centers[north_mask] - xs[-1])

        tot_chi2 = bto_i + bfo_i + (fuel_i / sigma_fuel_kg) ** 2
        fl_likes.append(-0.5 * tot_chi2)

    fl_log_l = np.vstack(fl_likes)  # (n_fl, N_LAT)
    max_ll = float(np.max(fl_log_l))
    l_r1 = np.mean(np.exp(fl_log_l - max_ll), axis=0)
    l_r1 = np.maximum(l_r1, 1e-300)
    l_r1_norm = l_r1 / l_r1.sum()

    # Regime 2: Late-FMT / Delay-Allowed (0-35 min hold before 19:41Z)
    # Extract exact est_loiter_min_if_m084(lat) at FL350 from Worker 8 target_latitude_audit
    fl350_audit = sorted(
        [(float(r["target_lat"]), float(r["est_loiter_min_if_m084"]))
         for r in w8["target_latitude_audit"] if float(r["fl"]) == 350.0],
        key=lambda x: x[0],
    )
    a_lats = np.array([x[0] for x in fl350_audit], dtype=np.float64)
    a_loit = np.array([x[1] for x in fl350_audit], dtype=np.float64)

    # Linear fit/interpolation of required loiter minutes vs latitude (extends cleanly to -25S and -40S)
    # Between -38.5 (3.3 min) and -29.0 (72.2 min), slope is ~7.25 min/deg
    slope_north = (a_loit[-1] - a_loit[-2]) / (a_lats[-1] - a_lats[-2])
    t_delay = np.interp(lat_centers, a_lats, a_loit)
    north_m = lat_centers > a_lats[-1]
    t_delay[north_m] = a_loit[-1] + slope_north * (lat_centers[north_m] - a_lats[-1])
    south_m = lat_centers < a_lats[0]
    t_delay[south_m] = np.maximum(0.0, a_loit[0] + ((a_loit[1] - a_loit[0]) / (a_lats[1] - a_lats[0])) * (lat_centers[south_m] - a_lats[0]))

    # Northern delay gate: flat inside [0, max_delay_min_r2], Gaussian roll-off beyond max_delay_min_r2
    excess_delay = np.maximum(0.0, t_delay - max_delay_min_r2)
    l_delay_north = np.exp(-0.5 * (excess_delay / sigma_delay_edge_min) ** 2)

    # Southern fuel/BTO envelope: for lat < peak of R1 (~-38.4S), cannot fly faster than M0.86 / fuel limit
    # Use the exact normalized southern decay of Regime 1 south of its peak!
    r1_peak_idx = int(np.argmax(l_r1_norm))
    l_south_cutoff = np.ones_like(lat_centers)
    l_south_cutoff[r1_peak_idx:] = l_r1_norm[r1_peak_idx:] / l_r1_norm[r1_peak_idx]

    l_r2 = l_delay_north * l_south_cutoff
    l_r2 = np.maximum(l_r2, 1e-300)
    l_r2_norm = l_r2 / l_r2.sum()

    diag = {
        "r1_peak_lat_deg": round(float(lat_centers[r1_peak_idx]), 3),
        "r1_mean_lat_deg": round(float(np.sum(lat_centers * l_r1_norm)), 3),
        "r2_mean_lat_deg": round(float(np.sum(lat_centers * l_r2_norm)), 3),
        "r2_max_delay_min": max_delay_min_r2,
        "r2_sigma_delay_edge_min": sigma_delay_edge_min,
        "r2_lat_at_35min_delay_deg": round(float(np.interp(max_delay_min_r2, a_loit, a_lats)), 3),
        "sigma_fuel_kg": sigma_fuel_kg,
    }
    return l_r1_norm, l_r2_norm, diag


def classify_cell_search_status(
    any_sonar_frac: float,
    atsb_frac: float,
    oi_frac: float,
    holiday_frac: float,
    pod_eff: float,
) -> str:
    if any_sonar_frac < 0.05:
        return "Unsearched (Class A)"
    if any_sonar_frac < 0.85:
        src = "ATSB+OI" if (atsb_frac > 0.05 and oi_frac > 0.05) else ("OI-2018" if oi_frac > 0.05 else "ATSB")
        return f"Partially Searched ({src} {100*any_sonar_frac:.0f}%, gap {100*(1-any_sonar_frac):.0f}%)"
    src = "ATSB+OI" if (atsb_frac > 0.10 and oi_frac > 0.10) else ("OI-2018" if oi_frac > 0.10 else "ATSB")
    if holiday_frac >= 0.10 or pod_eff < 0.78:
        return f"Searched w/ Terrain Holidays ({src}, holiday {100*holiday_frac:.0f}%)"
    return f"Cleanly Searched ({src})"


def run_regime(
    name: str,
    description: str,
    l_drift_sst: np.ndarray,
    l_flight: np.ndarray,
    sigma_cross_nm: float,
    grid: Dict[str, np.ndarray],
) -> Dict[str, Any]:
    """Run exact 2D Bayesian prior -> search update -> residual posterior for one regime."""
    off_probs, out_of_corridor_tail = gaussian_bin_probs(OFF_EDGES, sigma=sigma_cross_nm, mu=0.0)

    # 1D latitude pre-search prior (normalized)
    lat_prior_unnorm = l_drift_sst * l_flight
    lat_prior = lat_prior_unnorm / lat_prior_unnorm.sum()

    # 2D pre-search prior (60 x 16), exact probability conservation
    p_prior_2d = np.outer(lat_prior, off_probs)
    p_prior_2d /= p_prior_2d.sum()

    # Exact Bayesian search update with Worker 4 terrain-degraded POD_eff(i, j)
    pod_eff = grid["pod_eff"]
    u_post_2d = p_prior_2d * (1.0 - pod_eff)
    p_unfound = float(u_post_2d.sum())
    p_cleared = float(1.0 - p_unfound)
    p_post_2d = u_post_2d / p_unfound

    # 1-degree latitude band summary (15 bands: 25S-26S .. 39S-40S)
    bands_1deg = []
    for b in range(15):
        i0, i1 = 4 * b, 4 * (b + 1)
        lat_n = -25.0 - b
        lat_s = -26.0 - b
        prior_band = float(p_prior_2d[i0:i1, :].sum())
        post_band = float(p_post_2d[i0:i1, :].sum())
        cleared_band = float((p_prior_2d[i0:i1, :] * pod_eff[i0:i1, :]).sum())
        eff_pod_prior_w = cleared_band / prior_band if prior_band > 1e-15 else 0.0
        bands_1deg.append({
            "band": f"{int(-lat_n)}S-{int(-lat_s)}S",
            "lat_n": lat_n,
            "lat_s": lat_s,
            "pre_search_prior": round(prior_band, 6),
            "prior_weighted_pod": round(eff_pod_prior_w, 4),
            "post_search_residual": round(post_band, 6),
            "shift_ratio": round(post_band / prior_band, 3) if prior_band > 1e-9 else None,
        })

    # Key forensic corridor summaries
    def band_sum(arr: np.ndarray, lat_hi: float, lat_lo: float) -> float:
        m = (LAT_CENTERS <= lat_hi) & (LAT_CENTERS >= lat_lo)
        return float(arr[m, :].sum())

    corridors = {
        "29.0S_30.0S": {
            "prior": round(band_sum(p_prior_2d, -29.0, -30.0), 5),
            "residual": round(band_sum(p_post_2d, -29.0, -30.0), 5),
        },
        "31.75S_32.25S_sofar": {
            "prior": round(band_sum(p_prior_2d, -31.75, -32.25), 5),
            "residual": round(band_sum(p_post_2d, -31.75, -32.25), 5),
        },
        "33.0S_34.0S": {
            "prior": round(band_sum(p_prior_2d, -33.0, -34.0), 5),
            "residual": round(band_sum(p_post_2d, -33.0, -34.0), 5),
        },
        "34.5S_35.75S_fork_a": {
            "prior": round(band_sum(p_prior_2d, -34.5, -35.75), 5),
            "residual": round(band_sum(p_post_2d, -34.5, -35.75), 5),
        },
        "37.0S_38.0S_atsb_north": {
            "prior": round(band_sum(p_prior_2d, -37.0, -38.0), 5),
            "residual": round(band_sum(p_post_2d, -37.0, -38.0), 5),
        },
        "38.0S_39.5S_south_envelope": {
            "prior": round(band_sum(p_prior_2d, -38.0, -39.5), 5),
            "residual": round(band_sum(p_post_2d, -38.0, -39.5), 5),
        },
    }

    # Rank all 960 cells by post-search residual posterior descending
    flat_order = np.argsort(p_post_2d.ravel())[::-1]
    top_cells = []
    cum_post = 0.0
    for rank_idx, flat_i in enumerate(flat_order[:15], start=1):
        i, j = divmod(int(flat_i), N_OFF)
        p_pr = float(p_prior_2d[i, j])
        p_po = float(p_post_2d[i, j])
        cum_post += p_po
        any_f = float(grid["any_sonar_frac"][i, j])
        atsb_f = float(grid["atsb_frac"][i, j])
        oi_f = float(grid["oi_frac"][i, j])
        hol_f = float(grid["holiday_frac"][i, j])
        pod_v = float(pod_eff[i, j])
        top_cells.append({
            "rank": rank_idx,
            "lat_idx": i,
            "off_idx": j,
            "lat_center_deg": round(float(grid["cell_lat"][i, j]), 4),
            "lon_center_deg": round(float(grid["cell_lon"][i, j]), 4),
            "lat_bin": [round(float(LAT_EDGES[i + 1]), 2), round(float(LAT_EDGES[i]), 2)],
            "offset_bin_nm": [float(OFF_EDGES[j]), float(OFF_EDGES[j + 1])],
            "offset_center_nm": float(OFF_CENTERS[j]),
            "area_km2": round(float(grid["area_km2"][i, j]), 1),
            "search_status": classify_cell_search_status(any_f, atsb_f, oi_f, hol_f, pod_v),
            "any_sonar_frac": round(any_f, 4),
            "atsb_frac": round(atsb_f, 4),
            "oi_frac": round(oi_f, 4),
            "holiday_frac": round(hol_f, 4),
            "pod_effective": round(pod_v, 4),
            "mean_slope_deg": round(float(grid["mean_slope_deg"][i, j]), 2),
            "max_slope_deg": round(float(grid["max_slope_deg"][i, j]), 2),
            "mean_depth_m": round(float(grid["mean_depth_m"][i, j]), 1),
            "pre_search_prior": round(p_pr, 6),
            "residual_posterior": round(p_po, 6),
            "cumulative_residual_posterior": round(cum_post, 6),
        })

    # Summary stats
    prior_mean_lat = float(np.sum(LAT_CENTERS * p_prior_2d.sum(axis=1)))
    post_mean_lat = float(np.sum(LAT_CENTERS * p_post_2d.sum(axis=1)))
    post_mean_abs_off = float(np.sum(np.abs(OFF_CENTERS) * p_post_2d.sum(axis=0)))
    unsearched_share_post = float(p_post_2d[grid["any_sonar_frac"] < 0.05].sum())
    partial_share_post = float(p_post_2d[(grid["any_sonar_frac"] >= 0.05) & (grid["any_sonar_frac"] < 0.85)].sum())
    searched_share_post = float(p_post_2d[grid["any_sonar_frac"] >= 0.85].sum())

    return {
        "name": name,
        "description": description,
        "sigma_cross_nm": sigma_cross_nm,
        "out_of_corridor_tail_frac": round(out_of_corridor_tail, 6),
        "p_unfound_in_corridor": round(p_unfound, 6),
        "p_cleared_by_2014_2018": round(p_cleared, 6),
        "prior_mean_lat_deg": round(prior_mean_lat, 3),
        "posterior_mean_lat_deg": round(post_mean_lat, 3),
        "posterior_mean_abs_offset_nm": round(post_mean_abs_off, 2),
        "residual_by_search_class": {
            "unsearched_lt5pct_cov": round(unsearched_share_post, 4),
            "partially_searched_5_85pct_cov": round(partial_share_post, 4),
            "searched_ge85pct_cov_incl_holidays": round(searched_share_post, 4),
        },
        "per_1deg_bands": bands_1deg,
        "target_corridors": corridors,
        "top_5_cells": top_cells[:5],
        "top_15_cells": top_cells,
        "arrays": {
            "p_prior_2d": p_prior_2d,
            "p_post_2d": p_post_2d,
            "lat_prior": lat_prior,
            "off_probs": off_probs,
        },
    }


def run_master_posterior(force_rebuild_grid: bool = False) -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    w4_res = json.loads(W4_RESULTS.read_text(encoding="utf-8"))
    w5_res = json.loads(W5_RESULTS.read_text(encoding="utf-8"))
    w6_res = json.loads(W6_RESULTS.read_text(encoding="utf-8"))
    w8_res = json.loads(W8_RESULTS.read_text(encoding="utf-8"))

    grid = build_or_load_2d_coverage_grid(force_rebuild=force_rebuild_grid)

    l_drift_soda, l_drift_ens = load_drift_sst_likelihood(w6_res, LAT_CENTERS)
    l_flight_r1, l_flight_r2, flight_diag = compute_flight_likelihood_regimes(w8_res, LAT_CENTERS)

    regimes_full = {
        "regime_1_zero_loiter": run_regime(
            name="Regime 1: Zero-Loiter Autopilot Prior",
            description="Straight const_true_track (18:25-18:40Z FMT) + real NCEP wind/fuel/BTO/BFO + Drift x Barnacle SST + steep 00:19Z dive (sigma_cross = 10 NM).",
            l_drift_sst=l_drift_soda,
            l_flight=l_flight_r1,
            sigma_cross_nm=10.0,
            grid=grid,
        ),
        "regime_2_late_fmt_delay": run_regime(
            name="Regime 2: Late-FMT / Delay-Allowed Prior (0-35 min)",
            description="Allows 0-35 min hold/late FMT before 19:41Z + real NCEP wind/fuel/BTO/BFO + Drift x Barnacle SST + steep 00:19Z dive (sigma_cross = 10 NM).",
            l_drift_sst=l_drift_soda,
            l_flight=l_flight_r2,
            sigma_cross_nm=10.0,
            grid=grid,
        ),
        "regime_3_glide_ber_edge": run_regime(
            name="Regime 3: Glide / BER-Corruption Edge Case (sigma_cross = 45 NM)",
            description="Sensitivity check if 00:19:37 -2 Hz BFO burst were corrupted (sigma_cross = 45 NM) paired with Regime 2 (0-35 min delay-allowed) latitude prior.",
            l_drift_sst=l_drift_soda,
            l_flight=l_flight_r2,
            sigma_cross_nm=45.0,
            grid=grid,
        ),
        "regime_3b_glide_zero_loiter": run_regime(
            name="Regime 3b: Glide Edge Case on Zero-Loiter (sigma_cross = 45 NM)",
            description="Sensitivity cross-check: sigma_cross = 45 NM paired with Regime 1 (Zero-Loiter) latitude prior.",
            l_drift_sst=l_drift_soda,
            l_flight=l_flight_r1,
            sigma_cross_nm=45.0,
            grid=grid,
        ),
        "sensitivity_r2_3model_drift_ens": run_regime(
            name="Sensitivity: Regime 2 with 3-Model Physical Drift Ensemble",
            description="Cross-check using equal-weighted (A_soda_synoptic + B_undrogued + A_gdp_clim) x Barnacle SST.",
            l_drift_sst=l_drift_ens,
            l_flight=l_flight_r2,
            sigma_cross_nm=10.0,
            grid=grid,
        ),
    }

    # Save full 2D posterior arrays to compressed NPZ for downstream plotting / inspection
    np.savez_compressed(
        DATA_DIR / "master_posteriors_2d.npz",
        lat_edges=LAT_EDGES,
        lat_centers=LAT_CENTERS,
        off_edges=OFF_EDGES,
        off_centers=OFF_CENTERS,
        pod_eff=grid["pod_eff"],
        r1_prior=regimes_full["regime_1_zero_loiter"]["arrays"]["p_prior_2d"],
        r1_post=regimes_full["regime_1_zero_loiter"]["arrays"]["p_post_2d"],
        r2_prior=regimes_full["regime_2_late_fmt_delay"]["arrays"]["p_prior_2d"],
        r2_post=regimes_full["regime_2_late_fmt_delay"]["arrays"]["p_post_2d"],
        r3_prior=regimes_full["regime_3_glide_ber_edge"]["arrays"]["p_prior_2d"],
        r3_post=regimes_full["regime_3_glide_ber_edge"]["arrays"]["p_post_2d"],
    )

    # Strip numpy arrays for JSON serialization
    regimes_json = {}
    for k, v in regimes_full.items():
        v_clean = {kk: vv for kk, vv in v.items() if kk != "arrays"}
        regimes_json[k] = v_clean

    # Grid verification vs Worker 4 (25S-39.5S = first 58 lat bins)
    area_25_395 = float(grid["area_km2"][:58, :].sum())
    cleared_25_395 = float((grid["area_km2"][:58, :] * grid["pod_eff"][:58, :]).sum())
    any_cov_25_395 = float((grid["area_km2"][:58, :] * grid["any_sonar_frac"][:58, :]).sum())
    w4_tot = w4_res["corridor_totals_25S_39_5S"]

    out = {
        "metadata": {
            "title": "MH370 Master Multi-Physics 2D Bayesian Posterior (25.0S-40.0S x +/-40 NM)",
            "social_media_policy": "no social-media posts about MH370 until the owner's go-ahead",
            "grid_spec": {
                "lat_min_deg": -40.0,
                "lat_max_deg": -25.0,
                "dlat_deg": 0.25,
                "n_lat_bins": N_LAT,
                "offset_min_nm": -40.0,
                "offset_max_nm": 40.0,
                "doffset_nm": 5.0,
                "n_offset_bins": N_OFF,
                "total_cells": N_LAT * N_OFF,
                "offset_sign_convention": "negative = inside/NW toward Inmarsat-3F1 (1.58N, 64.53E); positive = outside/SE beyond 7th Arc",
            },
            "inputs": {
                "worker_04_coverage_pod": str(W4_RESULTS),
                "worker_05_bfo_ocxo": str(W5_RESULTS),
                "worker_06_barnacle_sst_drift": str(W6_RESULTS),
                "worker_08_fuel_wind_envelope": str(W8_RESULTS),
            },
            "worker_05_dive_evidence": {
                "log10_BF_H1b_vs_H2_baseline": round(w5_res["bayesian_0019_baseline"]["bayes_factors"]["log10_BF_H1b_vs_H2"], 2),
                "log10_BF_H3_vs_H2_baseline": round(w5_res["bayesian_0019_baseline"]["bayes_factors"]["log10_BF_H3_vs_H2"], 2),
                "log10_BF_H1b_vs_H2_sigma30Hz": round(w5_res["df0_sensitivity_sweep"]["sigma_df0_30Hz"]["log10_BF_H1b_vs_H2"], 2),
            },
            "flight_model_diagnostics": flight_diag,
        },
        "grid_verification_vs_worker_04_25S_39_5S": {
            "grid_corridor_area_km2": round(area_25_395, 1),
            "worker_04_corridor_area_km2": w4_tot["corridor_area_km2"],
            "area_rel_diff_pct": round(100.0 * (area_25_395 - w4_tot["corridor_area_km2"]) / w4_tot["corridor_area_km2"], 3),
            "grid_any_sonar_covered_km2": round(any_cov_25_395, 1),
            "worker_04_any_sonar_covered_km2": w4_tot["any_sonar_covered_km2"],
            "grid_eff_cleared_km2": round(cleared_25_395, 1),
            "worker_04_eff_cleared_km2": w4_tot["eff_cleared_km2"],
            "cleared_rel_diff_pct": round(100.0 * (cleared_25_395 - w4_tot["eff_cleared_km2"]) / w4_tot["eff_cleared_km2"], 3),
            "full_25S_40S_corridor_area_km2": round(float(grid["area_km2"].sum()), 1),
            "full_25S_40S_eff_cleared_km2": round(float((grid["area_km2"] * grid["pod_eff"]).sum()), 1),
        },
        "regimes": regimes_json,
    }

    (OUT_DIR / "results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_master_posterior(force_rebuild_grid=False)
    gv = res["grid_verification_vs_worker_04_25S_39_5S"]
    print(f"Grid vs W4 (25S-39.5S): area diff = {gv['area_rel_diff_pct']:+.3f}%, cleared diff = {gv['cleared_rel_diff_pct']:+.3f}%")
    for rk in ["regime_1_zero_loiter", "regime_2_late_fmt_delay", "regime_3_glide_ber_edge"]:
        r = res["regimes"][rk]
        print(f"\n=== {r['name']} ===")
        print(f"  P_cleared = {100*r['p_cleared_by_2014_2018']:.2f}% | P_unfound = {100*r['p_unfound_in_corridor']:.2f}% | Mean lat: {r['prior_mean_lat_deg']:.2f} -> {r['posterior_mean_lat_deg']:.2f}")
        for c in r["top_5_cells"]:
            print(f"  #{c['rank']} ({c['lat_center_deg']:.3f}, {c['lon_center_deg']:.3f}) off={c['offset_center_nm']:+.1f} NM | POD={c['pod_effective']:.3f} | post={100*c['residual_posterior']:.2f}% | {c['search_status']}")
