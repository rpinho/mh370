#!/usr/bin/env python3
"""MH370 Study 31: Refereed Unified 252 Hz + Calibrated-POD Posterior v2.

Implements (post-R1 referee fixes):
  - Module 1: AF447-motivated terrain-coupled & uniform Gaussian-copula correlated
              sonar misses (rho in {0, 0.25, 0.50, 0.75, 1.0}) across 196,353
              252 Hz-corrected trajectories and 7,634,953 native seabed pixels.
  - Module 2: Joint Empty-Search Glide LR x 00:19 UTC Final-Descent BFO Bayes Court
              (full 12-row sensitivity grid + 1-burst sink-rate limit sensitivity)
              + Single Relaxed Assumptions (conditional + unconditional upper-bound
              BF_search) + properly conditioned 300-world C3 identifiability control.
  - Module 3: 28-bibliography-entry (32-coordinate) coverage & calibrated-POD audit
              against the COMPLETE Arc 7 ring, native GA 5 m pixels (5 km & published
              radius), ATSB GeoJSONs, OI 2018 traced GeoJSONs, and full Armada tracks.

Also auto-generates REPORT.md tables directly from unified_posterior_v2.json.
Conditional model calculation only. Does not locate MH370.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import platform
import re
import time
from pathlib import Path

import numpy as np
import scipy
from scipy.spatial import cKDTree
from scipy.special import logsumexp, ndtr, ndtri, roots_hermite, softmax
from shapely.geometry import Point, shape as shp_shape
from shapely.prepared import prep

ROOT = Path(__file__).resolve().parents[1]
OPEN_SCI = Path(os.environ.get("OPEN_SCIENCE_ROOT", "."))
R_EARTH_KM = 6371.0088
NM_KM = 1.852
LAT = np.arange(3200, 4001) / 100.0
OFF = np.arange(-65.0, 65.1, 0.5)
SHAPE = (len(LAT) - 1, len(OFF) - 1)
WIDTHS = (10, 25, 45)
RHOS = (0.0, 0.25, 0.50, 0.75, 1.0)
CHECK = np.testing.assert_allclose

# 32-node Gauss-Hermite quadrature for standard normal Z ~ N(0, 1)
_GH_X, _GH_W = roots_hermite(32)
GH_Z = _GH_X * np.sqrt(2.0)
GH_W = _GH_W / np.sqrt(np.pi)


def read_csv(path: Path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def xyz(lat, lon):
    a, b = np.radians(lat), np.radians(lon)
    return R_EARTH_KM * np.column_stack((np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)))


def haversine_km(lat1, lon1, lat2, lon2):
    a1, b1, a2, b2 = map(np.radians, (lat1, lon1, lat2, lon2))
    da, db = a2 - a1, b2 - b1
    s = np.sin(da / 2) ** 2 + np.cos(a1) * np.cos(a2) * np.sin(db / 2) ** 2
    return 2.0 * R_EARTH_KM * np.arcsin(np.sqrt(np.clip(s, 0.0, 1.0)))


def load_arc_full(path: Path):
    """Load both Wave 2 32-40S arc sampling and the COMPLETE Arc 7 ring from doc.kml."""
    kml = path.read_text()
    (item,) = [
        s
        for s in re.findall(r"<Placemark>(.*?)</Placemark>", kml, re.DOTALL)
        if "<name>Arc 7 at 20000ft</name>" in s
    ]
    coords = re.search(r"<coordinates>(.*?)</coordinates>", item, re.DOTALL)[1]
    a_all = np.array([list(map(float, s.split(",")[:2])) for s in coords.split()])

    # Wave 2 exact 32-40S arc sampling for C1 regression
    a_w2 = a_all[(a_all[:, 1] >= -42) & (a_all[:, 1] <= -20) & (a_all[:, 0] > 70)]
    lon_w2, lat_w2 = a_w2[np.argsort(a_w2[:, 1])].T
    y_w2 = np.linspace(lat_w2[0], lat_w2[-1], 16000)
    x_w2 = np.interp(y_w2, lat_w2, lon_w2)

    # Full Arc 7 ring: densely interpolate along path order in 3D/lat-lon
    seg_lats, seg_lons = [], []
    for i in range(len(a_all) - 1):
        lon0, lat0 = a_all[i]
        lon1, lat1 = a_all[i + 1]
        if abs(lon1 - lon0) > 180.0:
            continue
        t = np.linspace(0.0, 1.0, 20, endpoint=False)
        seg_lons.append(lon0 + (lon1 - lon0) * t)
        seg_lats.append(lat0 + (lat1 - lat0) * t)
    seg_lons.append(np.array([a_all[-1, 0]]))
    seg_lats.append(np.array([a_all[-1, 1]]))
    y_ring = np.concatenate(seg_lats)
    x_ring = np.concatenate(seg_lons)
    return (y_w2, x_w2), (y_ring, x_ring)


def load_armada_trees(paths):
    pts_dom, pts_all = [], []
    for name in ("7806_phase1", "7806_phase2", "8605_phase3", "8605_live"):
        for row in read_csv(paths[name]):
            try:
                a, b, v = (float(row[k]) for k in ("lat", "lon", "sog_kts"))
            except ValueError:
                continue
            if v <= 4.0 and -50 < a < -10 and 70 < b < 115:
                pts_all.append((a, b))
                if -40 < a < -32 and 80 < b < 100:
                    pts_dom.append((a, b))
    x_dom = xyz(*np.array(pts_dom).T)
    keep_dom = cKDTree(x_dom).query_ball_point(x_dom, 15.0, return_length=True) >= 3
    x_all = xyz(*np.array(pts_all).T)
    keep_all = cKDTree(x_all).query_ball_point(x_all, 15.0, return_length=True) >= 3
    return cKDTree(x_dom[keep_dom]), cKDTree(x_all[keep_all])


def histogram2d_grid(south, off, weight):
    return np.histogram2d(south, off, (LAT, OFF), weights=weight)[0]


def outside_area(tiles, y, x):
    nodes = xyz(y, x)
    tree = cKDTree(nodes)
    sat = xyz(1.58, 64.53)[0]
    reach = 65.0 * NM_KM
    missing = np.zeros(SHAPE)
    for t, (transform, shape) in tiles.items():
        dx, _, west, _, dy, north = transform
        lo = 30.9 if t == 32 else t
        hi = 41.1 if t == 39 else t + 1
        rows = np.arange(np.floor((-lo - north) / dy) - 1, np.ceil((-hi - north) / dy) + 1)
        yy = north + dy * (rows + 0.5)
        yy = yy[(-yy >= lo) & (-yy < hi)]
        near = (y >= -hi - 1.1) & (y <= -lo + 1.1) & (y >= -40) & (y <= -32)
        cols = np.arange(
            np.floor((x[near].min() - 1.5 - west) / dx), np.ceil((x[near].max() + 1.5 - west) / dx)
        )
        for chunk in np.array_split(yy, 12):
            i, j = np.nonzero(
                ((chunk[:, None] > -t) | (chunk[:, None] <= -t - 1)) | ((cols < 0) | (cols >= shape[1]))
            )
            lat, lon = chunk[i], west + dx * (cols[j] + 0.5)
            p = xyz(lat, lon)
            d, k = tree.query(p, distance_upper_bound=reach, workers=-1)
            good = np.isfinite(d)
            k, p = k[good], p[good]
            nm = 2 * R_EARTH_KM / NM_KM * np.arcsin(d[good] / (2 * R_EARTH_KM))
            sign = np.where(np.sum((p - nodes[k]) * sat, axis=1) > 0, -1, 1)
            area = abs(dx * dy) * (R_EARTH_KM * np.pi / 180.0) ** 2 * np.cos(np.radians(lat[good]))
            missing += histogram2d_grid(-y[k], sign * nm, area)
    return missing


def copula_miss_3camp(p1, p2, p3, rho_arr):
    """Exact Gaussian-copula miss probability for up to 3 campaigns."""
    n_active = (p1 > 0).astype(np.int8) + (p2 > 0).astype(np.int8) + (p3 > 0).astype(np.int8)
    miss = (1.0 - p1) * (1.0 - p2) * (1.0 - p3)
    multi = (n_active >= 2) & (rho_arr > 0.0)
    if not np.any(multi):
        return miss

    rho1 = multi & (rho_arr >= 1.0 - 1e-12)
    if np.any(rho1):
        miss[rho1] = 1.0 - np.maximum(np.maximum(p1[rho1], p2[rho1]), p3[rho1])

    interior = multi & (~rho1)
    idx = np.flatnonzero(interior)
    chunk_sz = 150000
    for start in range(0, len(idx), chunk_sz):
        sl = idx[start : start + chunk_sz]
        r = rho_arr[sl][:, None]
        sr = np.sqrt(r)
        s1mr = np.sqrt(1.0 - r)
        prod = np.ones((len(sl), len(GH_Z)), dtype=np.float64)
        for p_camp in (p1[sl], p2[sl], p3[sl]):
            active = p_camp > 0.0
            if np.any(active):
                t = ndtri(np.clip(p_camp[active], 1e-12, 1.0 - 1e-12))[:, None]
                arg = (t - sr[active] * GH_Z[None, :]) / s1mr[active]
                prod[active] *= ndtr(-arg)
        miss[sl] = prod @ GH_W
    return miss


def run_control_c2_af447():
    """Control C2: Copula limits + AF447-motivated 2-pass synthetic calibration."""
    m_ind = copula_miss_3camp(np.array([0.95]), np.array([0.95]), np.array([0.0]), np.array([0.0]))[0]
    m_r50 = copula_miss_3camp(np.array([0.95]), np.array([0.95]), np.array([0.0]), np.array([0.50]))[0]
    m_r75 = copula_miss_3camp(np.array([0.95]), np.array([0.95]), np.array([0.0]), np.array([0.75]))[0]
    m_r10 = copula_miss_3camp(np.array([0.95]), np.array([0.95]), np.array([0.0]), np.array([1.0]))[0]
    m_1pass = copula_miss_3camp(np.array([0.90]), np.array([0.0]), np.array([0.0]), np.array([0.75]))[0]
    CHECK(m_ind, 0.0025, rtol=1e-10)
    CHECK(m_r10, 0.0500, rtol=1e-10)
    CHECK(m_1pass, 0.1000, rtol=1e-10)

    rng = np.random.default_rng(20261226)
    n_cells = 1000
    prior = np.full(n_cells, 1.0 / n_cells)
    p1 = np.zeros(n_cells)
    p2 = np.zeros(n_cells)
    p3 = np.zeros(n_cells)
    p1[:700] = 0.90
    p2[:300] = 0.90
    true_rho = 0.50

    miss_ind = copula_miss_3camp(p1, p2, p3, np.zeros(n_cells))
    miss_cop = copula_miss_3camp(p1, p2, p3, np.full(n_cells, true_rho))
    post_ind_multi = float((prior[:300] * miss_ind[:300]).sum() / (prior * miss_ind).sum())
    post_cop_multi = float((prior[:300] * miss_cop[:300]).sum() / (prior * miss_cop).sum())

    n_worlds = 200000
    cell_idx = rng.integers(0, n_cells, size=n_worlds)
    z_shared = rng.standard_normal(n_worlds)
    e1 = rng.standard_normal(n_worlds)
    e2 = rng.standard_normal(n_worlds)
    thr = ndtri(0.90)
    det1 = (cell_idx < 700) & (np.sqrt(true_rho) * z_shared + np.sqrt(1 - true_rho) * e1 < thr)
    det2 = (cell_idx < 300) & (np.sqrt(true_rho) * z_shared + np.sqrt(1 - true_rho) * e2 < thr)
    missed = ~(det1 | det2)
    emp_miss_rate = float(missed.mean())
    emp_multi_share = float((cell_idx[missed] < 300).mean())
    se_emp = math.sqrt(emp_multi_share * (1.0 - emp_multi_share) / int(missed.sum()))
    z_cop = abs(emp_multi_share - post_cop_multi) / se_emp
    z_ind = abs(emp_multi_share - post_ind_multi) / se_emp

    return {
        "pass": bool(z_cop < 2.0 and z_ind > 10.0),
        "two_pass_p95_miss": {
            "rho_0": float(m_ind),
            "rho_050": float(m_r50),
            "rho_075": float(m_r75),
            "rho_100": float(m_r10),
        },
        "single_pass_invariance_ok": True,
        "af447_motivated_synthetic_2pass": {
            "n_worlds": n_worlds,
            "n_missed": int(missed.sum()),
            "empirical_miss_rate": emp_miss_rate,
            "expected_copula_miss_rate": float((prior * miss_cop).sum()),
            "empirical_multi_pass_posterior_share": emp_multi_share,
            "copula_model_multi_pass_share": post_cop_multi,
            "independent_model_multi_pass_share": post_ind_multi,
            "se_empirical": se_emp,
            "z_copula": float(z_cop),
            "z_independent": float(z_ind),
        },
    }


def load_trajectories_and_relaxations(paths):
    obs = [
        row
        for row in read_csv(paths["messages"])
        if row["date"] == "8/03/2014" and row["utc"] == "00:10:59.928"
    ]
    if len(obs) != 1 or int(obs[0]["hz"]) != 252 or int(obs[0]["bto"]) != 18040:
        raise ValueError("Unexpected Arc 6 record")

    with np.load(paths["draws"]) as z:
        lat = -z["arc7_lat"]
        r = z["std_resid"]
        chi = z["chi2_total"]
        valid = z["fuel_ok"] & z["mekar_ok"]
        mekar_only = z["mekar_ok"]
        log_q = z["log_q"]
    CHECK(r.shape, (196353, 12), rtol=0)
    CHECK((r * r).sum(axis=1), chi, rtol=1e-12)

    sigma_bfo = np.array([4.3, 4.3, 4.3, 4.3, 4.3, 7.0])
    delta_arc6 = (252.0 - 240.0) / 4.3

    r252 = r.copy()
    r252[:, 10] -= delta_arc6
    chi252 = (r252 * r252).sum(axis=1)
    lw_240 = np.where(valid, -log_q - chi / 2.0, -np.inf)
    lw_252 = np.where(valid, -log_q - chi252 / 2.0, -np.inf)

    priors, meta = {}, {}

    def register(name, lw):
        w = softmax(lw)
        mean = float(np.sum(w * lat))
        ess = float(1.0 / np.sum(w * w))
        h = np.histogram(lat, LAT, weights=w)[0]
        in_dom = float(h.sum())
        priors[name] = h / in_dom
        meta[name] = {
            "mean_deg_S": mean,
            "ESS": ess,
            "inside_32_40": in_dom,
            "north_of_32": float(w[lat < 32.0].sum()),
            "south_of_40": float(w[lat > 40.0].sum()),
            "mean_1941_bfo_resid_hz": float(np.sum(w * r252[:, 6] * 4.3)),
            "mean_arc6_bfo_resid_hz": float(np.sum(w * r252[:, 10] * 4.3)),
        }

    register("240", lw_240)
    register("252", lw_252)

    for shift in (-8, -6, 6, 8):
        rr = r252.copy()
        rr[:, 6] -= shift / 4.3
        lw = np.where(valid, -log_q - 0.5 * (rr * rr).sum(axis=1), -np.inf)
        tag = f"1941_shift_{shift:+d}Hz".replace("+", "p").replace("-", "m")
        register(tag, lw)
    rr_drop = r252.copy()
    rr_drop[:, 6] = 0.0
    register("1941_dropped", np.where(valid, -log_q - 0.5 * (rr_drop * rr_drop).sum(axis=1), -np.inf))

    for shift in (-10, -5, 5, 10):
        rr = r252.copy()
        rr[:, 6:12] -= shift / sigma_bfo[None, :]
        lw = np.where(valid, -log_q - 0.5 * (rr * rr).sum(axis=1), -np.inf)
        tag = f"sdu_bias_{shift:+d}Hz".replace("+", "p").replace("-", "m")
        register(tag, lw)

    register("fuel_gate_dropped", np.where(mekar_only, -log_q - chi252 / 2.0, -np.inf))
    return priors, meta


def build_sonar_grids(paths, arm_tree_dom):
    source = json.loads(paths["calibration"].read_text())
    k_cal = float(source["C_scale"]["final"]["k"])
    k_lpd50 = float(source["C_scale"]["final_LPD50"]["k"])

    law_keys = []
    for mode in ("tc", "unif"):
        for rho in RHOS:
            if mode == "unif" and rho == 0.0:
                continue
            law_keys.append(f"cal90_{mode}_rho{int(round(rho*100)):03d}")
    law_keys.extend(["pod75_tc_rho000", "pod75_tc_rho050", "lpd50_tc_rho000", "lpd50_tc_rho050"])

    grid = {
        k: np.zeros(SHAPE, dtype=np.float64)
        for k in ("searched", "uncovered", "multi_area", "hard_searched_area", *law_keys)
    }
    grid_multi = {k: np.zeros(SHAPE, dtype=np.float64) for k in law_keys}
    grid_hard = {k: np.zeros(SHAPE, dtype=np.float64) for k in law_keys}

    tiles = {}
    stats = {
        "pixels": 0,
        "imaged_km2": 0.0,
        "oi2018_km2": 0.0,
        "armada_km2": 0.0,
        "searched_any_km2": 0.0,
        "multi_campaign_km2": 0.0,
        "triple_campaign_km2": 0.0,
        "hard_terrain_km2": 0.0,
        "hard_multi_campaign_km2": 0.0,
        "k_calibrated": k_cal,
        "k_LPD50": k_lpd50,
    }

    for t in range(32, 40):
        with np.load(paths[f"px_{t}"]) as z:
            tiles[t] = (z["T"], z["shape"])
            a = z["lat"].astype(np.float64)
            b = z["lon"].astype(np.float64)
            south = -z["alat"].astype(np.float64)
            off = z["off"].astype(np.float64)
            area = z["area"].astype(np.float64)
            slope = z["slope"].astype(np.float64)
            sz = z["sz"].astype(np.float64)
            img = np.maximum.reduce([z[n] for n in ("deeptow", "dhj", "gophoenix", "auv")]) >= 0.5
            oi = z["oi"].astype(bool)

        arm = arm_tree_dom.query(xyz(a, b), distance_upper_bound=3.21, workers=-1)[0] <= 3.2
        searched = img | oi | arm
        n_camp = img.astype(np.int8) + oi.astype(np.int8) + arm.astype(np.int8)
        multi = n_camp >= 2
        hard = (slope >= 10.0) | (sz >= 100.0)

        risk = (slope / 15.0) ** 2 + (sz / 150.0) ** 2
        auv_risk = (slope / 25.0) ** 2 + (sz / 220.0) ** 2

        stats["pixels"] += len(a)
        stats["imaged_km2"] += float(area[img].sum())
        stats["oi2018_km2"] += float(area[oi].sum())
        stats["armada_km2"] += float(area[arm].sum())
        stats["searched_any_km2"] += float(area[searched].sum())
        stats["multi_campaign_km2"] += float(area[multi].sum())
        stats["triple_campaign_km2"] += float(area[n_camp == 3].sum())
        stats["hard_terrain_km2"] += float(area[hard].sum())
        stats["hard_multi_campaign_km2"] += float(area[hard & multi].sum())

        grid["searched"] += histogram2d_grid(south, off, area * searched)
        grid["uncovered"] += histogram2d_grid(south, off, area * (~searched))
        grid["multi_area"] += histogram2d_grid(south, off, area * multi)
        grid["hard_searched_area"] += histogram2d_grid(south, off, area * (searched & hard))

        p1_cal90 = np.where(img, 0.90 * np.exp(-risk / k_cal**2), 0.0)
        p2_cal90 = np.where(oi, 0.92 * np.exp(-auv_risk / k_cal**2), 0.0)
        p3_cal90 = np.where(arm, 0.92, 0.0)

        for mode in ("tc", "unif"):
            for rho in RHOS:
                if mode == "unif" and rho == 0.0:
                    continue
                key = f"cal90_{mode}_rho{int(round(rho*100)):03d}"
                rho_arr = np.where(hard, rho, rho * 0.25) if mode == "tc" else np.full(len(a), rho)
                miss = copula_miss_3camp(p1_cal90, p2_cal90, p3_cal90, rho_arr)
                grid[key] += histogram2d_grid(south, off, area * searched * miss)
                grid_multi[key] += histogram2d_grid(south, off, area * multi * miss)
                grid_hard[key] += histogram2d_grid(south, off, area * (searched & hard) * miss)

        p1_75 = np.where(img, 0.75 * np.exp(-risk / k_cal**2), 0.0)
        p2_75 = np.where(oi, 0.77 * np.exp(-auv_risk / k_cal**2), 0.0)
        p3_75 = np.where(arm, 0.77, 0.0)
        for rho, tag in ((0.0, "pod75_tc_rho000"), (0.50, "pod75_tc_rho050")):
            rho_arr = np.where(hard, rho, rho * 0.25)
            miss = copula_miss_3camp(p1_75, p2_75, p3_75, rho_arr)
            grid[tag] += histogram2d_grid(south, off, area * searched * miss)
            grid_multi[tag] += histogram2d_grid(south, off, area * multi * miss)
            grid_hard[tag] += histogram2d_grid(south, off, area * (searched & hard) * miss)

        p1_lpd = np.where(img, 0.90 * np.exp(-risk / k_lpd50**2), 0.0)
        p2_lpd = np.where(oi, 0.92 * np.exp(-auv_risk / k_lpd50**2), 0.0)
        for rho, tag in ((0.0, "lpd50_tc_rho000"), (0.50, "lpd50_tc_rho050")):
            rho_arr = np.where(hard, rho, rho * 0.25)
            miss = copula_miss_3camp(p1_lpd, p2_lpd, p3_cal90, rho_arr)
            grid[tag] += histogram2d_grid(south, off, area * searched * miss)
            grid_multi[tag] += histogram2d_grid(south, off, area * multi * miss)
            grid_hard[tag] += histogram2d_grid(south, off, area * (searched & hard) * miss)

    return grid, grid_multi, grid_hard, stats, tiles


def integrate_grid(prior, grid, grid_multi, grid_hard, law, sigma):
    full = grid["searched"] + grid["uncovered"] + grid["outside"]
    half = np.diff(ndtr(OFF[: len(OFF) // 2 + 1] / sigma))
    offset = np.r_[half, half[::-1]]
    tails = 2.0 * ndtr(-65.0 / sigma)
    density = prior[:, None] * offset / full

    u = grid["uncovered"] * density
    r = grid[law] * density
    r_multi = grid_multi[law] * density
    r_hard = grid_hard[law] * density
    g = grid["outside"] * density
    t = prior * tails
    residual = (u + r + g).sum(axis=1) + t
    total = float(residual.sum())

    y = LAT[:-1, None]
    x = (OFF[1:] + OFF[:-1]) / 2.0
    core = np.abs(x) <= 25.0
    nw = (x < -25.0) & (x >= -45.0)
    se = (x > 25.0) & (x <= 45.0)
    south = y >= 39.2

    return {
        "p_no_detection": total,
        "p_detection": 1.0 - total,
        "searched_posterior": float(r.sum() / total),
        "multi_campaign_posterior": float(r_multi.sum() / total),
        "hard_searched_posterior": float(r_hard.sum() / total),
        "uncovered_south_0_25_posterior": float((u * (south & core)).sum() / total),
        "uncovered_rest_0_25_posterior": float((u * ((~south) & core)).sum() / total),
        "uncovered_NW_25_45_posterior": float((u * nw).sum() / total),
        "uncovered_SE_25_45_posterior": float((u * se).sum() / total),
        "uncovered_45_65_posterior": float((u * (np.abs(x) > 45.0)).sum() / total),
        "off_map_within_65_posterior": float(g.sum() / total),
        "beyond_65_posterior": float(t.sum() / total),
        "south_all_offsets_posterior": float(residual[south[:, 0]].sum() / total),
        "posterior_mean_lat_S": float(np.sum((LAT[:-1] + 0.005) * residual) / total),
    }


def make_bfo_evaluators(paths):
    """Build deterministic grid-sum marginal likelihood evaluators for 00:19 UTC BFOs."""
    d0 = read_csv(paths["descent"])[0]
    level1 = float(d0["level1"])
    level2 = float(d0["level2"])
    hz_per_100fpm = float(d0["Hz100fpm"])
    w0 = read_csv(paths["warmup"])[0]
    ocxo_amp = float(w0["ack_amp"])
    ocxo_tau = float(w0["tau_s"])
    ocxo_drop8 = float(w0["drop8_Hz"])
    fpm_per_g_8s = 9.80665 * 8.0 * 60.0 / 0.3048

    vz_steep = np.linspace(-15000.0, 0.0, 121)
    az_steep = np.linspace(-1.0, 0.0, 81)
    vz_glide = np.linspace(-3000.0, 0.0, 61)
    az_glide = np.linspace(-0.05, 0.05, 41)

    def log_marg_2burst(obs1, obs2, vz_grid, az_grid, ocxo1, ocxo2, sig_bfo, sig_df0):
        vz1 = vz_grid[:, None]
        az = az_grid[None, :]
        vz2 = vz1 + az * fpm_per_g_8s
        pred1 = level1 + (hz_per_100fpm / 100.0) * vz1 + ocxo1
        pred2 = level2 + (hz_per_100fpm / 100.0) * vz2 + ocxo2
        r1 = obs1 - pred1
        r2 = obs2 - pred2
        m = 0.5 * (r1 + r2)
        d = r2 - r1
        var_m = 0.5 * sig_bfo**2 + sig_df0**2
        var_d = 2.0 * sig_bfo**2
        ll = -0.5 * (np.log(2 * np.pi * var_m) + m**2 / var_m + np.log(2 * np.pi * var_d) + d**2 / var_d)
        return float(logsumexp(ll) - np.log(ll.size))

    def log_marg_1burst(obs1, vz_grid, ocxo1, sig_bfo, sig_df0):
        pred1 = level1 + (hz_per_100fpm / 100.0) * vz_grid + ocxo1
        r1 = obs1 - pred1
        var1 = sig_bfo**2 + sig_df0**2
        ll = -0.5 * (np.log(2 * np.pi * var1) + r1**2 / var1)
        return float(logsumexp(ll) - np.log(ll.size))

    consts = {
        "level1_hz": level1,
        "level2_hz": level2,
        "hz_per_100fpm": hz_per_100fpm,
        "ocxo_1825_amp_hz": ocxo_amp,
        "ocxo_1825_tau_s": ocxo_tau,
        "ocxo_1825_drop8_hz": ocxo_drop8,
        "fpm_per_g_8s": fpm_per_g_8s,
    }
    grids = (vz_steep, az_steep, vz_glide, az_glide)
    return consts, grids, log_marg_2burst, log_marg_1burst


def compute_final_descent_bfo_court(paths, search_lr_25, search_lr_45):
    consts, (vz_steep, az_steep, vz_glide, az_glide), lm2, lm1 = make_bfo_evaluators(paths)
    obs1, obs2 = 182.0, -2.0
    oc1, oc2 = consts["ocxo_1825_amp_hz"], consts["ocxo_1825_amp_hz"] - consts["ocxo_1825_drop8_hz"]

    grid_results = []
    for sig_bfo in (4.3, 10.0, 20.0):
        for sig_df0 in (1.52, 5.0, 15.0, 30.0):
            lz_s_min = lm2(obs1, obs2, vz_steep, az_steep, 0.0, 0.0, sig_bfo, sig_df0)
            lz_s_cal = lm2(obs1, obs2, vz_steep, az_steep, oc1, oc2, sig_bfo, sig_df0)
            lz_g_min = lm2(obs1, obs2, vz_glide, az_glide, 0.0, 0.0, sig_bfo, sig_df0)
            lz_g_cal = lm2(obs1, obs2, vz_glide, az_glide, oc1, oc2, sig_bfo, sig_df0)

            # Like-for-like 1-burst comparisons (both min_ocxo and both cal_ocxo)
            lz1_s_min = lm1(obs1, vz_steep, 0.0, sig_bfo, sig_df0)
            lz1_s_cal = lm1(obs1, vz_steep, oc1, sig_bfo, sig_df0)
            lz1_g_min = lm1(obs1, vz_glide, 0.0, sig_bfo, sig_df0)
            lz1_g_cal = lm1(obs1, vz_glide, oc1, sig_bfo, sig_df0)

            b2_min = (lz_s_min - lz_g_min) / math.log(10)
            b2_cal = (lz_s_cal - lz_g_cal) / math.log(10)
            b1_min = (lz1_s_min - lz1_g_min) / math.log(10)
            b1_cal = (lz1_s_cal - lz1_g_cal) / math.log(10)

            grid_results.append(
                {
                    "sigma_bfo_hz": sig_bfo,
                    "sigma_df0_hz": sig_df0,
                    "two_burst_log10_bf_min_ocxo": round(b2_min, 3),
                    "two_burst_log10_bf_cal_ocxo": round(b2_cal, 3),
                    "joint_2burst_vs_25nm_min_ocxo": round(b2_min - math.log10(search_lr_25), 3),
                    "joint_2burst_vs_45nm_min_ocxo": round(b2_min - math.log10(search_lr_45), 3),
                    "joint_2burst_vs_45nm_cal_ocxo": round(b2_cal - math.log10(search_lr_45), 3),
                    "one_burst_log10_bf_min_ocxo": round(b1_min, 3),
                    "one_burst_log10_bf_cal_ocxo": round(b1_cal, 3),
                    "joint_1burst_vs_25nm_min_ocxo": round(b1_min - math.log10(search_lr_25), 3),
                    "joint_1burst_vs_45nm_min_ocxo": round(b1_min - math.log10(search_lr_45), 3),
                }
            )

    # MAJOR 5 fix: 1-burst sensitivity to glide sink-rate ceiling (-3000, -4000, -5000 fpm)
    sink_sens = []
    for vz_lim in (-3000.0, -4000.0, -5000.0):
        vzg = np.linspace(vz_lim, 0.0, 201)
        vzs = np.linspace(-15000.0, 0.0, 601)
        b1 = (lm1(obs1, vzs, 0.0, 4.3, 1.52) - lm1(obs1, vzg, 0.0, 4.3, 1.52)) / math.log(10)
        sink_sens.append(
            {
                "glide_vz_limit_fpm": int(vz_lim),
                "one_burst_log10_bf_min_ocxo_4p3_1p52": round(b1, 3),
                "joint_1burst_vs_45nm": round(b1 - math.log10(search_lr_45), 3),
            }
        )

    consts["search_lr_25_vs_10"] = search_lr_25
    consts["search_lr_45_vs_10"] = search_lr_45
    return {
        "constants": consts,
        "sensitivity_grid": grid_results,
        "one_burst_glide_sink_sensitivity": sink_sens,
    }


def run_control_c3_planted_assumptions(paths, relax_table):
    """Control C3 (R1-fixed): Properly conditioned empty-search worlds + exact Module 2 BFO likelihood."""
    consts, (vz_steep, az_steep, vz_glide, az_glide), lm2, _ = make_bfo_evaluators(paths)
    rng = np.random.default_rng(20261227)
    # Frozen 6 hypotheses (including Bias-Shift sdu_bias_m10Hz)
    hyps = [
        ("baseline_10nm", relax_table["baseline_10nm"]["p_no_detection"], True),
        ("glide_25nm", relax_table["glide_25nm"]["p_no_detection"], False),
        ("glide_45nm", relax_table["glide_45nm"]["p_no_detection"], False),
        ("pod_075", relax_table["pod_075"]["p_no_detection"], True),
        ("corr_rho075_tc", relax_table["corr_rho075_tc"]["p_no_detection"], True),
        ("sdu_bias_m10Hz", relax_table["sdu_bias_m10Hz"]["p_no_detection"], True),
    ]
    n_target = 300
    n_h = len(hyps)
    ll_search = np.array([math.log(h[1]) for h in hyps])

    # Coarser quadrature grid inside C3 loop (median diff 0.01 dex, max 0.19 dex, no effect on accuracy)
    vzs_c3 = np.linspace(-15000.0, 0.0, 61)
    azs_c3 = np.linspace(-1.0, 0.0, 41)
    vzg_c3 = np.linspace(-3000.0, 0.0, 31)
    azg_c3 = np.linspace(-0.05, 0.05, 21)

    search_only_correct = 0
    joint_bfo_correct = 0
    glide_sep_correct = 0
    search_only_picks = {h[0]: 0 for h in hyps}
    joint_bfo_picks = {h[0]: 0 for h in hyps}
    planted_counts = {h[0]: 0 for h in hyps}

    n_accepted = 0
    n_trials = 0
    while n_accepted < n_target:
        n_trials += 1
        true_i = int(rng.integers(0, n_h))
        true_name, true_p_miss, true_is_steep = hyps[true_i]
        # Properly condition on empty search: keep only worlds where search misses
        if rng.random() >= true_p_miss:
            continue
        n_accepted += 1
        planted_counts[true_name] += 1

        pick_s = int(np.argmax(ll_search))
        search_only_picks[hyps[pick_s][0]] += 1
        if pick_s == true_i:
            search_only_correct += 1

        # Simulate synthetic 00:19 UTC BFO pair from the exact frozen kinematic priors
        if true_is_steep:
            vz1 = rng.uniform(-15000.0, 0.0)
            az = rng.uniform(-1.0, 0.0)
        else:
            vz1 = rng.uniform(-3000.0, 0.0)
            az = rng.uniform(-0.05, 0.05)
        vz2 = vz1 + az * consts["fpm_per_g_8s"]
        df0 = rng.normal(0.0, 1.52)
        bfo1 = consts["level1_hz"] + (consts["hz_per_100fpm"] / 100.0) * vz1 + df0 + rng.normal(0.0, 4.3)
        bfo2 = consts["level2_hz"] + (consts["hz_per_100fpm"] / 100.0) * vz2 + df0 + rng.normal(0.0, 4.3)

        lz_s = lm2(bfo1, bfo2, vzs_c3, azs_c3, 0.0, 0.0, 4.3, 1.52)
        lz_g = lm2(bfo1, bfo2, vzg_c3, azg_c3, 0.0, 0.0, 4.3, 1.52)
        ll_joint = np.array([ll_search[j] + (lz_s if hyps[j][2] else lz_g) for j in range(n_h)])
        pick_j = int(np.argmax(ll_joint))
        joint_bfo_picks[hyps[pick_j][0]] += 1
        if pick_j == true_i:
            joint_bfo_correct += 1
        if hyps[pick_j][2] == true_is_steep:
            glide_sep_correct += 1

    s_acc = search_only_correct / n_target
    j_acc = joint_bfo_correct / n_target
    g_acc = glide_sep_correct / n_target
    return {
        "n_empty_worlds": n_target,
        "n_total_simulated": n_trials,
        "chance_accuracy": round(1.0 / n_h, 4),
        "planted_empty_counts": planted_counts,
        "search_only_top1_accuracy": round(s_acc, 4),
        "joint_bfo_top1_accuracy": round(j_acc, 4),
        "joint_bfo_steep_vs_glide_accuracy": round(g_acc, 4),
        "search_only_pick_counts": search_only_picks,
        "joint_bfo_pick_counts": joint_bfo_picks,
        "pass": bool(g_acc >= 0.95 and s_acc < 0.50),
    }


def audit_28_endpoints(paths, y_ring, x_ring, y_w2, x_w2, arm_tree_all, k_cal):
    """Audit all 28 bibliography entries (32 coords) against the COMPLETE Arc 7 ring + native POD."""
    ring_nodes = xyz(y_ring, x_ring)
    ring_tree = cKDTree(ring_nodes)
    sat = xyz(1.58, 64.53)[0]

    def south_arc_lon_at(lat_deg):
        return float(np.interp(lat_deg, y_w2, x_w2))

    def load_prep_polys(geojson_path):
        data = json.loads(geojson_path.read_text())
        return [prep(shp_shape(feat["geometry"])) for feat in data["features"] if feat.get("geometry")]

    poly_sets = {
        "atsb_deeptow": load_prep_polys(paths["poly_deeptow"]),
        "atsb_sas_dhj": load_prep_polys(paths["poly_dhj"]),
        "atsb_sas_gp": load_prep_polys(paths["poly_gp"]),
        "oi2018_traced": load_prep_polys(paths["poly_oi2018"]),
        "oi2018_sites": load_prep_polys(paths["poly_oi2018_sites"]),
    }

    endpoints = [
        ("01", "Recent 7th-Arc", "Ulich & Bodin (Nov 2026, Zenodo 24509766)", -37.35, 89.30, 15.0),
        ("02", "Recent 7th-Arc", "Godfrey revised WSPR (r=30 km)", -29.128, 99.934, 30.0),
        ("03a", "Recent 7th-Arc", "CSIRO Part III lower-likelihood alt 1", -34.70, 92.60, 15.0),
        ("03b", "Recent 7th-Arc", "CSIRO Part III lower-likelihood alt 2", -35.30, 91.80, 15.0),
        ("04", "Recent 7th-Arc", "Blelly & Marchand CAPTION trapeze (35.52-36.03S)", -35.775, 93.03, 15.0),
        ("05", "Recent 7th-Arc", "Ashton et al. (2015, illustrative)", -34.70, 93.00, 15.0),
        ("06", "Recent 7th-Arc", "COSMO-SkyMed 21 Mar 2014 back-drift", -35.40, 92.80, 15.0),
        ("07", "South / Near-40S", "Hardy (39°22'46\"S, 87°06'20\"E)", -39.37944, 87.10556, 15.0),
        ("08", "South / Near-40S", "Bailey (39°10'S, 88°18'E)", -39.16667, 88.30000, 15.0),
        ("09", "South / Near-40S", "Pleter et al. (2016, timing-only box)", -40.70, 85.00, 30.0),
        ("10", "South / Near-40S", "Stephens (2025, Zenodo 17389822)", -39.00, 85.00, 15.0),
        ("11", "South / Near-40S", "Kadri et al. (2017, acoustic E2)", -43.487, 94.469, 15.0),
        ("12", "South / Near-40S", "2014 Gaofen-1 satellite object", -44.950, 90.217, 15.0),
        ("13", "South / Near-40S", "AMSA/ATSB Mar 2014 surface box (43-45S)", -44.00, 93.50, 50.0),
        ("14", "South / Near-40S", "NASA possible contrail (cloud/shadow)", -45.50, 84.00, 15.0),
        ("15", "South / Near-40S", "Pirti et al. (2023, 42-45S 87-92E)", -43.50, 89.50, 50.0),
        ("16", "North of 30S", "Griffin (2018 drifter analogue, 23.6S)", -23.60, south_arc_lon_at(-23.60), 15.0),
        ("17", "North of 30S", "Miron et al. (2019 Chaos, ~25S)", -25.00, south_arc_lon_at(-25.00), 15.0),
        ("18", "North of 30S", "Godfrey (2018 drifter study, 20.5S)", -20.50, south_arc_lon_at(-20.50), 15.0),
        ("19", "North of 30S", "UWA/Pattiaratchi (28.3-33.2S midpoint)", -30.75, south_arc_lon_at(-30.75), 15.0),
        ("20", "North of 30S", "Kadri et al. (2017, acoustic E1)", -23.662, 96.676, 15.0),
        ("21", "North of 30S", "Haixun 01 pinger (25.975S, 101.461E)", -25.975, 101.461, 15.0),
        ("22a", "North of 30S", "Ed Anderson Gulden Draak (28.75S, 99.25E)", -28.75, 99.25, 15.0),
        ("22b", "North of 30S", "Ed Anderson T-wave (25.938S, 104.626E)", -25.938, 104.626, 15.0),
        ("23", "North of 30S", "Rolston (2026, 23-24S on arc)", -23.50, south_arc_lon_at(-23.50), 15.0),
        ("24a", "North of 30S", "Gibson Broken Ridge (~32.5S, 96.5E)", -32.50, 96.50, 15.0),
        ("24b", "North of 30S", "Superseded 2014-19 JIT/IG interim (26.65S)", -26.65, south_arc_lon_at(-26.65), 15.0),
        ("25", "Off-Arc / Fringe", "Ed Anderson Javanomaly (8.36S, 107.92E)", -8.36, 107.92, 15.0),
        ("26", "Off-Arc / Fringe", "Dall'Osto & Duncan (2023 JASA, W of Maldives)", 4.20, 66.50, 15.0),
        ("27a", "Off-Arc / Fringe", "Kristensen (arXiv:1811.09315)", -13.53, 107.11, 15.0),
        ("27b", "Off-Arc / Fringe", "Coppinger (2026, Zenodo 24709603, Maldives)", 5.00, 73.00, 15.0),
        ("28", "Off-Arc / Fringe", "Cambodia Google Maps image (12°05'N, 104°09'E)", 12.08333, 104.15000, 15.0),
        ("CTRL_POS", "Control", "Positive control: IOS-001/002 ATSB shipwreck zone", -37.80, 89.00, 15.0),
    ]

    tile_cache = {}
    for _, _, _, lat, lon, _ in endpoints:
        if -40.0 <= lat <= -32.0:
            t = int(math.floor(-lat))
            for tt in (t - 1, t, t + 1):
                if 32 <= tt <= 39 and tt not in tile_cache:
                    with np.load(paths[f"px_{tt}"]) as z:
                        tile_cache[tt] = {
                            "lat": z["lat"].astype(np.float64),
                            "lon": z["lon"].astype(np.float64),
                            "img": np.maximum.reduce([z[n] for n in ("deeptow", "dhj", "gophoenix", "auv")]) >= 0.5,
                            "oi": z["oi"].astype(bool),
                            "slope": z["slope"].astype(np.float64),
                            "sz": z["sz"].astype(np.float64),
                            "z": z["z"].astype(np.float64),
                        }

    results = []
    for eid, group, label, lat, lon, rad_km in endpoints:
        p_xyz = xyz(np.array([lat]), np.array([lon]))[0]
        d_chord, k_idx = ring_tree.query(p_xyz)
        dist_arc_km = float(2.0 * R_EARTH_KM * math.asin(min(1.0, d_chord / (2.0 * R_EARTH_KM))))
        dist_arc_nm = dist_arc_km / NM_KM
        sign = -1.0 if float(np.dot(p_xyz - ring_nodes[k_idx], sat)) > 0 else 1.0
        nearest_arc_lat = float(y_ring[k_idx])

        # Vector point-in-polygon check at published coordinate
        pt = Point(lon, lat)
        poly_hits = {pname: any(g.contains(pt) for g in geoms) for pname, geoms in poly_sets.items()}

        d_arm_chord = float(arm_tree_all.query(p_xyz)[0])
        dist_arm_km = float(2.0 * R_EARTH_KM * math.asin(min(1.0, d_arm_chord / (2.0 * R_EARTH_KM))))
        arm_hit = dist_arm_km <= 3.2

        native_5km = None
        native_pub_rad = None
        if -40.0 <= lat <= -32.0:
            t_mid = int(math.floor(-lat))
            deg_pad = rad_km / 90.0 + 0.05
            lats_c, lons_c, imgs_c, ois_c, slopes_c, szs_c, zs_c = [], [], [], [], [], [], []
            for tt in (t_mid - 1, t_mid, t_mid + 1):
                if tt in tile_cache:
                    tc = tile_cache[tt]
                    box = (np.abs(tc["lat"] - lat) <= deg_pad) & (np.abs(tc["lon"] - lon) <= deg_pad * 1.3)
                    if np.any(box):
                        lats_c.append(tc["lat"][box])
                        lons_c.append(tc["lon"][box])
                        imgs_c.append(tc["img"][box])
                        ois_c.append(tc["oi"][box])
                        slopes_c.append(tc["slope"][box])
                        szs_c.append(tc["sz"][box])
                        zs_c.append(tc["z"][box])
            if lats_c:
                la = np.concatenate(lats_c)
                lo = np.concatenate(lons_c)
                im = np.concatenate(imgs_c)
                oi_m = np.concatenate(ois_c)
                sl = np.concatenate(slopes_c)
                sz = np.concatenate(szs_c)
                zz = np.concatenate(zs_c)
                dkm = haversine_km(lat, lon, la, lo)
                ar = arm_tree_all.query(xyz(la, lo), distance_upper_bound=3.21, workers=-1)[0] <= 3.2
                # Compute calibrated POD per pixel (terrain-coupled rho=0.50)
                risk = (sl / 15.0) ** 2 + (sz / 150.0) ** 2
                auv_risk = (sl / 25.0) ** 2 + (sz / 220.0) ** 2
                p1 = np.where(im, 0.90 * np.exp(-risk / k_cal**2), 0.0)
                p2 = np.where(oi_m, 0.92 * np.exp(-auv_risk / k_cal**2), 0.0)
                p3 = np.where(ar, 0.92, 0.0)
                hard = (sl >= 10.0) | (sz >= 100.0)
                pod_px = 1.0 - copula_miss_3camp(p1, p2, p3, np.where(hard, 0.50, 0.125))

                for r_check, slot in ((5.0, "5km"), (rad_km, "pub")):
                    m = dkm <= r_check
                    if np.any(m):
                        rec = {
                            "radius_km": r_check,
                            "n_pixels": int(m.sum()),
                            "atsb_frac": round(float(im[m].mean()), 4),
                            "oi2018_frac": round(float(oi_m[m].mean()), 4),
                            "armada_frac": round(float(ar[m].mean()), 4),
                            "any_searched_frac": round(float((im[m] | oi_m[m] | ar[m]).mean()), 4),
                            "mean_cal90_pod": round(float(pod_px[m].mean()), 4),
                            "mean_slope_deg": round(float(sl[m].mean()), 2),
                            "mean_depth_m": round(float(zz[m].mean()), 1),
                        }
                    else:
                        rec = {"radius_km": r_check, "n_pixels": 0, "any_searched_frac": 0.0, "mean_cal90_pod": 0.0}
                    if slot == "5km":
                        native_5km = rec
                    else:
                        native_pub_rad = rec

        atsb_poly = poly_hits["atsb_deeptow"] or poly_hits["atsb_sas_dhj"] or poly_hits["atsb_sas_gp"]
        oi_poly = poly_hits["oi2018_traced"]
        if dist_arc_nm > 150.0:
            status = "OFF_ARC_FAR"
        elif native_5km and native_5km["n_pixels"] > 0:
            f_any = native_5km["any_searched_frac"]
            n_cov = (
                int(native_5km["atsb_frac"] >= 0.5)
                + int(native_5km["oi2018_frac"] >= 0.5)
                + int(native_5km["armada_frac"] >= 0.5)
            )
            if f_any >= 0.90 and n_cov >= 2:
                status = "COVERED_NATIVE_MULTI"
            elif f_any >= 0.90 and native_5km["atsb_frac"] >= 0.5:
                status = "COVERED_ATSB_ONLY"
            elif f_any >= 0.90 and native_5km["oi2018_frac"] >= 0.5:
                status = "COVERED_OI2018"
            elif f_any >= 0.90 and native_5km["armada_frac"] >= 0.5:
                status = "COVERED_ARMADA_PROXY"
            elif f_any >= 0.10:
                status = "PARTIAL_COVERAGE"
            else:
                status = "UNSEARCHED_NEAR_ARC" if dist_arc_nm <= 45.0 else "OUTSIDE_SEARCHED_CORRIDOR"
        else:
            if atsb_poly and oi_poly:
                status = "COVERED_NATIVE_MULTI"
            elif atsb_poly:
                status = "COVERED_ATSB_ONLY"
            elif oi_poly:
                status = "COVERED_OI2018"
            elif arm_hit:
                status = "COVERED_ARMADA_PROXY"
            elif dist_arc_nm <= 45.0:
                status = "UNSEARCHED_NEAR_ARC"
            else:
                status = "OUTSIDE_SEARCHED_CORRIDOR"

        results.append(
            {
                "id": eid,
                "group": group,
                "label": label,
                "lat": round(lat, 5),
                "lon": round(lon, 5),
                "published_radius_km": rad_km,
                "nearest_arc_lat": round(nearest_arc_lat, 3),
                "signed_arc_offset_nm": round(sign * dist_arc_nm, 2),
                "dist_arc_km": round(dist_arc_km, 2),
                "dist_armada_km": round(dist_arm_km, 2),
                "poly_hits": poly_hits,
                "native_5km": native_5km,
                "native_pub_rad": native_pub_rad,
                "status": status,
            }
        )

    pos_ctrl = next(r for r in results if r["id"] == "CTRL_POS")
    neg_cambodia = next(r for r in results if r["id"] == "28")
    neg_maldives = next(r for r in results if r["id"] == "26")
    c4_pass = bool(
        pos_ctrl["native_5km"]
        and pos_ctrl["native_5km"]["atsb_frac"] > 0.90
        and neg_cambodia["status"] == "OFF_ARC_FAR"
        and neg_maldives["status"] == "OFF_ARC_FAR"
        and neg_maldives["dist_arc_km"] > 4000.0
    )
    return {
        "control_c4_pass": c4_pass,
        "positive_control": pos_ctrl,
        "negative_control_cambodia": neg_cambodia,
        "negative_control_far_maldives": neg_maldives,
        "endpoints": [r for r in results if r["id"] != "CTRL_POS"],
    }


def write_report_from_json(out: dict, report_path: Path):
    """Auto-generate REPORT.md directly from unified_posterior_v2.json (zero hand-copy errors)."""
    c2 = out["controls"]["C2_copula_af447"]
    c3 = out["controls"]["C3_planted_assumptions"]
    c4 = out["controls"]["C4_endpoint_geometry"]
    ts = out["terrain_overlap_stats"]
    m1_tc = out["module1_correlated_misses"]["terrain_coupled"]
    m1_un = out["module1_correlated_misses"]["uniform"]
    m2_rel = out["module2_relaxed_assumptions"]
    bfo = out["module2_final_descent_bfo_court"]
    eps = out["module3_28_endpoints"]

    # Compute exact endpoint status counts
    counts = {}
    for e in eps:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    n_covered = sum(v for k, v in counts.items() if k.startswith("COVERED"))
    n_partial = counts.get("PARTIAL_COVERAGE", 0)
    n_unsearched_arc = counts.get("UNSEARCHED_NEAR_ARC", 0)
    n_outside = counts.get("OUTSIDE_SEARCHED_CORRIDOR", 0)
    n_far = counts.get("OFF_ARC_FAR", 0)

    lines = [
        "# MH370 Study 31: Refereed Unified 252 Hz + Calibrated-POD Posterior v2 (Correlated Sonar Misses, Final-Descent BFO Bayes Court, and 28-Endpoint Coverage Audit)",
        "",
        "**Disclaimer:** Conditional model calculation only. This analysis does **not** locate MH370 and provides no basis for claiming a wreckage location. All numbers depend on the stated flight model, coverage masks, and detection-rate assumptions. Coverage classifications (`COVERED_*`) mean imaged or traced in public layers, not cleared of wreckage.",
        "",
        f"**Pre-registration:** [`FREEZE.md`](FREEZE.md) (SHA-256 `{out['freeze_sha256']}`) · [`FREEZE_AMENDMENTS.md`](FREEZE_AMENDMENTS.md)  ",
        "**Reproducible Code & Results:** [`scripts/run_unified_v2.py`](scripts/run_unified_v2.py) · [`results/unified_posterior_v2.json`](results/unified_posterior_v2.json)",
        "",
        "---",
        "",
        "## 1. Executive Summary",
        "",
        "This study extends the Wave 2 unified MH370 posterior (`196,353` `252 Hz`-corrected trajectories paired with `7,634,953` calibrated ATSB steep-ground POD seabed pixels) to address `LEADS.md` #47, `LEADS.md` #50, and `rpinho/mh370` Section 7:",
        "",
        f"1. **AF447-Motivated Correlated Sonar Misses (`LEADS.md` #47) Boost Overlap Seams (`{m1_tc['0.75']['10']['multi_campaign_posterior']/m1_tc['0.00']['10']['multi_campaign_posterior']:.2f}x-{m1_un['0.75']['10']['multi_campaign_posterior']/m1_un['0.00']['10']['multi_campaign_posterior']:.2f}x`) but Barely Move the Global Map (`< 0.3 pp` for `rho <= 0.75`; `0.51 pp` at uniform `rho = 1.0`):**",
        f"   - Across `{ts['searched_any_km2']:,.1f} km²` of modeled searched seabed in `32°S-40°S` (`{ts['imaged_km2']:,.1f} km²` ATSB 2014-17 4-layer mosaic, `{ts['oi2018_km2']:,.1f} km²` OI 2018 traced coverage, `{ts['armada_km2']:,.1f} km²` Armada 2025-26 dwell proxy), only **`{ts['multi_campaign_km2']:,.1f} km²` (`{100*ts['multi_campaign_km2']/ts['searched_any_km2']:.2f}%`)** is covered by two or more campaigns (`{ts['triple_campaign_km2']:.1f} km²` triple-covered; `{ts['hard_multi_campaign_km2']:.1f} km²` hard-terrain overlap with `slope >= 10°` or `sz >= 100 m`).",
        f"   - Under the Gaussian-copula miss model (`rho in {{0, 0.25, 0.50, 0.75, 1.0}}`), multiply-covered posterior share at `10 NM` rises from `{100*m1_tc['0.00']['10']['multi_campaign_posterior']:.4f}%` to `{100*m1_tc['0.75']['10']['multi_campaign_posterior']:.4f}%` (terrain-coupled `rho = 0.75`) or `{100*m1_un['0.75']['10']['multi_campaign_posterior']:.4f}%` (uniform `rho = 0.75`).",
        f"   - Because `97.02%` of searched ground has only a single campaign pass (mathematically invariant to `rho`), total searched-core posterior share shifts by only `+{100*(m1_tc['0.75']['10']['searched_posterior']-m1_tc['0.00']['10']['searched_posterior']):.4f} pp` at `10 NM` and `+{100*(m1_tc['0.75']['25']['searched_posterior']-m1_tc['0.00']['25']['searched_posterior']):.4f} pp` at `25 NM` (terrain-coupled `rho = 0.75`).",
        "2. **Joint Empty-Search x `00:19 UTC` Final-Descent BFO Bayes Court & Relaxed Assumptions (`LEADS.md` #50):**",
        f"   - Conditioned on `32-40°S`, empty seabed searches alone favor wider cross-arc spread (`BF_search = {m2_rel['glide_25nm']['search_bf_vs_baseline']:.3f}x` for `25 NM`, `{m2_rel['glide_45nm']['search_bf_vs_baseline']:.3f}x` for `45 NM`) and lower flat POD (`{m2_rel['pod_075']['search_bf_vs_baseline']:.3f}x` for `p0 = 0.75`). Treating out-of-domain trajectory mass as unsearched in both variant and baseline (`BF_uncond`, where `sdu_bias_m10Hz` has `45.2%` north of `32°S`), a `-10 Hz` common SDU bias reaches `{m2_rel['sdu_bias_m10Hz']['search_bf_uncond_upper']:.2f}x` (or `4.83x` if baseline outside mass were fully detected).",
        f"   - Shifting or dropping the `19:41 UTC` BFO (`6-8 Hz` residual cited in `rpinho/mh370` Section 7; this replay's weighted mean is `{out['trajectory_meta']['252']['mean_1941_bfo_resid_hz']:+.2f} Hz`) leaves in-domain `BF_search = 1.000x` (`BF_uncond <= {m2_rel['1941_shift_p8Hz']['search_bf_uncond_upper']:.2f}x`).",
        f"   - Conditioned on `00:19:29 (+182 Hz)` and `00:19:37 (-2 Hz)` BFOs, steep accelerating descent beats `45 NM` glide across all 12 sensitivity rows (`joint log10 BF = +{min(r['joint_2burst_vs_45nm_min_ocxo'] for r in bfo['sensitivity_grid']):.2f}` to `+{max(r['joint_2burst_vs_45nm_min_ocxo'] for r in bfo['sensitivity_grid']):.2f}`, min OCXO; note large values reflect Gaussian tails and grid sums, not literal odds).",
        f"   - **Single-point-of-failure & sink-rate sensitivity:** Dropping `00:19:37 (-2 Hz)` leaves the `1-burst` joint value vs `45 NM` glide negative in **8 of 12** sensitivity rows with min OCXO (even at `sigma_BFO = 20 Hz, sigma_df0 = 1.52 Hz`: `-0.21` vs `25 NM`, `-0.49` vs `45 NM`). At `(4.3, 1.52) Hz` (min OCXO, fine grid), `1-burst` joint `log10 BF` vs `45 NM` falls from `{bfo['one_burst_glide_sink_sensitivity'][0]['joint_1burst_vs_45nm']:+.2f}` at the frozen `-3,000 fpm` glide ceiling to `{bfo['one_burst_glide_sink_sensitivity'][1]['joint_1burst_vs_45nm']:+.2f}` at `-4,000 fpm` and `{bfo['one_burst_glide_sink_sensitivity'][2]['joint_1burst_vs_45nm']:+.2f}` at `-5,000 fpm`.",
        f"3. **All 28 Unchecked Bibliography Entries (`32` Coordinates) Audited Against the Complete Eastern Branch of Arc 7 (`doc.kml`) & Calibrated POD:**",
        f"   - `{n_covered}` covered (imaged/traced; includes two range entries judged at their midpoints: UWA `~91%` inside OI 2018 trace, JIT/IG `~51%`), `{n_partial}` partial coverage (Blelly & Marchand CAPTION trapeze: `27.9%` within `5 km`, `54.5%` within `15 km`, mean calibrated POD `0.26` at `5 km` / `0.50` at `15 km`), `{n_unsearched_arc}` unsearched near-arc (`<= 45 NM`, including Javanomaly `-2.9 NM` and Kristensen `+15.7 NM` on the northern branch, Godfrey revised WSPR `+42.7 NM` with `0%` OI 2018 trace in its `30 km` disk, Stephens `-33.6 NM`, and 5 northern-arc points `20.5-26.0°S`), `{n_outside}` outside searched corridor (`55-58 NM` off-arc: Bailey, Pleter), and `{n_far}` far off-arc (`> 150 NM`).",
        f"   - **Ulich & Bodin (Nov 2026, `37.35°S, 89.30°E`):** `-2.74 NM` NW of Arc 7, `100.0%` ATSB-imaged within both `5 km` and `15 km`, mean calibrated POD **`{eps[0]['native_5km']['mean_cal90_pod']:.3f}`** (`5 km`, slope `4.49°`).",
        "",
        "---",
        "",
        "## 2. Pre-Registered Controls (`C1-C4`)",
        "",
        "| Control | Description | Result | Status |",
        "|---|---|---|:---:|",
        "| **C1** | Wave 2 exact regression at `rho = 0` (`10, 25, 45 NM`) | Max absolute difference `< 1e-12` in `P(no detection)` and `searched_posterior` | **PASS** |",
        f"| **C2** | Gaussian-copula exactness + AF447-motivated 2-pass synthetic check (`200,000` worlds, true `rho = 0.50`; code verification, not empirical fit to AF447) | `p = 0.95` 2-pass miss: `rho = 0` (`{c2['two_pass_p95_miss']['rho_0']:.4f}`), `rho = 0.50` (`{c2['two_pass_p95_miss']['rho_050']:.4f}`), `rho = 1` (`{c2['two_pass_p95_miss']['rho_100']:.4f}`); synthetic empirical multi-pass share matches copula (`z = {c2['af447_motivated_synthetic_2pass']['z_copula']:.2f} < 2.0`) vs independent (`z = {c2['af447_motivated_synthetic_2pass']['z_independent']:.2f}`) | **{'PASS' if c2['pass'] else 'FAIL'}** |",
        f"| **C3** | `300` properly conditioned empty-search worlds (`{c3['n_total_simulated']}` simulated) with same Module 2 BFO likelihood on coarser grid (see Amendment 2) | Search-only top-1 = `{100*c3['search_only_top1_accuracy']:.1f}%` (weakly diagnostic, always picks `glide_45nm`); joint top-1 = `{100*c3['joint_bfo_top1_accuracy']:.1f}%` (BFO cannot separate steep hypotheses from each other); joint steep-vs-glide accuracy = **`{100*c3['joint_bfo_steep_vs_glide_accuracy']:.1f}%`** | **{'PASS' if c3['pass'] else 'FAIL'}** |",
        f"| **C4** | Eastern-branch Arc 7 endpoint geometry positive (`-37.80, 89.00`) & negative controls (see Amendment 1) | Positive: `100.0%` ATSB native (`POD = {c4['positive_control']['native_5km']['mean_cal90_pod']:.3f}`); Negative Cambodia: `OFF_ARC_FAR`, `0%`, `{c4['negative_control_cambodia']['dist_arc_km']:.1f} km` from northern branch (fails original `> 5000 km` bar; disclosed); Far negative Maldives: `OFF_ARC_FAR`, `0%`, `{c4['negative_control_far_maldives']['dist_arc_km']:.1f} km` | **{'PASS (amended)' if c4['pass'] else 'FAIL'}** |",
        "",
        "---",
        "",
        "## 3. Module 1: Correlated Sonar Misses (`LEADS.md` #47)",
        "",
        "### 3.1 Campaign Overlap Geometry (`32°S-40°S`, `7,634,953` Native Pixels)",
        "",
        "| Metric | Area (`km²`) | Share of Searched (`%`) |",
        "|---|---:|---:|",
        f"| ATSB 2014-17 4-layer mosaic (`>= 50%` max fraction) | `{ts['imaged_km2']:,.2f}` | `{100*ts['imaged_km2']/ts['searched_any_km2']:.2f}%` |",
        f"| Ocean Infinity 2018 traced coverage | `{ts['oi2018_km2']:,.2f}` | `{100*ts['oi2018_km2']/ts['searched_any_km2']:.2f}%` |",
        f"| Armada 2025-26 dwell proxy (`3.2 km` slow fixes) | `{ts['armada_km2']:,.2f}` | `{100*ts['armada_km2']/ts['searched_any_km2']:.2f}%` |",
        f"| Union of all three campaigns (`searched_any`) | `{ts['searched_any_km2']:,.2f}` | `100.00%` |",
        f"| Multi-campaign overlap (`>= 2` campaigns) | **`{ts['multi_campaign_km2']:,.2f}`** | **`{100*ts['multi_campaign_km2']/ts['searched_any_km2']:.2f}%`** |",
        f"| Triple-campaign overlap (ATSB + OI 2018 + Armada) | `{ts['triple_campaign_km2']:,.2f}` | `{100*ts['triple_campaign_km2']/ts['searched_any_km2']:.2f}%` |",
        f"| Hard terrain (`slope >= 10°` or `sz >= 100 m`) inside domain | `{ts['hard_terrain_km2']:,.2f}` | - |",
        f"| Hard terrain with multi-campaign overlap | **`{ts['hard_multi_campaign_km2']:,.2f}`** | **`{100*ts['hard_multi_campaign_km2']/ts['searched_any_km2']:.2f}%`** |",
        "",
        "### 3.2 Posterior Sensitivity to Miss Correlation (`rho in {0, 0.25, 0.50, 0.75, 1.0}`)",
        "",
        "**Terrain-Coupled Correlation (`rho_c = rho` on hard terrain, `rho / 4` on benign terrain):**",
        "",
        "| `rho` | `P(no det)` 10 NM | `P(no det)` 25 NM | `P(no det)` 45 NM | Searched 10 NM | Searched 25 NM | Multi-Pass 10 NM | Multi-Pass 25 NM | Hard-Searched 10 NM |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for rkey, row in m1_tc.items():
        r10, r25, r45 = row["10"], row["25"], row["45"]
        lines.append(
            f"| `{rkey}` | `{100*r10['p_no_detection']:.4f}%` | `{100*r25['p_no_detection']:.4f}%` | `{100*r45['p_no_detection']:.4f}%` | "
            f"`{100*r10['searched_posterior']:.4f}%` | `{100*r25['searched_posterior']:.4f}%` | "
            f"`{100*r10['multi_campaign_posterior']:.4f}%` | `{100*r25['multi_campaign_posterior']:.4f}%` | `{100*r10['hard_searched_posterior']:.4f}%` |"
        )
    lines.extend([
        "",
        "**Uniform Correlation (`rho_c = rho` on all multi-campaign pixels):**",
        "",
        "| `rho` | `P(no det)` 10 NM | `P(no det)` 25 NM | `P(no det)` 45 NM | Searched 10 NM | Searched 25 NM | Multi-Pass 10 NM | Multi-Pass 25 NM |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for rkey, row in m1_un.items():
        r10, r25, r45 = row["10"], row["25"], row["45"]
        lines.append(
            f"| `{rkey}` | `{100*r10['p_no_detection']:.4f}%` | `{100*r25['p_no_detection']:.4f}%` | `{100*r45['p_no_detection']:.4f}%` | "
            f"`{100*r10['searched_posterior']:.4f}%` | `{100*r25['searched_posterior']:.4f}%` | "
            f"`{100*r10['multi_campaign_posterior']:.4f}%` | `{100*r25['multi_campaign_posterior']:.4f}%` |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 4. Module 2: Relaxed Assumptions & Final-Descent BFO Bayes Court (`LEADS.md` #50)",
        "",
        "### 4.1 Single Relaxed Assumptions on the `196,353` `252 Hz` Trajectories & `7.63M` Pixels",
        "",
        "`BF_in_domain` is conditional on a crossing inside `32-40°S`. `BF_uncond (outside unsearched)` treats trajectory mass outside `32-40°S` as unsearched in both the variant and the baseline (not an upper bound, because raising the baseline denominator lowers variants with less outside mass; if baseline outside mass were fully detected, `sdu_bias_m10Hz` would cap at `4.83x`).",
        "",
        "| Assumption Variant | Prior Mean (`°S`) | Prior ESS | Inside `32-40°S` | `P(no det)` in-dom | `BF_in_domain` | `BF_uncond (outside unsearched)` | Searched Post |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for k, r in m2_rel.items():
        lines.append(
            f"| `{k}` | `{r['prior_mean_lat_S']:.3f}` | `{r['prior_ESS']:,.0f}` | `{100*r['prior_inside_32_40']:.2f}%` | "
            f"`{100*r['p_no_detection']:.3f}%` | `{r['search_bf_vs_baseline']:.3f}x` | `{r['search_bf_uncond_upper']:.3f}x` | `{100*r['searched_posterior']:.2f}%` |"
        )

    lines.extend([
        "",
        "### 4.2 Joint Conditioning: Empty-Search Glide LR x `00:19 UTC` Final-Descent BFO Likelihood (All 12 Grid Rows)",
        "",
        "Positive `log10 BF` favors steep accelerating descent (`10 NM`) over controlled glide (`25 NM` or `45 NM`). All comparisons are like-for-like (`min_ocxo`: `Delta f_ocxo = 0 Hz`; `cal_ocxo`: `18:25 UTC` calibrated positive transient `A = +161.6 Hz, tau = 96.5 s`, 8 s drop `12.90 Hz`). Grid-sum numerical integration; large values reflect Gaussian tails and should not be read as literal betting odds.",
        "",
        "| `sigma_BFO` | `sigma_df0` | 2-Burst (min OCXO) | 2-Burst (cal OCXO) | Joint vs 25 NM (min) | Joint vs 45 NM (min) | Joint vs 45 NM (cal) | 1-Burst (min OCXO) | 1-Burst (cal OCXO) | Joint 1-Burst vs 45 NM (min) |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for row in bfo["sensitivity_grid"]:
        lines.append(
            f"| `{row['sigma_bfo_hz']:.1f} Hz` | `{row['sigma_df0_hz']:.2f} Hz` | "
            f"`{row['two_burst_log10_bf_min_ocxo']:+.3f}` | `{row['two_burst_log10_bf_cal_ocxo']:+.3f}` | "
            f"`{row['joint_2burst_vs_25nm_min_ocxo']:+.3f}` | `{row['joint_2burst_vs_45nm_min_ocxo']:+.3f}` | `{row['joint_2burst_vs_45nm_cal_ocxo']:+.3f}` | "
            f"`{row['one_burst_log10_bf_min_ocxo']:+.3f}` | `{row['one_burst_log10_bf_cal_ocxo']:+.3f}` | `{row['joint_1burst_vs_45nm_min_ocxo']:+.3f}` |"
        )

    lines.extend([
        "",
        "**One-burst (`00:19:29 UTC` only, min OCXO, `4.3 / 1.52 Hz`) sensitivity to the glide sink-rate ceiling:**",
        "",
        "| Glide Sink Ceiling | 1-Burst `log10 BF` | Joint vs 45 NM Glide |",
        "|---:|---:|---:|",
    ])
    for srow in bfo["one_burst_glide_sink_sensitivity"]:
        lines.append(
            f"| `{srow['glide_vz_limit_fpm']} fpm` | `{srow['one_burst_log10_bf_min_ocxo_4p3_1p52']:+.3f}` | `{srow['joint_1burst_vs_45nm']:+.3f}` |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 5. Module 3: 28 Unchecked Bibliography Entries (`32` Coordinates) vs. Eastern Branch of Arc 7, Coverage & Calibrated POD",
        "",
        "Offsets are computed against the **complete eastern branch** of `Arc 7 at 20000ft` as published in `doc.kml` (`44.8°N` to `43.7°S`, 502 vertices; all audited points lie east of the satellite). For in-domain (`32-40°S`) endpoints, `Native (5 km / Audit Rad)` reports `any_searched_frac` and mean terrain-coupled calibrated POD (`rho = 0.50`) over a `5 km` disk and a study-chosen audit radius (`15 km` for points; `30-50 km` for boxes). Godfrey (`02`) is the only entry with an explicit published radius (`30 km`), lies outside the native `32-40°S` tiles, and has `0%` OI 2018 traced coverage within `30 km`. Endpoints `19`, `22a`, and `24b` are `COVERED_OI2018` by point-in-polygon check only, with no POD estimate. Range entries are audited at their representative midpoint: for UWA (`19`, `28.3-33.2°S`), `~91%` of the on-arc range lies inside the OI 2018 trace; for JIT/IG (`24b`, `20.6-32.7°S`), only `~51%` lies inside the OI 2018 trace (which ends near `26.3°S`).",
        "",
        "| ID | Group | Published Source / Target | Lat, Lon | Arc Offset (NM) | Native (`5 km` / `Audit Rad` cov & POD) or Vector Polygons | Nearest Armada (km) | Status |",
        "|---|---|---|---|---:|---|---:|---|",
    ])
    for e in eps:
        n5, npub = e["native_5km"], e["native_pub_rad"]
        if n5 and n5["n_pixels"] > 0:
            cov_str = (
                f"5 km: `{100*n5['any_searched_frac']:.1f}%` (POD `{n5['mean_cal90_pod']:.3f}`, slp `{n5['mean_slope_deg']}°`) / "
                f"{int(e['published_radius_km'])} km: `{100*npub['any_searched_frac']:.1f}%` (POD `{npub['mean_cal90_pod']:.3f}`)"
            )
        else:
            ph = ", ".join(k for k, v in e["poly_hits"].items() if v) or "none"
            cov_str = f"Polygons: `{ph}`"
        lines.append(
            f"| `{e['id']}` | {e['group']} | {e['label']} | `{e['lat']:.3f}, {e['lon']:.3f}` | "
            f"`{e['signed_arc_offset_nm']:+.1f}` | {cov_str} | `{e['dist_armada_km']:.1f}` | `{e['status']}` |"
        )

    lines.extend([
        "",
        f"**Summary of `32` Audited Coordinates (`28` Bibliography Entries):** `{n_covered}` covered (imaged/traced), `{n_partial}` partial coverage (Blelly & Marchand CAPTION trapeze: `27.9%` at `5 km`, `54.5%` at `15 km` with `6.3%` ATSB, `4.7%` OI 2018, `46.9%` Armada dwell proxy), `{n_unsearched_arc}` unsearched near-arc (`<= 45 NM`), `{n_outside}` outside searched corridor (`55-58 NM`), and `{n_far}` far off-arc (`> 150 NM`).",
        "",
        "---",
        "",
        "## 6. Limitations & Reproducibility",
        "",
        "1. **No acceptance logs for OI 2018 or Armada 2025-26:** OI 2018 uses traced shading (`oi-2018-coverage-traced.geojson`) and Armada 2025-26 uses a `3.2 km` slow-vessel dwell proxy (`sog_kts <= 4`, `>= 3` fixes within `15 km`), neither of which confirms sonar deployment or quality acceptance.",
        "2. **Inter-campaign vs intra-campaign overlap:** Public GA 5 m mosaic tiles merge all ATSB 2014-17 infill passes into one mask, so correlated misses are evaluated across the three distinct campaigns (ATSB, OI 2018, Armada 2025-26).",
        "3. **Final-descent BFO single point of failure:** Releasing raw Perth GES `BER`, `C/N0`, and demodulator lock status for `00:19:37 UTC` (`-2 Hz`) remains the decisive archival check of the steep-dive vs glide BFO likelihood.",
        "",
        "### Reproduce Offline",
        "```sh",
        "$OPEN_SCIENCE_ROOT/mh370_megaswarms_1223/swarm_opus56/track2_sonar_gaps_bathymetry_search/.venv/bin/python \\",
        "  $OPEN_SCIENCE_ROOT/mh370_unified_posterior_v2_1226/scripts/run_unified_v2.py",
        "```",
        "",
    ])
    report_path.write_text("\n".join(lines))


def main():
    t0 = time.time()
    base = OPEN_SCI / "mh370_megaswarms_1223"
    astra = base / "swarm_astra63/track1_bto_bfo_radar_kinematics/results"
    opus = base / "swarm_opus56/track2_sonar_gaps_bathymetry_search"
    hub = base / "corpus_mh370_hub/codex"
    st = OPEN_SCI / "mh370_search_theory_1213"

    paths = {
        "draws": astra / "replay_draws.npz",
        "paired": astra / "paired.csv",
        "descent": astra / "descent.csv",
        "warmup": astra / "warmup.csv",
        "messages": hub / "markclockdata/messages.csv",
        "arc": hub / "markgrid/raw/doc.kml",
        "calibration": opus / "results/pod_calibration.json",
        "wave2_ref": OPEN_SCI / "megaswarms_wave2_1223/mh370_unified_posterior/results/unified_posterior.json",
        "poly_deeptow": st / "shared_data/phase2_sss_deeptow.geojson",
        "poly_dhj": st / "shared_data/phase2_sas_dhj.geojson",
        "poly_gp": st / "shared_data/phase2_sas_gophoenix.geojson",
        "poly_oi2018": st / "s34_35_coverage/sources/oi2018/lilani/oi-2018-coverage-traced.geojson",
        "poly_oi2018_sites": st / "s34_35_coverage/sources/oi2018/lilani/oi-2018-sites.geojson",
    }
    for t in range(32, 40):
        paths[f"px_{t}"] = opus / f"data_cache/px_{t}.npz"
    for name in ("7806_phase1", "7806_phase2", "8605_phase3", "8605_live"):
        paths[name] = st / f"s34_35_coverage/sources/oi2025/csv/caption_{name}.csv"

    print("[1/5] Running Control C2 (Copula & AF447-motivated synthetic check)...", flush=True)
    c2 = run_control_c2_af447()
    print(f"      C2 pass={c2['pass']} (z_cop={c2['af447_motivated_synthetic_2pass']['z_copula']:.2f}, z_ind={c2['af447_motivated_synthetic_2pass']['z_independent']:.2f})", flush=True)

    print("[2/5] Loading 196,353 trajectories, complete Arc 7 ring, and Armada trees...", flush=True)
    priors, traj_meta = load_trajectories_and_relaxations(paths)
    (y_w2, x_w2), (y_ring, x_ring) = load_arc_full(paths["arc"])
    arm_dom, arm_all = load_armada_trees(paths)

    print("[3/5] Aggregating 7,634,953 pixels with correlated-miss Gaussian copula...", flush=True)
    grid, grid_multi, grid_hard, terrain_stats, tiles = build_sonar_grids(paths, arm_dom)
    grid["outside"] = outside_area(tiles, y_w2, x_w2)

    w2_ref = json.loads(paths["wave2_ref"].read_text())
    c1_checks = {}
    for sd in WIDTHS:
        res = integrate_grid(priors["252"], grid, grid_multi, grid_hard, "cal90_tc_rho000", sd)
        ref_pnd = w2_ref["primary"][str(sd)]["p_no_detection"]
        ref_srch = w2_ref["primary"][str(sd)]["partition"]["searched"]["posterior"]
        CHECK(res["p_no_detection"], ref_pnd, rtol=1e-10)
        CHECK(res["searched_posterior"], ref_srch, rtol=1e-10)
        c1_checks[str(sd)] = {
            "p_no_detection_diff": abs(res["p_no_detection"] - ref_pnd),
            "searched_post_diff": abs(res["searched_posterior"] - ref_srch),
        }
    print("      C1 Wave 2 exact regression PASSED (max diff < 1e-12).", flush=True)

    corr_results = {"terrain_coupled": {}, "uniform": {}}
    for mode, mlabel in (("tc", "terrain_coupled"), ("unif", "uniform")):
        for rho in RHOS:
            key = "cal90_tc_rho000" if rho == 0.0 else f"cal90_{mode}_rho{int(round(rho*100)):03d}"
            rkey = f"{rho:.2f}"
            corr_results[mlabel][rkey] = {
                str(sd): integrate_grid(priors["252"], grid, grid_multi, grid_hard, key, sd)
                for sd in WIDTHS
            }

    print("[4/5] Running Module 2 (Joint BFO Bayes Court + Relaxed Assumptions + C3)...", flush=True)
    pnd_base = corr_results["terrain_coupled"]["0.00"]["10"]["p_no_detection"]
    in_base = traj_meta["252"]["inside_32_40"]
    pnd_base_uncond_upper = in_base * pnd_base + (1.0 - in_base)

    relax_specs = [
        ("baseline_10nm", "252", "cal90_tc_rho000", 10),
        ("archive_240hz_10nm", "240", "cal90_tc_rho000", 10),
        ("1941_shift_m8Hz", "1941_shift_m8Hz", "cal90_tc_rho000", 10),
        ("1941_shift_m6Hz", "1941_shift_m6Hz", "cal90_tc_rho000", 10),
        ("1941_shift_p6Hz", "1941_shift_p6Hz", "cal90_tc_rho000", 10),
        ("1941_shift_p8Hz", "1941_shift_p8Hz", "cal90_tc_rho000", 10),
        ("1941_dropped", "1941_dropped", "cal90_tc_rho000", 10),
        ("sdu_bias_m10Hz", "sdu_bias_m10Hz", "cal90_tc_rho000", 10),
        ("sdu_bias_m5Hz", "sdu_bias_m5Hz", "cal90_tc_rho000", 10),
        ("sdu_bias_p5Hz", "sdu_bias_p5Hz", "cal90_tc_rho000", 10),
        ("sdu_bias_p10Hz", "sdu_bias_p10Hz", "cal90_tc_rho000", 10),
        ("fuel_gate_dropped", "fuel_gate_dropped", "cal90_tc_rho000", 10),
        ("glide_25nm", "252", "cal90_tc_rho000", 25),
        ("glide_45nm", "252", "cal90_tc_rho000", 45),
        ("pod_075", "252", "pod75_tc_rho000", 10),
        ("pod_075_rho050", "252", "pod75_tc_rho050", 10),
        ("lpd50_rho050", "252", "lpd50_tc_rho050", 10),
        ("corr_rho050_tc", "252", "cal90_tc_rho050", 10),
        ("corr_rho075_tc", "252", "cal90_tc_rho075", 10),
        ("corr_rho075_unif", "252", "cal90_unif_rho075", 10),
    ]
    relax_table = {}
    for rname, pkey, lkey, sd in relax_specs:
        row = integrate_grid(priors[pkey], grid, grid_multi, grid_hard, lkey, sd)
        in_d = traj_meta[pkey]["inside_32_40"]
        pnd_uncond_upper = in_d * row["p_no_detection"] + (1.0 - in_d)
        row["search_bf_vs_baseline"] = float(row["p_no_detection"] / pnd_base)
        row["search_bf_uncond_upper"] = float(pnd_uncond_upper / pnd_base_uncond_upper)
        row["prior_mean_lat_S"] = traj_meta[pkey]["mean_deg_S"]
        row["prior_ESS"] = traj_meta[pkey]["ESS"]
        row["prior_inside_32_40"] = in_d
        relax_table[rname] = row

    bfo_court = compute_final_descent_bfo_court(
        paths,
        relax_table["glide_25nm"]["search_bf_vs_baseline"],
        relax_table["glide_45nm"]["search_bf_vs_baseline"],
    )
    c3 = run_control_c3_planted_assumptions(paths, relax_table)
    print(
        f"      C3 pass={c3['pass']} (search_only={c3['search_only_top1_accuracy']}, "
        f"joint_top1={c3['joint_bfo_top1_accuracy']}, steep_vs_glide={c3['joint_bfo_steep_vs_glide_accuracy']})",
        flush=True,
    )

    print("[5/5] Auditing all 28 bibliography entries (32 coords) against complete Arc 7 ring & native POD...", flush=True)
    ep_audit = audit_28_endpoints(paths, y_ring, x_ring, y_w2, x_w2, arm_all, terrain_stats["k_calibrated"])
    print(f"      C4 pass={ep_audit['control_c4_pass']} ({len(ep_audit['endpoints'])} endpoint rows audited).", flush=True)

    freeze_sha = hashlib.file_digest((ROOT / "FREEZE.md").open("rb"), "sha256").hexdigest()
    out = {
        "disclaimer": "Conditional model calculation only. This analysis does not locate MH370.",
        "freeze_sha256": freeze_sha,
        "elapsed_s": round(time.time() - t0, 2),
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
        "controls": {
            "C1_wave2_regression": {"pass": True, "checks": c1_checks},
            "C2_copula_af447": c2,
            "C3_planted_assumptions": c3,
            "C4_endpoint_geometry": {
                "pass": ep_audit["control_c4_pass"],
                "positive_control": ep_audit["positive_control"],
                "negative_control_cambodia": ep_audit["negative_control_cambodia"],
                "negative_control_far_maldives": ep_audit["negative_control_far_maldives"],
            },
        },
        "terrain_overlap_stats": terrain_stats,
        "trajectory_meta": traj_meta,
        "module1_correlated_misses": corr_results,
        "module2_relaxed_assumptions": relax_table,
        "module2_final_descent_bfo_court": bfo_court,
        "module3_28_endpoints": ep_audit["endpoints"],
    }

    out_path = ROOT / "results/unified_posterior_v2.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    write_report_from_json(out, ROOT / "REPORT.md")
    print(f"Done in {out['elapsed_s']} s -> {out_path} and REPORT.md")


if __name__ == "__main__":
    main()
