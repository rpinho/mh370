"""Military & civil primary radar line-of-sight, 4/3 R_e radio horizon,
and terrain-screening engine for the MH370 18:22-19:41 UTC IGOGU hold audit.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

R_EARTH_KM = 6371.0088
R_EFF_KM = (4.0 / 3.0) * R_EARTH_KM  # Standard 4/3 Earth atmospheric refraction model
NM_TO_KM = 1.852
FT_TO_M = 0.3048


@dataclass(frozen=True)
class RadarSite:
    name: str
    code: str
    country: str
    lat_deg: float
    lon_deg: float
    elev_m: float
    max_range_nm: float
    status_2014_03_07: str
    notes: str


@dataclass(frozen=True)
class TerrainPeak:
    name: str
    lat_deg: float
    lon_deg: float
    elev_m: float
    radius_km: float


# 2014 Regional Primary Radar Sites
RADAR_SITES: List[RadarSite] = [
    RadarSite(
        name="RMAF Western Hill (Penang)",
        code="RMAF_WESTERN_HILL",
        country="Malaysia",
        lat_deg=5.424,
        lon_deg=100.252,
        elev_m=830.0,
        max_range_nm=245.0,
        status_2014_03_07="ACTIVE (confirmed last MH370 return at 18:22:12 UTC ~230-240 NM WNW)",
        notes="Hilltop long-range 3D primary radar (Alenia RAT-31DL / Marconi Martello class); ~240-250 NM instrumented range.",
    ),
    RadarSite(
        name="RMAF Butterworth AFB (Penang)",
        code="RMAF_BUTTERWORTH",
        country="Malaysia",
        lat_deg=5.460,
        lon_deg=100.390,
        elev_m=10.0,
        max_range_nm=200.0,
        status_2014_03_07="ACTIVE (command & control hub for Western Hill; low-elevation airfield radar)",
        notes="Prompt reference coordinate (5.46N, 100.39E); sea-level airfield site has tighter horizon than Western Hill.",
    ),
    RadarSite(
        name="IAF/IN Car Nicobar",
        code="IAF_CAR_NICOBAR",
        country="India",
        lat_deg=9.150,
        lon_deg=92.820,
        elev_m=15.0,
        max_range_nm=200.0,
        status_2014_03_07="AS-REQUIRED / INTERMITTENT (Indian military stated A&N radars were not 24/7 overnight in 2014)",
        notes="AFS Car Nicobar; closest Indian radar to IGOGU/ANOKO corridor.",
    ),
    RadarSite(
        name="IAF/IN Port Blair (Andaman)",
        code="IAF_PORT_BLAIR",
        country="India",
        lat_deg=11.650,
        lon_deg=92.730,
        elev_m=80.0,
        max_range_nm=250.0,
        status_2014_03_07="AS-REQUIRED / INTERMITTENT (not continuously manned overnight in March 2014)",
        notes="INS Utkrosh / Port Blair primary air defense radar.",
    ),
    RadarSite(
        name="RTAF Phuket (Khao Mai Thao Sip Song)",
        code="RTAF_PHUKET",
        country="Thailand",
        lat_deg=8.110,
        lon_deg=98.310,
        elev_m=529.0,
        max_range_nm=240.0,
        status_2014_03_07="ACTIVE (detected MH370 earlier near Strait of Malacca; lost track to the west)",
        notes="Royal Thai Air Force southern primary radar on Phuket highland ridge (~529 m ASL).",
    ),
    RadarSite(
        name="TNI-AU Satrad 233 Sabang (Pulau Weh)",
        code="TNIAU_SABANG",
        country="Indonesia",
        lat_deg=5.890,
        lon_deg=95.320,
        elev_m=220.0,
        max_range_nm=220.0,
        status_2014_03_07="OFFICIALLY OFF OVERNIGHT (Indonesian Air Force stated Sabang primary radar was switched off)",
        notes="Plessey AR-325 / Thomson class primary radar on Pulau Weh; would have direct LOS to IGOGU/Aceh hold if active.",
    ),
    RadarSite(
        name="TNI-AU Satrad 231 Lhokseumawe (Aceh)",
        code="TNIAU_LHOKSEUMAWE",
        country="Indonesia",
        lat_deg=5.230,
        lon_deg=96.950,
        elev_m=30.0,
        max_range_nm=220.0,
        status_2014_03_07="OFFICIALLY OFF / NO DETECTION (Aceh primary radar off overnight; also terrain-screened to the west)",
        notes="Thomson TRS-2215 / Master-T class; line-of-sight W/WNW crosses northern Sumatra Barisan highlands.",
    ),
]


# Major terrain massifs along Sumatra / Nicobar / Malay Peninsula radar rays
TERRAIN_PEAKS: List[TerrainPeak] = [
    TerrainPeak("Mount Seulawah Agam (Aceh)", 5.448, 95.658, 1810.0, 22.0),
    TerrainPeak("Aceh Northern Barisan Ridge", 5.200, 95.850, 1650.0, 30.0),
    TerrainPeak("Mount Peuet Sague (Aceh)", 4.914, 96.329, 2801.0, 25.0),
    TerrainPeak("Mount Geureudong (Aceh)", 4.813, 96.817, 2885.0, 25.0),
    TerrainPeak("Aceh West Coast Highlands", 5.250, 95.480, 1250.0, 20.0),
    TerrainPeak("Pulau Weh Summit", 5.820, 95.300, 617.0, 8.0),
    TerrainPeak("Mount Thullier (Great Nicobar)", 7.130, 93.800, 642.0, 18.0),
    TerrainPeak("Gunung Jerai (Kedah)", 5.787, 100.434, 1217.0, 12.0),
]


def great_circle_km_and_bearing(
    lat1_deg: float, lon1_deg: float, lat2_deg: float, lon2_deg: float
) -> Tuple[float, float]:
    """Exact spherical great-circle distance (km) and initial true bearing (deg)."""
    phi1, phi2 = np.deg2rad(lat1_deg), np.deg2rad(lat2_deg)
    dphi = phi2 - phi1
    dlam = np.deg2rad(lon2_deg - lon1_deg)

    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlam / 2.0) ** 2
    c = 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    dist_km = float(R_EARTH_KM * c)

    y = np.sin(dlam) * np.cos(phi2)
    x = np.cos(phi1) * np.sin(phi2) - np.sin(phi1) * np.cos(phi2) * np.cos(dlam)
    brg_deg = float((np.rad2deg(np.arctan2(y, x)) + 360.0) % 360.0)
    return dist_km, brg_deg


def radar_horizon_km(h_radar_m: float, h_target_m: float) -> float:
    """Exact 4/3 R_e radio horizon distance (km) over smooth Earth."""
    hr_km = max(h_radar_m, 0.0) / 1000.0
    ht_km = max(h_target_m, 0.0) / 1000.0
    d1 = np.sqrt(2.0 * R_EFF_KM * hr_km + hr_km * hr_km)
    d2 = np.sqrt(2.0 * R_EFF_KM * ht_km + ht_km * ht_km)
    return float(d1 + d2)


def ray_elevation_deg(h_radar_m: float, h_point_m: float, dist_km: float) -> float:
    """Exact refracted-Earth (4/3 R_e) elevation angle (deg) from radar to point at dist_km."""
    if dist_km <= 1e-6:
        return 90.0 if h_point_m >= h_radar_m else -90.0
    r0 = R_EFF_KM + h_radar_m / 1000.0
    r1 = R_EFF_KM + h_point_m / 1000.0
    psi = dist_km / R_EFF_KM
    num = r1 * np.cos(psi) - r0
    den = r1 * np.sin(psi)
    return float(np.rad2deg(np.arctan2(num, den)))


def min_detectable_alt_ft(
    h_radar_m: float, dist_km: float, mask_elev_deg: float
) -> float:
    """Minimum target altitude (ft ASL) visible at dist_km above a screening elevation angle."""
    r0 = R_EFF_KM + h_radar_m / 1000.0
    theta = np.deg2rad(mask_elev_deg)
    psi = dist_km / R_EFF_KM
    if theta + psi >= 0.49 * np.pi:
        return 1e6
    r_min = r0 * np.cos(theta) / np.cos(theta + psi)
    h_min_m = max(0.0, (r_min - R_EFF_KM) * 1000.0)
    return float(h_min_m / FT_TO_M)


def terrain_mask_angle_deg(
    radar: RadarSite, target_lat: float, target_lon: float, target_dist_km: float
) -> Tuple[float, Optional[str]]:
    """Compute effective horizon/terrain screening elevation angle (deg) along ray.

    Checks both smooth-Earth tangent horizon (negative angle for hilltop radars)
    and any TerrainPeak intersecting the great-circle segment between radar and target.
    """
    r0 = R_EFF_KM + max(radar.elev_m, 0.0) / 1000.0
    # Smooth-Earth tangent grazing angle (<= 0 deg)
    theta_earth_deg = float(-np.rad2deg(np.arccos(np.clip(R_EFF_KM / r0, -1.0, 1.0))))
    best_mask_deg = theta_earth_deg
    blocker_name: Optional[str] = None

    _, brg_rt = great_circle_km_and_bearing(radar.lat_deg, radar.lon_deg, target_lat, target_lon)

    for peak in TERRAIN_PEAKS:
        d_rp, brg_rp = great_circle_km_and_bearing(
            radar.lat_deg, radar.lon_deg, peak.lat_deg, peak.lon_deg
        )
        if d_rp < 2.0 or d_rp >= target_dist_km:
            continue
        # Angular offset from ray
        d_az = abs(((brg_rp - brg_rt + 180.0) % 360.0) - 180.0)
        if d_az > 45.0:
            continue
        cross_track_km = d_rp * np.sin(np.deg2rad(d_az))
        if cross_track_km <= peak.radius_km:
            # Effective peak height tapers smoothly across massif radius (parabolic profile)
            frac = cross_track_km / peak.radius_km
            eff_h_m = peak.elev_m * (1.0 - 0.5 * frac * frac)
            el_obs = ray_elevation_deg(radar.elev_m, eff_h_m, d_rp)
            if el_obs > best_mask_deg:
                best_mask_deg = el_obs
                blocker_name = peak.name

    return best_mask_deg, blocker_name


def evaluate_radar_point(
    radar: RadarSite, target_lat: float, target_lon: float, target_fl: float
) -> Dict[str, object]:
    """Evaluate range, 4/3 R_e horizon, terrain masking, and visibility for one point."""
    dist_km, brg_deg = great_circle_km_and_bearing(
        radar.lat_deg, radar.lon_deg, target_lat, target_lon
    )
    dist_nm = dist_km / NM_TO_KM
    h_target_m = target_fl * 100.0 * FT_TO_M

    hor_km = radar_horizon_km(radar.elev_m, h_target_m)
    hor_nm = hor_km / NM_TO_KM
    el_target_deg = ray_elevation_deg(radar.elev_m, h_target_m, dist_km)
    mask_deg, blocker = terrain_mask_angle_deg(radar, target_lat, target_lon, dist_km)
    floor_ft = min_detectable_alt_ft(radar.elev_m, dist_km, mask_deg)

    in_horizon = dist_km <= hor_km
    clears_terrain = el_target_deg > mask_deg
    in_instrumented_range = dist_nm <= radar.max_range_nm
    geometrically_visible = bool(in_horizon and clears_terrain and in_instrumented_range)

    return {
        "radar_code": radar.code,
        "radar_name": radar.name,
        "range_nm": round(dist_nm, 2),
        "range_km": round(dist_km, 2),
        "bearing_deg": round(brg_deg, 1),
        "horizon_nm": round(hor_nm, 2),
        "max_range_nm": radar.max_range_nm,
        "target_elev_deg": round(el_target_deg, 3),
        "mask_elev_deg": round(mask_deg, 3),
        "terrain_blocker": blocker,
        "radar_floor_ft": round(floor_ft, 0),
        "in_horizon": bool(in_horizon),
        "clears_terrain": bool(clears_terrain),
        "in_instrumented_range": bool(in_instrumented_range),
        "geometrically_visible": geometrically_visible,
    }
