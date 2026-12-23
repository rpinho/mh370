#!/usr/bin/env python3
"""Combine Astra's archived markproposal replay with Opus's sonar pixels, offline.

Python 3.12+, NumPy and SciPy. Run with --help for input/output locations.
All probabilities refer to this finite model. No random resampling.
"""

import argparse
import csv
import hashlib
import json
import platform
import re
from pathlib import Path

import numpy as np
import scipy
from scipy.spatial import cKDTree
from scipy.special import ndtr, softmax

ROOT = Path(__file__).resolve().parents[1]
R, NM = 6371.0088, 1.852
LAT = np.arange(3200, 4001) / 100  # positive degrees south at nearest arc point
OFF = np.arange(-65, 65.1, 0.5)  # negative NW, positive SE
SHAPE = (len(LAT) - 1, len(OFF) - 1)
WIDTHS = (10, 25, 45)
MAIN = "252_calibrated_90"
CHECK = np.testing.assert_allclose


def read_csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def trajectories(paths):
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
        logw = np.where(valid, -z["log_q"] - chi / 2, -np.inf)
        seeds = z["seed"]
    CHECK(r.shape, (196353, 12), rtol=0)
    CHECK((r * r).sum(axis=1), chi, rtol=1e-12)
    delta = (int(obs[0]["hz"]) - 240) / 4.3
    new = logw + (r[:, 10] ** 2 - (r[:, 10] - delta) ** 2) / 2
    ref = {row["case"]: row for row in read_csv(paths["paired"]) if row["seed"] == "pooled"}
    info = {
        "retained": len(lat),
        "eligible": int(valid.sum()),
        "arc6_record": obs[0],
        "column_zero_based": 10,
        "sigma_hz": 4.3,
    }
    priors = {}
    for name, lw, case in [("240", logw, "archive"), ("252", new, "fix6")]:
        w = softmax(lw)
        mean = np.sum(w * lat)
        ess = 1 / np.sum(w * w)
        CHECK([mean, ess], [-float(ref[case]["mean_lat"]), float(ref[case]["ESS"])], rtol=1e-11)
        p = np.histogram(lat, LAT, weights=w)[0]
        priors[name] = p / p.sum()
        info[name] = {
            "mean_deg_S": mean,
            "ESS": ess,
            "north_of_32": w[lat < 32].sum(),
            "inside_32_40": p.sum(),
            "south_of_40": w[lat > 40].sum(),
        }
        CHECK(sum([p.sum(), w[lat < 32].sum(), w[lat > 40].sum()]), 1, atol=1e-12, rtol=0)
        for edge in (39.2, 39.4, 39.45):
            v = w[(lat >= edge) & (lat <= 40)]
            info[name][f"{edge}_40"] = {"mass": v.sum(), "ESS": v.sum() ** 2 / np.sum(v * v)}
    for seed in np.unique(seeds):
        sel = seeds == seed
        h = np.histogram(lat[sel], LAT, weights=softmax(new[sel]))[0]
        priors[str(seed)] = h / h.sum()
    return priors, info


def xyz(lat, lon):
    a, b = np.radians(lat), np.radians(lon)
    return R * np.column_stack((np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)))


def armada(paths):
    """Opus dwell proxy, not a sonar log. Distances here are ECEF chords in km."""
    pts = []
    for name in ("7806_phase1", "7806_phase2", "8605_phase3", "8605_live"):
        for row in read_csv(paths[name]):
            try:
                a, b, v = (float(row[k]) for k in ("lat", "lon", "sog_kts"))
            except ValueError:
                continue
            if v <= 4 and -40 < a < -32 and 80 < b < 100:
                pts.append((a, b))
    x = xyz(*np.array(pts).T)
    keep = cKDTree(x).query_ball_point(x, 15, return_length=True) >= 3
    return cKDTree(x[keep])


