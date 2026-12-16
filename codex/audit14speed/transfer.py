# Source functions from Study 14, MIT licence
from typing import Dict,Any,List,Tuple
import numpy as np
import math
from scipy.special import erf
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


