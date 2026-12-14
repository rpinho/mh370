"""First-principles hydrodynamic impact-energy & structural load physics for 9M-MRO (Boeing 777-200ER)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math

KT_TO_M_S = 0.5144444444444445
FPM_TO_M_S = 0.00508
RHO_SEAWATER_KG_M3 = 1025.0
C_SOUND_SEAWATER_M_S = 1500.0
M_9M_MRO_EOF_KG = 174_700.0  # End-of-flight fuel-exhausted mass (consistent with prior MH370 energy studies)
J_PER_KG_TNT = 4.184e6

# Typical aluminum-alloy fuselage skin & composite honeycomb local crush / rupture pressure scale (0.15-0.50 MPa)
FUSELAGE_RUPTURE_PRESSURE_MPA = 0.30


@dataclass(frozen=True)
class ImpactRegimeMetrics:
    name: str
    description: str
    total_speed_kt: float
    vertical_speed_fpm: float
    total_speed_m_s: float
    vertical_speed_m_s: float
    flight_path_angle_deg: float
    total_ke_gj: float
    total_ke_kg_tnt: float
    vertical_ke_gj: float
    stagnation_q_total_mpa: float
    stagnation_q_vertical_mpa: float
    water_hammer_vertical_mpa: float
    vertical_q_ratio_vs_us1549: float
    total_ke_ratio_vs_us1549: float
    exceeds_hull_rupture_factor: float


def compute_impact_metrics(
    name: str,
    description: str,
    total_speed_kt: float,
    vertical_speed_fpm: float,
    mass_kg: float = M_9M_MRO_EOF_KG,
    ref_us1549_q_vert_mpa: float | None = None,
    ref_us1549_ke_gj: float | None = None,
) -> ImpactRegimeMetrics:
    """Compute exact kinetic energy, hydrodynamic stagnation pressure, and water-hammer peak."""
    v_tot = total_speed_kt * KT_TO_M_S
    v_vert = abs(vertical_speed_fpm) * FPM_TO_M_S
    if v_vert > v_tot:
        # Ensure physically consistent total speed >= vertical speed
        v_tot = v_vert
        total_speed_kt = v_tot / KT_TO_M_S

    fpa_deg = math.degrees(math.asin(min(1.0, v_vert / v_tot))) if v_tot > 0 else 0.0
    ke_tot_j = 0.5 * mass_kg * v_tot * v_tot
    ke_vert_j = 0.5 * mass_kg * v_vert * v_vert
    q_tot_pa = 0.5 * RHO_SEAWATER_KG_M3 * v_tot * v_tot
    q_vert_pa = 0.5 * RHO_SEAWATER_KG_M3 * v_vert * v_vert
    p_wh_pa = RHO_SEAWATER_KG_M3 * C_SOUND_SEAWATER_M_S * v_vert

    ke_tot_gj = ke_tot_j / 1e9
    ke_vert_gj = ke_vert_j / 1e9
    q_tot_mpa = q_tot_pa / 1e6
    q_vert_mpa = q_vert_pa / 1e6
    p_wh_mpa = p_wh_pa / 1e6

    q_ratio = q_vert_mpa / ref_us1549_q_vert_mpa if ref_us1549_q_vert_mpa else 1.0
    ke_ratio = ke_tot_gj / ref_us1549_ke_gj if ref_us1549_ke_gj else 1.0

    return ImpactRegimeMetrics(
        name=name,
        description=description,
        total_speed_kt=round(total_speed_kt, 2),
        vertical_speed_fpm=round(-abs(vertical_speed_fpm), 1),
        total_speed_m_s=round(v_tot, 2),
        vertical_speed_m_s=round(v_vert, 2),
        flight_path_angle_deg=round(fpa_deg, 2),
        total_ke_gj=round(ke_tot_gj, 4),
        total_ke_kg_tnt=round(ke_tot_j / J_PER_KG_TNT, 1),
        vertical_ke_gj=round(ke_vert_gj, 4),
        stagnation_q_total_mpa=round(q_tot_mpa, 4),
        stagnation_q_vertical_mpa=round(q_vert_mpa, 4),
        water_hammer_vertical_mpa=round(p_wh_mpa, 2),
        vertical_q_ratio_vs_us1549=round(q_ratio, 1),
        total_ke_ratio_vs_us1549=round(ke_ratio, 2),
        exceeds_hull_rupture_factor=round(q_vert_mpa / FUSELAGE_RUPTURE_PRESSURE_MPA, 2),
    )


def build_b777_impact_regime_table() -> dict:
    """Compare B777-200ER (9M-MRO, 174,700 kg) water-impact energetics across canonical regimes."""
    base = compute_impact_metrics(
        name="H2a_controlled_ditching_flaps20_30",
        description="Controlled ditching (US1549-like: Flaps 20-30, 135 kt, -780 fpm, wings level)",
        total_speed_kt=135.0,
        vertical_speed_fpm=-780.0,
    )
    regimes = [
        base,
        compute_impact_metrics(
            name="H2b_unconfigured_ditching_flaps0",
            description="Unconfigured/failed-flap ditching (ET961-like: Flaps 0, 175 kt, -1,500 fpm, 10 deg bank)",
            total_speed_kt=175.0,
            vertical_speed_fpm=-1500.0,
            ref_us1549_q_vert_mpa=base.stagnation_q_vertical_mpa,
            ref_us1549_ke_gj=base.total_ke_gj,
        ),
        compute_impact_metrics(
            name="H1_stall_af447_like",
            description="High-sink-rate deep stall (AF447-like: Flaps 0, 152 kt total, -10,900 fpm)",
            total_speed_kt=152.0,
            vertical_speed_fpm=-10900.0,
            ref_us1549_q_vert_mpa=base.stagnation_q_vertical_mpa,
            ref_us1549_ke_gj=base.total_ke_gj,
        ),
        compute_impact_metrics(
            name="H1_steep_dive_worker5_low",
            description="Steep accelerating dive lower bound (Worker 5 H1b at 00:19:37: Flaps 0, 320 kt, -14,916 fpm)",
            total_speed_kt=320.0,
            vertical_speed_fpm=-14916.0,
            ref_us1549_q_vert_mpa=base.stagnation_q_vertical_mpa,
            ref_us1549_ke_gj=base.total_ke_gj,
        ),
        compute_impact_metrics(
            name="H1_steep_dive_worker5_high",
            description="Steep accelerating spiral dive (Worker 5 H3 at 00:19:37+: Flaps 0, 400 kt, -18,532 fpm)",
            total_speed_kt=400.0,
            vertical_speed_fpm=-18532.0,
            ref_us1549_q_vert_mpa=base.stagnation_q_vertical_mpa,
            ref_us1549_ke_gj=base.total_ke_gj,
        ),
        compute_impact_metrics(
            name="H1_extreme_dive_ms990_like",
            description="Terminal high-speed dive (MS990/SR111-like: Flaps 0, 450 kt, -25,000 fpm)",
            total_speed_kt=450.0,
            vertical_speed_fpm=-25000.0,
            ref_us1549_q_vert_mpa=base.stagnation_q_vertical_mpa,
            ref_us1549_ke_gj=base.total_ke_gj,
        ),
    ]

    # Exact flap-retraction kinetic energy penalty (clean 175-185 kt vs Flaps 20-30 135 kt)
    ke_penalty_175_vs_135 = (175.0 / 135.0) ** 2 - 1.0
    ke_reduction_flaps = 1.0 - (135.0 / 180.0) ** 2

    return {
        "aircraft_mass_kg": M_9M_MRO_EOF_KG,
        "seawater_density_kg_m3": RHO_SEAWATER_KG_M3,
        "hull_rupture_reference_mpa": FUSELAGE_RUPTURE_PRESSURE_MPA,
        "flap_retraction_ke_penalty_175_vs_135_pct": round(100.0 * ke_penalty_175_vs_135, 1),
        "flap_deployment_ke_reduction_180_to_135_pct": round(100.0 * ke_reduction_flaps, 1),
        "regimes": [asdict(r) for r in regimes],
    }