def arc(path):
    kml = path.read_text()
    (item,) = [
        s
        for s in re.findall(r"<Placemark>(.*?)</Placemark>", kml, re.DOTALL)
        if "<name>Arc 7 at 20000ft</name>" in s
    ]
    coords = re.search(r"<coordinates>(.*?)</coordinates>", item, re.DOTALL)[1]
    a = np.array([list(map(float, s.split(",")[:2])) for s in coords.split()])
    a = a[(a[:, 1] >= -42) & (a[:, 1] <= -20) & (a[:, 0] > 70)]
    lon, lat = a[np.argsort(a[:, 1])].T
    y = np.linspace(lat[0], lat[-1], 16000)
    return y, np.interp(y, lat, lon)


def histogram(south, off, area):
    return np.histogram2d(south, off, (LAT, OFF), weights=area)[0]


def outside_area(tiles, y, x):
    """Continue native pixel lattices outside the tile rectangles, geometry only.

    Each physical 1-degree strip owns its rows. Continue the first/last grid at
    the latitude ends. Count only pixels with a nearest arc point in the domain.
    This preserves full bin mass even when a rectangle cuts through a bin.
    """
    nodes = xyz(y, x)
    tree = cKDTree(nodes)
    sat = xyz(1.58, 64.53)[0]
    # 65 NM spans <1.1 degrees latitude and <1.5 degrees longitude here.
    reach = 65 * NM
    missing = np.zeros(SHAPE)
    for t, (transform, shape) in tiles.items():
        dx, _, west, _, dy, north = transform
        lo = 30.9 if t == 32 else t
        hi = 41.1 if t == 39 else t + 1
        rows = np.arange(np.floor((-lo - north) / dy) - 1, np.ceil((-hi - north) / dy) + 1)
        yy = north + dy * (rows + 0.5)
        yy = yy[(-yy >= lo) & (-yy < hi)]
        # Conservative bounding box for every arc point reachable from this strip.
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
            nm = 2 * R / NM * np.arcsin(d[good] / (2 * R))
            sign = np.where(np.sum((p - nodes[k]) * sat, axis=1) > 0, -1, 1)
            area = abs(dx * dy) * (R * np.pi / 180) ** 2 * np.cos(np.radians(lat[good]))
            missing += histogram(-y[k], sign * nm, area)
    return missing


def opus_reference(prior, y, x):
    """Recreate Opus 05_posterior.prior density, including its edge convention."""
    edges = -LAT[::-25]
    lengths = np.linalg.norm(np.diff(xyz(y, x), axis=0), axis=1)
    idx = np.searchsorted(edges, (y[1:] + y[:-1]) / 2, side="right") - 1
    # The original uses the midpoint to select a bin, then the endpoint for
    # its -40 cutoff. Preserve a segment straddling -32 if its midpoint is in.
    L = np.bincount(idx.clip(0, 31), lengths * ((y[1:] > -40) & (idx < 32)), 32)
    oe = OFF[::5]
    curve = np.sin(np.radians(43.94 + (oe[:-1] + 1.25) * NM / 111.195)) / np.sin(np.radians(43.94))
    ideal = L[:, None] * 2.5 * NM * curve
    mass = prior.reshape(-1, 25).sum(axis=1)[::-1]
    return {sd: mass[:, None] * np.diff(ndtr(oe / sd)) / ideal for sd in WIDTHS}


