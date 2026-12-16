"""Boeing 777-200ER (Rolls-Royce Trent 892B-17, 9M-MRO) aerodynamic & fuel-burn physics
coupled to real 2014-03-07/08 NOAA/NCEP Reanalysis 1 upper-air wind & temperature fields.

Calibration baseline (ATSB 2014 / Boeing 9M-MRO / FPPM):
- Takeoff mass at KLIA (16:41 UTC): 223,500 kg
- Fuel on board at KLIA brake release: 49,100 kg (ZFW = 174,400 kg)
- Fuel remaining at 18:25 UTC (total): ~38,000 kg (range 37,500-38,500 kg)
  - Unusable / trapped tank fuel: ~500 kg -> nominal usable fuel at 18:25 UTC = 37,500 kg
    (sensitivity band: 37,000 to 38,500 kg usable)
- 9M-MRO airframe/engine fleet-age factor: +2.0% over book-new FPPM (ATSB/MAS baseline)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from scipy.interpolate import RegularGridInterpolator

# Physical constants (ICAO Standard Atmosphere)
G0 = 9.80665                 # m/s^2
R_AIR = 287.05287            # J/(kg K)
GAMMA_AIR = 1.4
P0_PA = 101325.0             # Pa
T0_K = 288.15                # K
LAPSE_K_M = 0.0065           # K/m (troposphere up to 11,000 m)
H_TROP_M = 11000.0           # m (~36,089 ft)
T_TROP_K = 216.65            # K
P_TROP_PA = 22632.06         # Pa
FT_TO_M = 0.3048
KT_TO_MS = 0.5144444444444445
MS_TO_KT = 1.0 / KT_TO_MS
NM_TO_M = 1852.0


def isa_atmosphere(alt_ft: float) -> Tuple[float, float, float, float]:
    """Return ICAO ISA (P_pa, T_isa_K, rho_isa_kgm3, a_isa_ms) at pressure altitude alt_ft."""
    h_m = alt_ft * FT_TO_M
    if h_m <= H_TROP_M:
        T = T0_K - LAPSE_K_M * h_m
        P = P0_PA * (T / T0_K) ** (G0 / (R_AIR * LAPSE_K_M))
    else:
        T = T_TROP_K
        P = P_TROP_PA * np.exp(-G0 * (h_m - H_TROP_M) / (R_AIR * T_TROP_K))
    rho = P / (R_AIR * T)
    a = np.sqrt(GAMMA_AIR * R_AIR * T)
    return float(P), float(T), float(rho), float(a)


def fl_to_hpa(fl: float) -> float:
    """Convert Flight Level (e.g. 350 for 35,000 ft) to ICAO pressure in hPa."""
    P_pa, _, _, _ = isa_atmosphere(fl * 100.0)
    return P_pa / 100.0


class RealAtmosphere2014:
    """Fast 4D quadrilinear interpolator for real 2014-03-07/08 NOAA/NCEP Reanalysis 1 u, v, T fields."""

    def __init__(self, npz_path: Path | None = None):
        if npz_path is None:
            npz_path = Path(__file__).resolve().parent / "data" / "ncep_20140307_08.npz"
        d = np.load(npz_path)
        self.t_sec = np.asarray(d["t_sec"], dtype=np.float64)
        self.level_hpa = np.asarray(d["level_hpa"], dtype=np.float64)
        self.lat = np.asarray(d["lat"], dtype=np.float64)
        self.lon = np.asarray(d["lon"], dtype=np.float64)
        self.uwnd = np.asarray(d["uwnd"], dtype=np.float64)
        self.vwnd = np.asarray(d["vwnd"], dtype=np.float64)
        self.air = np.asarray(d["air"], dtype=np.float64)

        self.log_p = np.log(self.level_hpa)
        self._t0 = float(self.t_sec[0])
        self._dt = float(self.t_sec[1] - self.t_sec[0])
        self._nt = len(self.t_sec)
        self._lat0 = float(self.lat[0])
        self._dlat = float(self.lat[1] - self.lat[0])
        self._nlat = len(self.lat)
        self._lon0 = float(self.lon[0])
        self._dlon = float(self.lon[1] - self.lon[0])
        self._nlon = len(self.lon)
        self._np = len(self.log_p)
        # Cache FL -> (p_idx, wp, T_isa_K)
        self._fl_cache: Dict[float, Tuple[int, float, float]] = {}

    def _fl_lookup(self, fl: float) -> Tuple[int, float, float]:
        cached = self._fl_cache.get(fl)
        if cached is not None:
            return cached
        P_pa, T_isa, _, _ = isa_atmosphere(fl * 100.0)
        lp = float(np.log(P_pa / 100.0))
        if lp <= self.log_p[0]:
            res = (0, 0.0, T_isa)
        elif lp >= self.log_p[-1]:
            res = (self._np - 2, 1.0, T_isa)
        else:
            ip = int(np.searchsorted(self.log_p, lp) - 1)
            wp = float((lp - self.log_p[ip]) / (self.log_p[ip + 1] - self.log_p[ip]))
            res = (ip, wp, T_isa)
        self._fl_cache[fl] = res
        return res

    def sample(self, t_sec: float, fl: float, lat_deg: float, lon_deg: float) -> Tuple[float, float, float, float]:
        """Return (u_ms, v_ms, T_K, delta_isa_C) via exact 4D quadrilinear interpolation."""
        ft = (t_sec - self._t0) / self._dt
        if ft <= 0.0:
            it, wt = 0, 0.0
        elif ft >= self._nt - 1:
            it, wt = self._nt - 2, 1.0
        else:
            it = int(ft)
            wt = ft - it

        ip, wp, T_isa = self._fl_lookup(fl)

        fla = (lat_deg - self._lat0) / self._dlat
        if fla <= 0.0:
            ila, wla = 0, 0.0
        elif fla >= self._nlat - 1:
            ila, wla = self._nlat - 2, 1.0
        else:
            ila = int(fla)
            wla = fla - ila

        flo = (lon_deg - self._lon0) / self._dlon
        if flo <= 0.0:
            ilo, wlo = 0, 0.0
        elif flo >= self._nlon - 1:
            ilo, wlo = self._nlon - 2, 1.0
        else:
            ilo = int(flo)
            wlo = flo - ilo

        mt, mp, mla, mlo = 1.0 - wt, 1.0 - wp, 1.0 - wla, 1.0 - wlo
        w00 = mla * mlo
        w01 = mla * wlo
        w10 = wla * mlo
        w11 = wla * wlo

        out = []
        for arr in (self.uwnd, self.vwnd, self.air):
            s00 = (
                w00 * arr[it, ip, ila, ilo]
                + w01 * arr[it, ip, ila, ilo + 1]
                + w10 * arr[it, ip, ila + 1, ilo]
                + w11 * arr[it, ip, ila + 1, ilo + 1]
            )
            s01 = (
                w00 * arr[it, ip + 1, ila, ilo]
                + w01 * arr[it, ip + 1, ila, ilo + 1]
                + w10 * arr[it, ip + 1, ila + 1, ilo]
                + w11 * arr[it, ip + 1, ila + 1, ilo + 1]
            )
            s10 = (
                w00 * arr[it + 1, ip, ila, ilo]
                + w01 * arr[it + 1, ip, ila, ilo + 1]
                + w10 * arr[it + 1, ip, ila + 1, ilo]
                + w11 * arr[it + 1, ip, ila + 1, ilo + 1]
            )
            s11 = (
                w00 * arr[it + 1, ip + 1, ila, ilo]
                + w01 * arr[it + 1, ip + 1, ila, ilo + 1]
                + w10 * arr[it + 1, ip + 1, ila + 1, ilo]
                + w11 * arr[it + 1, ip + 1, ila + 1, ilo + 1]
            )
            val = mt * (mp * s00 + wp * s01) + wt * (mp * s10 + wp * s11)
            out.append(float(val))
        return out[0], out[1], out[2], out[2] - T_isa


@dataclass(frozen=True)
class B777_200ER_Params:
    """Calibrated Boeing 777-200ER / Rolls-Royce Trent 892B-17 parameters (9M-MRO)."""
    # Airframe geometry (Boeing 777-200ER: S=427.8 m^2, b=60.93 m -> AR=8.68)
    wing_area_m2: float = 427.8
    aspect_ratio: float = 8.68
    oswald_e: float = 0.85
    cd0: float = 0.0148
    # Transonic drag-divergence model: M_dd = mdd_ref - mdd_cl_slope * (CL - 0.45)
    # Calibrated so clean L/D_max ~ 19.2, MRC ~ M0.81-0.82, LRC ~ M0.835-0.842 at FL350
    mdd_ref: float = 0.805
    mdd_cl_slope: float = 0.12
    cdw_coeff: float = 320.0
    # Trent 892B-17 cruise TSFC at M0.84, FL350, ISA: 15.60 g/(kN*s) = 0.551 lb/(lbf*hr)
    sfc_ref_kg_ns: float = 15.60e-6
    sfc_mach_slope: float = 0.30
    t_ref_k: float = 218.81         # ISA temperature at FL350 (35,000 ft)
    # 9M-MRO fleet-age degradation (+2.0% above book-new FPPM per ATSB/MAS audit)
    age_factor: float = 1.020
    # 9M-MRO mass & fuel baseline
    takeoff_mass_kg: float = 223500.0
    klia_fuel_kg: float = 49100.0
    zfw_kg: float = 174400.0
    fuel_1825_total_kg: float = 38000.0
    unusable_fuel_kg: float = 500.0

    @property
    def usable_fuel_1825_kg(self) -> float:
        return self.fuel_1825_total_kg - self.unusable_fuel_kg

    @property
    def mass_1825_kg(self) -> float:
        return self.zfw_kg + self.fuel_1825_total_kg

    @property
    def k_induced(self) -> float:
        return 1.0 / (np.pi * self.aspect_ratio * self.oswald_e)


DEFAULT_B777 = B777_200ER_Params()


def drag_polar(cl: float, mach: float, p: B777_200ER_Params = DEFAULT_B777) -> Tuple[float, float]:
    """Return (CD, L_over_D) for Boeing 777-200ER at given CL and Mach."""
    cd_i = p.k_induced * cl * cl
    m_dd = p.mdd_ref - p.mdd_cl_slope * (cl - 0.45)
    cd_w = p.cdw_coeff * (mach - m_dd) ** 4 if mach > m_dd else 0.0
    cd = p.cd0 + cd_i + cd_w
    return float(cd), float(cl / cd)


def fuel_flow_kg_s(
    mass_kg: float,
    fl: float,
    mach: float,
    T_amb_k: float,
    p: B777_200ER_Params = DEFAULT_B777,
) -> Dict[str, float]:
    """Compute instantaneous aerodynamic state & fuel flow (kg/s, kg/hr) in level cruise."""
    P_pa, T_isa_k, _, _ = isa_atmosphere(fl * 100.0)
    rho = P_pa / (R_AIR * T_amb_k)
    a_ms = np.sqrt(GAMMA_AIR * R_AIR * T_amb_k)
    tas_ms = mach * a_ms
    q_pa = 0.5 * rho * tas_ms * tas_ms  # = 0.5 * gamma * P * M^2 (independent of T!)

    weight_n = mass_kg * G0
    cl = weight_n / (q_pa * p.wing_area_m2)
    cd, l_over_d = drag_polar(cl, mach, p)
    thrust_n = q_pa * p.wing_area_m2 * cd

    # Trent 892 TSFC scales with sqrt(T_amb / T_ref) and Mach
    sfc = (
        p.sfc_ref_kg_ns
        * (1.0 + p.sfc_mach_slope * (mach - 0.84))
        * np.sqrt(T_amb_k / p.t_ref_k)
        * p.age_factor
    )
    ff_kg_s = thrust_n * sfc
    ff_kg_hr = ff_kg_s * 3600.0
    tas_kt = tas_ms * MS_TO_KT
    spec_range_nm_per_t = (tas_kt / ff_kg_hr) * 1000.0

    return {
        "tas_ms": float(tas_ms),
        "tas_kt": float(tas_kt),
        "cl": float(cl),
        "cd": float(cd),
        "l_over_d": float(l_over_d),
        "thrust_kn": float(thrust_n / 1000.0),
        "sfc_g_kns": float(sfc * 1e6),
        "ff_kg_s": float(ff_kg_s),
        "ff_kg_hr": float(ff_kg_hr),
        "sr_nm_per_t": float(spec_range_nm_per_t),
        "delta_isa_c": float(T_amb_k - T_isa_k),
    }


def compute_mrc_lrc_mach(
    mass_kg: float,
    fl: float,
    T_amb_k: float,
    p: B777_200ER_Params = DEFAULT_B777,
) -> Tuple[float, float]:
    """Compute instantaneous Maximum Range Cruise (MRC) and Long Range Cruise (LRC) Mach (vectorized)."""
    P_pa, _, _, _ = isa_atmosphere(fl * 100.0)
    a_ms = np.sqrt(GAMMA_AIR * R_AIR * T_amb_k)
    m_grid = np.linspace(0.76, 0.87, 111)
    q_pa = 0.5 * GAMMA_AIR * P_pa * m_grid * m_grid
    cl = (mass_kg * G0) / (q_pa * p.wing_area_m2)
    m_dd = p.mdd_ref - p.mdd_cl_slope * (cl - 0.45)
    cd_w = np.where(m_grid > m_dd, p.cdw_coeff * np.maximum(m_grid - m_dd, 0.0) ** 4, 0.0)
    cd = p.cd0 + p.k_induced * cl * cl + cd_w
    thrust = q_pa * p.wing_area_m2 * cd
    sfc = (
        p.sfc_ref_kg_ns
        * (1.0 + p.sfc_mach_slope * (m_grid - 0.84))
        * np.sqrt(T_amb_k / p.t_ref_k)
        * p.age_factor
    )
    sr = (m_grid * a_ms) / (thrust * sfc)
    i_max = int(np.argmax(sr))
    mrc = float(m_grid[i_max])
    sr_target = 0.99 * sr[i_max]
    lrc = mrc
    for i in range(i_max, len(m_grid) - 1):
        if sr[i] >= sr_target >= sr[i + 1]:
            frac = (sr[i] - sr_target) / max(sr[i] - sr[i + 1], 1e-12)
            lrc = float(m_grid[i] + frac * (m_grid[i + 1] - m_grid[i]))
            break
    return mrc, lrc


def post_flameout_glide(
    start_fl: float,
    l_over_d: float,
    wind_along_kt: float = 0.0,
    mean_glide_tas_kt: float = 285.0,
    end_fl: float = 0.0,
) -> Dict[str, float]:
    """Compute maximum post-flameout glide distance (air NM and ground NM) and glide time.

    Standard Boeing 777-200ER best-glide speed ~240-250 KIAS (mean TAS ~285 kt from FL350 to SL).
    Clean L/D ~ 17-19; with RAT deployed + windmilling Trent 892 engines, effective L/D ~ 15-17.
    """
    dh_ft = (start_fl - end_fl) * 100.0
    dh_nm = (dh_ft * FT_TO_M) / NM_TO_M
    air_dist_nm = dh_nm * l_over_d
    glide_time_hr = air_dist_nm / mean_glide_tas_kt
    ground_dist_nm = air_dist_nm + wind_along_kt * glide_time_hr
    sink_rate_fpm = dh_ft / (glide_time_hr * 60.0)
    return {
        "start_fl": float(start_fl),
        "l_over_d": float(l_over_d),
        "air_dist_nm": float(air_dist_nm),
        "ground_dist_nm": float(ground_dist_nm),
        "glide_time_min": float(glide_time_hr * 60.0),
        "sink_rate_fpm": float(sink_rate_fpm),
        "wind_along_kt": float(wind_along_kt),
    }


if __name__ == "__main__":
    # Quick calibration sanity check against Boeing 777-200ER FPPM / ATSB 2014 baseline
    _, T350_isa, _, _ = isa_atmosphere(35000.0)
    for mass in (212400.0, 195000.0, 180000.0):
        st = fuel_flow_kg_s(mass, 350.0, 0.84, T350_isa)
        mrc, lrc = compute_mrc_lrc_mach(mass, 350.0, T350_isa)
        print(
            f"FL350 M0.84 ISA mass={mass/1000:5.1f}t: CL={st['cl']:.3f}, L/D={st['l_over_d']:.2f}, "
            f"FF={st['ff_kg_hr']:.0f} kg/hr, TAS={st['tas_kt']:.1f} kt, MRC={mrc:.3f}, LRC={lrc:.3f}"
        )
    for fl in (290.0, 300.0, 350.0, 390.0, 400.0):
        _, T_isa, _, _ = isa_atmosphere(fl * 100.0)
        st = fuel_flow_kg_s(195000.0, fl, 0.84, T_isa)
        print(
            f"FL{int(fl)} M0.84 ISA mass=195.0t: CL={st['cl']:.3f}, L/D={st['l_over_d']:.2f}, "
            f"FF={st['ff_kg_hr']:.0f} kg/hr, TAS={st['tas_kt']:.1f} kt"
        )
