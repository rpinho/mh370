"""Pytest verification suite for MH370 IRIS/FDSN Broadband Seismic & T-Phase Audit."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pytest
from obspy import UTCDateTime

import analyze_tphase as at

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def test_data_manifest_and_files_exist():
    manifest_path = DATA_DIR / "station_manifest.json"
    assert manifest_path.exists()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    ok = [m for m in manifest if m["status"] == "ok"]
    assert len(ok) >= 12, f"Expected >=12 retrieved stations, got {len(ok)}"
    for sta in ok:
        assert sta["coverage_frac"] >= 0.99
        assert (DATA_DIR / sta["mseed_file"]).exists()
        assert (DATA_DIR / sta["xml_file"]).exists()
    assert (DATA_DIR / "usgs_comcat.csv").exists()


def test_7th_arc_geometry_and_travel_times():
    wps = at.generate_7th_arc_waypoints(-40.0, -25.0, 0.5)
    assert len(wps) == 31
    # Check canonical 35.5S point is near 92.8E (within 0.3 deg)
    wp355 = [w for w in wps if abs(w["lat"] + 35.5) < 1e-6][0]
    assert 92.5 <= wp355["lon"] <= 93.3

    # Check NWAO (-32.928, 117.239) travel-time windows
    win = at.compute_station_arc7_windows(-32.928, 117.239, wps)
    assert 1500.0 <= win["dist_min_km"] < win["dist_max_km"] <= 3500.0
    assert 2200.0 <= win["dist_ref_35p6S_km"] <= 2350.0
    assert 180.0 <= win["p_tt_min_s"] <= 350.0
    assert 1000.0 <= win["t_tt_min_s"] <= 2200.0
    assert win["t_window_epoch"][0] > win["p_window_epoch"][0]


def test_synthetic_tphase_injection_recovery():
    """Inject a 3-Hz synthetic T-phase burst into real IU.NWAO.00.BHZ data and verify recovery."""
    tr = at.preprocess_trace(
        DATA_DIR / "IU.NWAO.00.BHZ.mseed",
        DATA_DIR / "IU.NWAO.00.BHZ.xml",
    )
    wps = at.generate_7th_arc_waypoints(-40.0, -25.0, 0.5)
    geom = at.compute_station_arc7_windows(-32.9277, 117.239, wps)

    # Inject a 12-second 3-Hz Hann-windowed burst at 00:45:00 UTC (inside NWAO T-phase window)
    t_inj = UTCDateTime("2014-03-08T00:45:00").timestamp
    times = tr.times("timestamp")
    dt = times - t_inj
    mask = (dt >= 0.0) & (dt <= 12.0)
    envelope = np.hanning(int(np.sum(mask)))
    # Amplitude 2e-7 m/s (~16x baseline RMS at NWAO)
    tr_syn = tr.copy()
    tr_syn.data = tr_syn.data.astype(np.float64).copy()
    tr_syn.data[mask] += 2.0e-7 * envelope * np.sin(2.0 * np.pi * 3.0 * dt[mask])

    res = at.scan_band(
        tr_syn, 1.0, 5.0, sta_s=10.0, lta_s=120.0, trig_on=3.5, trig_off=1.5,
        window_epoch=geom["t_window_epoch"], usgs_arrivals=[],
    )
    assert res["n_uncatalogued_in_arc7_window"] >= 1
    found = [
        t for t in res["triggers_0000_0130"]
        if t["in_arc7_window"] and abs(t["peak_epoch"] - (t_inj + 6.0)) <= 10.0
    ]
    assert len(found) >= 1, "Failed to recover injected synthetic T-phase burst"
    assert found[0]["peak_stalta"] >= 5.0


def test_usgs_catalog_crossmatch():
    events = at.load_usgs_catalog(DATA_DIR / "usgs_comcat.csv")
    assert len(events) >= 15
    # Verify M4.1 Java Trench event usc000nbj9 is present
    ids = {e["id"] for e in events}
    assert "usc000nbj9" in ids

    fake_arr = [
        {
            "event_id": "usc000nbj9",
            "mag": 4.1,
            "place": "243 km SSW of Kroya, Indonesia",
            "phase": "T_phase",
            "dist_km": 2800.0,
            "arrival_utc": "2014-03-08T00:23:50.000000Z",
            "arrival_epoch": UTCDateTime("2014-03-08T00:23:50").timestamp,
        }
    ]
    m_hit = at.match_trigger_to_usgs(UTCDateTime("2014-03-08T00:24:10").timestamp, fake_arr)
    assert m_hit is not None and m_hit["event_id"] == "usc000nbj9"
    m_miss = at.match_trigger_to_usgs(UTCDateTime("2014-03-08T00:45:00").timestamp, fake_arr)
    assert m_miss is None


def test_energy_upper_limit_physics():
    ul_quiet = at.compute_energy_upper_limits(2264.0, 20.36, 1.2e-8, 1.2e-8, snr_thresh=5.0)
    ul_noisy = at.compute_energy_upper_limits(2264.0, 20.36, 1.2e-7, 1.2e-7, snr_thresh=5.0)
    # 10x higher velocity noise -> +1.00 mb_min and 100x higher acoustic energy (T-phase)
    assert pytest.approx(ul_noisy["body_wave_0p5_2hz"]["mb_min"] - ul_quiet["body_wave_0p5_2hz"]["mb_min"], abs=0.05) == 1.0
    ratio_t = ul_noisy["t_phase_1_5hz"]["tnt_underwater_kg"] / ul_quiet["t_phase_1_5hz"]["tnt_underwater_kg"]
    assert pytest.approx(ratio_t, rel=0.05) == 100.0


def test_results_json_and_figures_consistent():
    res_path = BASE_DIR / "results.json"
    assert res_path.exists()
    r = json.loads(res_path.read_text(encoding="utf-8"))
    assert r["audit_metadata"]["stations_retrieved"] == 14
    assert r["multistation_coherence"]["p_wave"]["coherent_detection"] is False
    assert r["multistation_coherence"]["t_phase"]["coherent_detection"] is False
    # Zero uncatalogued triggers in 0.5-2 Hz and 1-5 Hz inside 7th Arc windows across all 14 clean stations
    for sta in r["stations"]:
        assert sta["bands"]["body_0p5_2hz"]["n_uncatalogued_in_arc7_window"] == 0
        assert sta["bands"]["t_phase_1_5hz"]["n_uncatalogued_in_arc7_window"] == 0
    for fig_name in r["figures"]:
        fig_path = BASE_DIR / "figures" / fig_name
        assert fig_path.exists() and fig_path.stat().st_size > 20_000