def sonar(paths, reference):
    source = json.loads(paths["calibration"].read_text())
    k = source["C_scale"]["final"]["k"]
    floor = source["C_scale"]["final_LPD50"]["k"]
    # Opus rescales both terrain length scales, independently of the flat POD.
    laws = {
        "calibrated_90": (0.90, k),
        "LPD50_90": (0.90, floor),
        "calibrated_95": (0.95, k),
        "LPD50_95": (0.95, floor),
        "original_90": (0.90, 1.0),
    }
    tree = armada(paths)
    tiles = {}
    stats = {
        "pixels": 0,
        "imaged_km2": 0.0,
        "armada_km2": 0.0,
        "original_loss_km2": 0.0,
        "calibrated_loss_at_95_km2": 0.0,
        "LPD50_loss_at_95_km2": 0.0,
    }
    # Aggregate the linear likelihoods once. No latitude or width prior yet.
    grid = {key: np.zeros(SHAPE) for key in ("searched", "uncovered", *laws)}
    native = {
        sd: {
            "detected": 0.0,
            "mapped": 0.0,
            "searched": 0.0,
            "uncovered_south_0_25": 0.0,
            "uncovered_NW_25_45": 0.0,
            "uncovered_SE_25_45": 0.0,
        }
        for sd in WIDTHS
    }
    for t in range(32, 40):
        with np.load(paths[f"px_{t}"]) as z:
            tiles[t] = z["T"], z["shape"]
            a, b, south, off, area, slope, sz = [
                z[n].astype(float) for n in ("lat", "lon", "alat", "off", "area", "slope", "sz")
            ]
            south = -south
            img = np.maximum.reduce([z[n] for n in ("deeptow", "dhj", "gophoenix", "auv")]) >= 0.5
            oi = z["oi"]
        arm = tree.query(xyz(a, b), distance_upper_bound=3.21, workers=-1)[0] <= 3.2
        searched = img | oi | arm
        risk = (slope / 15) ** 2 + (sz / 150) ** 2
        auv_risk = (slope / 25) ** 2 + (sz / 220) ** 2
        stats["pixels"] += len(a)
        stats["imaged_km2"] += area[img].sum()
        stats["armada_km2"] += area[arm].sum()
        for key, p0, scale in (("original", 0.90, 1.0), ("calibrated", 0.95, k), ("LPD50", 0.95, floor)):
            field = key + ("_loss_km2" if key == "original" else "_loss_at_95_km2")
            stats[field] += np.sum(area[img] * p0 * (-np.expm1(-risk[img] / scale**2)))
        grid["searched"] += histogram(south, off, area * searched)
        grid["uncovered"] += histogram(south, off, area * ~searched)
        for name, (p0, scale) in laws.items():
            miss = (1 - img * p0 * np.exp(-risk / scale**2)) * (1 - oi * 0.92 * np.exp(-auv_risk / scale**2))
            miss *= 1 - arm * 0.92
            grid[name] += histogram(south, off, area * searched * miss)
            if name == "calibrated_90":
                # Native Opus comparison only. The primary rejects out-of-range
                # arc latitudes instead of clipping them into the last bin.
                i = np.searchsorted(-LAT[::-25], -south, side="right") - 1
                j = ((off + 65) / 2.5).astype(int).clip(0, 51)
                for sd, row in native.items():
                    p = area * reference[sd][i.clip(0, 31), j] * (i < 32)
                    row["mapped"] += p.sum()
                    row["detected"] += (p * (1 - miss)).sum()
                    row["searched"] += (p * miss * searched).sum()
                    row["uncovered_south_0_25"] += p[~searched & (south > 39.2) & (abs(off) <= 25)].sum()
                    row["uncovered_NW_25_45"] += p[~searched & (off < -25) & (off >= -45)].sum()
                    row["uncovered_SE_25_45"] += p[~searched & (off > 25) & (off <= 45)].sum()
    central, worst = [0.95 * (312.94 + 218.79) + (0.95 - p) * 2510.09 for p in (0.70, 0.50)]
    CHECK(
        [
            stats["pixels"],
            stats["imaged_km2"],
            stats["armada_km2"],
            stats["original_loss_km2"],
            stats["calibrated_loss_at_95_km2"],
            stats["LPD50_loss_at_95_km2"],
        ],
        [
            7634953,
            source["B_loss"]["imaged_km2"],
            8512.035240162164,
            source["B_loss"]["hub_equiv_missed_km2"],
            central,
            worst,
        ],
        rtol=1e-10,
    )
    stats.update(
        k=k,
        k_LPD50=floor,
        calibrated_loss_at_90_km2=central * 0.90 / 0.95,
        LPD50_loss_at_90_km2=worst * 0.90 / 0.95,
    )
    for row in native.values():
        total = 1 - row.pop("detected")
        row["off_map"] = 1 - row.pop("mapped")
        for key in row:
            row[key] /= total
        row["p_no_detection"] = total
    return grid, stats, tiles, native


