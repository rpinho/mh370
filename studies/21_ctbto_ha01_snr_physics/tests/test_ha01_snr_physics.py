"""Unit & physics verification tests for MH370 Wave 3 Worker 7 (CTBTO HA01/HA08s SNR audit)."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

PROJECT_DIR = Path("../21_ctbto_ha01_snr_physics")
SRC_DIR = PROJECT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ha01_snr_physics import (  # noqa: E402
    RESULTS_DIR,
    TNT_J_PER_TON,
    TRIAD_ARRAY_GAIN_DB,
    ctbto_empirical_noise_20140308_dB,
    get_targets,
    greene_starter_calibrated,
    load_20140308_weather,
    received_snr_dB,
    run_pe_tl_calibrated,
    source_esd_1m_dB,
    thorp_attenuation_dB_per_km,
    wenz_ambient_noise_dB,
)


def test_lloyds_mirror_dipole_loss_monotonic_with_frequency():
    """At z_s = 10 m, Lloyd's mirror cancellation is strongest at 5 Hz and weakens at 10 and 20 Hz."""
    z = np.linspace(1.0, 4000.0, 4000)
    losses = []
    for f in (5.0, 10.0, 20.0):
        k0 = 2.0 * np.pi * f / 1490.0
        _, loss_dB = greene_starter_calibrated(z, z_s=10.0, k0=k0)
        losses.append(loss_dB)
    assert losses[0] > losses[1] > losses[2] > 0.0
    assert 9.0 <= losses[0] <= 13.5  # ~11.5 dB at 5 Hz
    assert 4.0 <= losses[1] <= 7.5   # ~5.8 dB at 10 Hz
    assert 0.3 <= losses[2] <= 2.5   # ~1.1 dB at 20 Hz


def test_pe_calibrated_free_space_benchmark():
    """Un-renormalized Greene starter in a deep isovelocity ocean matches spherical spreading 20*log10(R)."""
    r_km = np.linspace(0.0, 5.0, 26)
    depth_m = np.full_like(r_km, 7900.0)
    z_grid = np.linspace(0.0, 8000.0, 1025)
    c_zr = np.full((len(z_grid), len(r_km)), 1500.0)
    res = run_pe_tl_calibrated(
        r_km, depth_m, z_grid, c_zr,
        freq_hz=10.0, z_s=3000.0, z_r=3000.0,
        c0=1500.0, avg_half_window_km=0.2,
    )
    tl_exact = 20.0 * math.log10(5000.0)  # 73.98 dB
    assert abs(res["tl_pe_no_thorp_dB"] - tl_exact) < 2.0


def test_thorp_attenuation_monotonic():
    a5 = thorp_attenuation_dB_per_km(5.0)
    a10 = thorp_attenuation_dB_per_km(10.0)
    a20 = thorp_attenuation_dB_per_km(20.0)
    assert 0.0 < a5 < a10 < a20 < 0.01


def test_wenz_and_ctbto_noise_20140308():
    weather = load_20140308_weather()
    assert weather["HA01"]["era5_00_01z_mean_wind_ms"] > 8.0
    assert weather["HA08s"]["era5_00_01z_mean_wind_ms"] < 6.0
    # HA01 had stronger wind + higher Southern Ocean microseisms than HA08s on 2014-03-08
    assert (
        weather["HA01"]["noise_by_freq"]["5Hz"]["ctbto_20140308_dB"]
        > weather["HA08s"]["noise_by_freq"]["5Hz"]["ctbto_20140308_dB"]
    )
    # Wind sensitivity monotonic
    low = wenz_ambient_noise_dB(20.0, 2.0, shipping_factor=0.3)["nl_wind_dB"]
    high = wenz_ambient_noise_dB(20.0, 12.0, shipping_factor=0.3)["nl_wind_dB"]
    assert high > low
    c_low = ctbto_empirical_noise_20140308_dB("HA01", 10.0, 3.0)["ctbto_20140308_dB"]
    c_high = ctbto_empirical_noise_20140308_dB("HA01", 10.0, 12.0)["ctbto_20140308_dB"]
    assert c_high > c_low


def test_snr_scaling_invariants():
    e_steep = 1.5 * TNT_J_PER_TON
    e_ditch = 0.135 * TNT_J_PER_TON
    r1 = received_snr_dB(e_steep, 1e-4, tl_dB=120.0, nl_dB=78.0)
    r2 = received_snr_dB(e_steep, 1e-3, tl_dB=120.0, nl_dB=78.0)
    r_ditch = received_snr_dB(e_ditch, 1e-4, tl_dB=120.0, nl_dB=78.0)

    # +10 dB per decade of eta_ac
    assert abs((r2["snr_triad_dB"] - r1["snr_triad_dB"]) - 10.0) < 0.05
    # Triad array gain = +4.77 dB
    assert abs((r1["snr_triad_dB"] - r1["snr_single_dB"]) - TRIAD_ARRAY_GAIN_DB) < 0.05
    # Ditching (75 m/s) vs steep (250 m/s) = 10*log10((75/250)^2) = -10.46 dB
    assert abs((r_ditch["snr_triad_dB"] - r1["snr_triad_dB"]) - (-10.46)) < 0.05


def test_results_json_completeness_and_physics():
    res_path = RESULTS_DIR / "results.json"
    if not res_path.exists():
        pytest.skip("results.json not generated yet")
    res = json.loads(res_path.read_text())
    targets = [t["id"] for t in get_targets()]
    assert set(res["propagation_tl"].keys()) == set(targets)
    for tid in targets:
        for st in ("HA01", "HA08s"):
            freqs = res["propagation_tl"][tid]["stations"][st]["frequencies"]
            for fkey in ("5Hz", "10Hz", "20Hz"):
                tl_10 = freqs[fkey]["depths"]["10m"]["tl_calibrated_dB"]
                tl_1000 = freqs[fkey]["depths"]["1000m"]["tl_calibrated_dB"]
                # Surface 10 m impact must suffer strictly higher TL than 1,000 m in-SOFAR source
                assert tl_10 > tl_1000, f"{tid} {st} {fkey}: tl_10={tl_10} <= tl_1000={tl_1000}"
                assert 90.0 <= tl_1000 <= 155.0
                assert 105.0 <= tl_10 <= 185.0