def integrate(prior, grid, law, sigma, *, coarse=False, detail=False):
    """Condition once on the domain and then on non-detection.

    Within a bin, spread probability by area. Area missing from native imagery
    tiles gets zero detection credit. The Gaussian extends beyond both edges.
    """
    full = grid["searched"] + grid["uncovered"] + grid["outside"]
    if np.any(full <= 0):
        raise ValueError("Empty geometry bin")
    # CDF differences on the negative side avoid cancellation in the tails.
    half = np.diff(ndtr(OFF[: len(OFF) // 2 + 1] / sigma))
    offset = np.r_[half, half[::-1]]
    tails = 2 * ndtr(-65 / sigma)
    CHECK(offset.sum() + tails, 1.0, atol=1e-14, rtol=0)
    density = prior[:, None] * offset / full
    if coarse:  # 0.05 degree by 2.5 NM. Keep 39.2 S as a boundary.
        mass = prior.reshape(-1, 5).sum(axis=1)
        area = full.reshape(len(mass), 5, -1, 5).sum(axis=(1, 3))
        coarse_density = mass[:, None] * offset.reshape(-1, 5).sum(axis=1) / area
        density = coarse_density.repeat(5, axis=0).repeat(5, axis=1)
    u = grid["uncovered"] * density
    s = grid["searched"] * density
    r = grid[law] * density
    g = grid["outside"] * density
    t = prior * tails
    residual = (u + r + g).sum(axis=1) + t
    pre = (u + s + g).sum(axis=1) + t
    if not coarse:
        CHECK(pre, prior, rtol=1e-12, atol=1e-15)
    if np.any(r < 0) or np.any(r > s + 1e-14):
        raise ValueError("Invalid detection likelihood")
    total = residual.sum()
    mapped = (u + r).sum()
    CHECK(total + (s - r).sum(), 1, atol=2e-13, rtol=0)
    y = LAT[:-1, None]
    x = (OFF[1:] + OFF[:-1]) / 2
    core = np.abs(x) <= 25
    nw = (x < -25) & (x >= -45)
    se = (x > 25) & (x <= 45)
    south = y >= 39.2
    tail = south[:, 0]

    def entry(before, after):
        return {"prior": before, "remaining": after, "posterior": after / total}

    def gap(mask):
        mass = (u * mask).sum()
        return entry(mass, mass)

    parts = {
        "searched": entry(s.sum(), r.sum()),
        "uncovered_south_0_25": gap(south & core),
        "uncovered_rest_0_25": gap(~south & core),
        "uncovered_NW_25_45": gap(nw),
        "uncovered_SE_25_45": gap(se),
        "uncovered_45_65": gap(np.abs(x) > 45),
        "off_map_within_65": entry(g.sum(), g.sum()),
        "beyond_65": entry(t.sum(), t.sum()),
    }
    for key, target in (("prior", 1.0), ("remaining", total), ("posterior", 1.0)):
        CHECK(sum(v[key] for v in parts.values()), target, atol=2e-13, rtol=0)
    out = {
        "p_no_detection": total,
        "p_detection": 1 - total,
        "partition": parts,
        "south_all_offsets": entry(pre[tail].sum(), residual[tail].sum()),
        "off_map_total": entry(g.sum() + t.sum(), g.sum() + t.sum()),
        "mapped_total": entry((s + u).sum(), mapped),
    }
    if not detail:
        return out

    def band(lo, hi):
        select = (y[:, 0] >= lo) & (y[:, 0] < hi)
        row = entry(pre[select].sum(), residual[select].sum())
        row.update(
            searched_posterior=r[select].sum() / total,
            uncovered_core_posterior=u[select][:, core].sum() / total,
            uncovered_NW_25_45_posterior=u[select][:, nw].sum() / total,
            uncovered_SE_25_45_posterior=u[select][:, se].sum() / total,
            uncovered_45_65_posterior=u[select][:, np.abs(x) > 45].sum() / total,
            off_map_posterior=(g[select].sum() + t[select].sum()) / total,
        )
        CHECK(
            sum(v for k, v in row.items() if k.endswith("_posterior")), row["posterior"], rtol=0, atol=1e-13
        )
        return row

    out["latitude_bands_S"] = {
        f"{i:g}_{j:g}": band(i, j) for i, j in zip([*range(32, 40), 39.2], [*range(33, 40), 39.2, 40])
    }
    CHECK(sum(v["posterior"] for v in out["latitude_bands_S"].values()), 1, rtol=0, atol=1e-13)
    out["quarter_degree_posterior_N_to_S"] = (residual.reshape(-1, 25).sum(axis=1) / total).tolist()
    out["mapped_only_partition"] = {
        k: v["remaining"] / mapped for k, v in parts.items() if k not in ("off_map_within_65", "beyond_65")
    }
    out["opus_boxes_uncovered"] = {
        "A_NW_37_38_30_45": gap((y >= 37) & (y < 38) & (x < -30) & (x >= -45)),
        "B_NW_34_34.75_25_45": gap((y >= 34) & (y < 34.75) & nw),
        "C_south_39.4_40_0_15": gap((y >= 39.4) & (np.abs(x) <= 15)),
        "D_SE_33.75_35_20_45": gap((y >= 33.75) & (y < 35) & (x > 20) & (x <= 45)),
    }
    out["flanks_all_coverage"] = {}
    for name, mask in [("NW_25_45", nw), ("SE_25_45", se)]:
        out["flanks_all_coverage"][name] = entry((s + u + g)[:, mask].sum(), (r + u + g)[:, mask].sum())
    return out


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument("--data-root", type=Path, default=ROOT.parents[1], help="open-science directory")
    parser.add_argument(
        "--output", type=Path, default=ROOT / "results/unified_posterior.json", help="JSON file"
    )
    args = parser.parse_args()
    base = args.data_root / "mh370_megaswarms_1223"
    astra = base / "swarm_astra63/track1_bto_bfo_radar_kinematics/results"
    opus = base / "swarm_opus56/track2_sonar_gaps_bathymetry_search"
    hub = base / "corpus_mh370_hub/codex"
    fixes = args.data_root / "mh370_search_theory_1213/s34_35_coverage/sources/oi2025/csv"
    paths = {
        "draws": astra / "replay_draws.npz",
        "paired": astra / "paired.csv",
        "messages": hub / "markclockdata/messages.csv",
        "arc": hub / "markgrid/raw/doc.kml",
        "calibration": opus / "results/pod_calibration.json",
    }
    for t in range(32, 40):
        paths[f"px_{t}"] = opus / f"data_cache/px_{t}.npz"
    for name in ("7806_phase1", "7806_phase2", "8605_phase3", "8605_live"):
        paths[name] = fixes / f"caption_{name}.csv"
    hashes = {}
    for path in paths.values():
        with path.open("rb") as f:
            hashes[str(path.relative_to(args.data_root))] = hashlib.file_digest(f, "sha256").hexdigest()
    priors, replay = trajectories(paths)
    y, x = arc(paths["arc"])
    grid, terrain, tiles, native = sonar(paths, opus_reference(priors["252"], y, x))
    grid["outside"] = outside_area(tiles, y, x)
    # Independent geometry check using the Opus small-circle area approximation.
    length = np.linalg.norm(np.diff(xyz(y, x), axis=0), axis=1)
    arc_km = np.diff(np.interp([-40, -32], y, np.r_[0, np.cumsum(length)]))[0]
    area = sum(grid[k].sum() for k in ("searched", "uncovered", "outside"))
    CHECK(area, arc_km * 130 * NM, rtol=0.002)
    terrain.update(
        arc_length_km=arc_km,
        area_32_40_within_65_km2=area,
        off_map_within_65_km2=grid["outside"].sum(),
        searched_in_domain_km2=grid["searched"].sum(),
        uncovered_in_domain_km2=grid["uncovered"].sum(),
    )
    scenarios = {}
    for name in (
        MAIN,
        "252_LPD50_90",
        "252_calibrated_95",
        "252_LPD50_95",
        "252_original_90",
        "240_original_90",
        "240_calibrated_90",
        "252_coarser",
    ):
        hz, law = name.split("_", 1)
        coarse = law == "coarser"
        if coarse:
            law = "calibrated_90"
        scenarios[name] = {
            str(sd): integrate(priors[hz], grid, law, sd, coarse=coarse, detail=name == MAIN) for sd in WIDTHS
        }
    primary = scenarios.pop(MAIN)
    for row in primary.values():
        row["joint_domain_and_no_detection_full_replay"] = (
            replay["252"]["inside_32_40"] * row["p_no_detection"]
        )
    seed_check = {}
    for seed, p in priors.items():
        if seed in ("240", "252"):
            continue
        seed_check[seed] = {}
        for sd in WIDTHS:
            q = integrate(p, grid, "calibrated_90", sd)
            seed_check[seed][str(sd)] = dict(
                p_no_detection=q["p_no_detection"],
                south_all_posterior=q["south_all_offsets"]["posterior"],
                **{k: v["posterior"] for k, v in q["partition"].items()},
            )
    out = {
        "interpretation": "Conditional model calculation only. This analysis does not locate the aircraft.",
        "model": {
            "primary": MAIN,
            "domain": "32 to 40 degrees S, seventh-arc crossing, not pixel latitude",
            "sigma_NM": list(WIDTHS),
            "bins": "0.01 degree by 0.5 NM, uniform by pixel area within cell",
            "offset": "Normal(0,sigma^2), negative NW. Tails beyond 65 NM retained.",
            "coverage": "GA maximum fraction >=0.5, OI 2018 trace, inferred Armada dwell 3.2 km",
            "miss": "Product of pass miss probabilities. Zero detection credit off map.",
            "prior": "Before search, conditional on arc crossing in domain",
            "remaining": "Joint probability of region and non-detection given domain",
            "posterior": "remaining / p_no_detection. Only partition categories are additive across regions.",
            "mapped_only_partition": "Posterior renormalized over native pixels only",
            "south_all_offsets": "39.2 to 40 S across all offsets, including searched and off-map",
            "sensitivity": "Suffix 90 or 95 is flat ATSB POD in percent. Coarser uses central POD and 0.05 degree by 2.5 NM.",
            "opus_reference": "Opus 0.25 degree x 2.5 NM mapping with corrected prior. Selected posterior shares and p_no_detection.",
        },
        "opus_reference": native,
        "replay": replay,
        "terrain": terrain,
        "primary": primary,
        "sensitivity": scenarios,
        "by_seed": seed_check,
        "likelihood_ratio_vs_10": {
            sd: row["p_no_detection"] / primary["10"]["p_no_detection"] for sd, row in primary.items()
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
        "inputs_sha256": hashes,
    }
    payload = json.dumps(out, indent=2, allow_nan=False) + "\n"
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(payload)
    for sd, row in primary.items():
        print(
            sd,
            "NM  P(no detection)",
            row["p_no_detection"],
            "posterior",
            {k: round(float(v["posterior"]), 7) for k, v in row["partition"].items()},
        )


if __name__ == "__main__":
    main()
