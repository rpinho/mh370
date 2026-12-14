# Blind Placebo-Controlled Audit of Public WSPRnet Archive (`wspr.live`) for MH370 (`2014-03-07/08`)

**Verdict: FALSIFIED (CLEAN NULL — ZERO STATISTICALLY SIGNIFICANT WSPR TRACKING SIGNAL)**

Across **873,362 real global WSPRnet spots** (`8,239` intersecting the Indian Ocean / SE Asia / Australia search box `lat ∈ [-45°, +15°], lon ∈ [75°, 130°]`) downloaded directly from the public `wspr.live` ClickHouse archive (`https://db1.wspr.live/`) across `2014-03-08` (`16:00–02:00 UTC`) and **7 preceding placebo control nights** (`2014-03-01` through `2014-03-07`, same UTC hours), **not a single one of the 4 candidate MH370 Southern Indian Ocean tracks achieves `p < 0.05`** on any SNR, frequency-drift, or combined Godfrey dual-anomaly metric at any corridor radius (`50 km`, `100 km`, `200 km`, or `500 km` steelman) against **either** the 7 placebo nights **or** 100 matched spatially/time-shifted null tracks on `2014-03-08`.

---

## 1. Real `wspr.live` Dataset & Exact Spot Counts

Every spot was fetched verbatim from `https://db1.wspr.live/` (`wspr.rx`: `time, band, tx_sign, tx_lat, tx_lon, rx_sign, rx_lat, rx_lon, snr, drift, distance`) over `16:00 UTC` (previous day) to `02:00 UTC` (date label) so that the `18:00–00:30 UTC` analysis window has a full `±1.5 h` to `±2 h` buffer for exact leave-one-out `±1 hour` per-link `(tx_sign, rx_sign, band)` SNR baselines (requiring `≥ 2` background spots on the same link within `±3600 s`). Great-circle path intersection with `lat ∈ [-45°, +15°], lon ∈ [75°, 130°]` was computed via exact spherical SLERP (`75 km` step).

| Night (UTC End Date) | Day | Global Spots (`16:00–02:00Z`) | SIO-Box (`10h`) | SIO-Box (`18:00–00:30Z`) | With `±1h` BG | `|ΔSNR| ≥ 3 dB` | `|ΔSNR| ≥ 6 dB` | `|drift| ≥ 1 Hz` | `|drift| ≥ 2 Hz` | Godfrey Dual (`≥3 dB & ≥1 Hz`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `2014-03-01` (Placebo 1) | Sat | 100,272 | 595 | 438 | 352 | 139 (`39.5%`) | 33 (`9.4%`) | 146 (`33.3%`) | 39 (`8.9%`) | 38 (`10.8%`) |
| `2014-03-02` (Placebo 2) | Sun | 103,749 | 495 | 310 | 257 | 93 (`36.2%`) | 21 (`8.2%`) | 72 (`23.2%`) | 9 (`2.9%`) | 26 (`10.1%`) |
| `2014-03-03` (Placebo 3) | Mon | 118,594 | 1,715 | 1,209 | 994 | 427 (`43.0%`) | 130 (`13.1%`) | 275 (`22.7%`) | 18 (`1.5%`) | 90 (`9.1%`) |
| `2014-03-04` (Placebo 4) | Tue | 110,074 | 1,028 | 764 | 571 | 273 (`47.8%`) | 91 (`15.9%`) | 143 (`18.7%`) | 18 (`2.4%`) | 42 (`7.4%`) |
| `2014-03-05` (Placebo 5) | Wed | 109,638 | 1,180 | 641 | 449 | 190 (`42.3%`) | 73 (`16.3%`) | 133 (`20.7%`) | 26 (`4.1%`) | 37 (`8.2%`) |
| `2014-03-06` (Placebo 6) | Thu | 101,366 | 1,027 | 706 | 481 | 188 (`39.1%`) | 56 (`11.6%`) | 185 (`26.2%`) | 46 (`6.5%`) | 49 (`10.2%`) |
| `2014-03-07` (Placebo 7) | Fri | 111,923 | 786 | 590 | 421 | 131 (`31.1%`) | 26 (`6.2%`) | 109 (`18.5%`) | 20 (`3.4%`) | 18 (`4.3%`) |
| **Placebo Pooled (7 nights)** | — | **755,616** | **6,826** | **4,658** | **3,525** | **1,441 (`40.9%`)** | **430 (`12.2%`)** | **1,063 (`22.8%`)** | **176 (`3.8%`)** | **300 (`8.5%`)** |
| **`2014-03-08` (MH370 Night)** | **Sat** | **117,746** | **1,413** | **982** | **716** | **243 (`33.9%`)** | **59 (`8.2%`)** | **281 (`28.6%`)** | **33 (`3.4%`)** | **66 (`9.2%`)** |
| **8-Night Total** | — | **873,362** | **8,239** | **5,640** | **4,241** | **1,684** | **489** | **1,344** | **209** | **366** |

### Box-Wide Sanity Check (`18:00–00:30 UTC`)
- **`|ΔSNR| ≥ 3 dB` rate on `2014-03-08`**: **`33.9%`** vs placebo pooled **`40.9%`** (`p_placebo_night = 0.875`, **lower** than 6 of 7 placebo nights).
- **`|ΔSNR| ≥ 6 dB` rate on `2014-03-08`**: **`8.2%`** vs placebo pooled **`12.2%`** (`p_placebo_night = 0.750`, **lower** than 5 of 7 placebo nights).
- **Godfrey Dual (`|ΔSNR| ≥ 3 dB & |drift| ≥ 1 Hz`)**: **`9.2%`** vs placebo pooled **`8.5%`** (`p_placebo_night = 0.500`, `p_fisher = 0.291`; 3 placebo nights had *higher* rates: `2014-03-01` at `10.8%`, `2014-03-06` at `10.2%`, `2014-03-02` at `10.1%`).
- **`|drift| ≥ 1 Hz` rate (`28.6%` vs `22.8%`)**: `p_placebo_night = 0.250` (lower than Saturday `2014-03-01` at `33.3%`). Diagnostic breakdown shows **just two unstabilized amateur transmitters** (`VK3DXE`: 98 spots; `HB9CZF`: 86 spots) account for **184 / 281 (`65.5%`)** of all `|drift| ≥ 1 Hz` spots in the entire box on `2014-03-08`.

---

## 2. Blind Placebo-Controlled Track-Scoring Results (`18:25–00:19 UTC`)

Each of the 4 candidate MH370 tracks was scored at exact 2-minute WSPR frames against every active WSPR great-circle path passing within `R = 100 km` (~54 NM, primary corridor) — plus sensitivity runs at `R = 50 km`, `R = 200 km`, HF-only (`7–28 MHz`), and `R = 500 km` steelman — and benchmarked against:
1. The **exact same track** on all **7 placebo nights** (`2014-03-01..07`) → `p_placebo_night` (exact one-sided empirical) and `p_fisher` (one-sided Fisher exact against pooled placebo rate).
2. **100 matched null tracks** on `2014-03-08` (50 spatially shifted by `Δlat ∈ [-6°, +6°], Δlon ∈ [-12°, +12°]` with `r ≥ 2°`, plus 50 circularly time-shifted within `18:25–00:19 UTC` by `|Δt| ≥ 16 min`) → `p_null100`.

### Primary Corridor: `R = 100 km` (All Bands; 100% of intersecting SIO spots are HF `7–28 MHz`)

| Candidate Track | Metric | `2014-03-08` (`k / N`) | `2014-03-08` Rate | 7-Night Placebo Pooled Rate | `p_placebo_night` | `p_fisher` (Pooled) | 100-Null Mean Rate (`2014-03-08`) | `p_null100` (Rate) | `p_null100` (Count) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Track A: Fork A (`34.5°S`)** | `\|ΔSNR\| ≥ 3 dB` | `0 / 6` | `0.0%` | `10.0%` | `1.000` | `1.000` | `18.4%` | `1.000` | `1.000` |
| | `\|ΔSNR\| ≥ 6 dB` | `0 / 6` | `0.0%` | `5.0%` | `1.000` | `1.000` | `4.6%` | `1.000` | `1.000` |
| | `\|drift\| ≥ 1 Hz` | `6 / 9` | `66.7%` | `45.5%` | `0.375` | `0.251` | `46.7%` | `0.396` | `0.347` |
| | `\|drift\| ≥ 2 Hz` | `0 / 9` | `0.0%` | `9.1%` | `1.000` | `1.000` | `5.8%` | `1.000` | `1.000` |
| | **Godfrey Dual** | **`0 / 6`** | **`0.0%`** | **`0.0%`** | **`1.000`** | **`1.000`** | **`15.9%`** | **`1.000`** | **`1.000`** |
| **Track B: Zero-Loiter (`37.36°S`)** | `\|ΔSNR\| ≥ 3 dB` | `0 / 4` | `0.0%` | `16.7%` | `1.000` | `1.000` | `19.1%` | `1.000` | `1.000` |
| | `\|ΔSNR\| ≥ 6 dB` | `0 / 4` | `0.0%` | `5.6%` | `1.000` | `1.000` | `4.0%` | `1.000` | `1.000` |
| | `\|drift\| ≥ 1 Hz` | `3 / 7` | `42.9%` | `37.5%` | `0.500` | `0.565` | `47.0%` | `0.574` | `0.525` |
| | `\|drift\| ≥ 2 Hz` | `0 / 7` | `0.0%` | `4.2%` | `1.000` | `1.000` | `5.6%` | `1.000` | `1.000` |
| | **Godfrey Dual** | **`0 / 4`** | **`0.0%`** | **`5.6%`** | **`1.000`** | **`1.000`** | **`16.2%`** | **`1.000`** | **`1.000`** |
| **Track C: Godfrey (`29.1°–30°S / 33.177°S`)** | `\|ΔSNR\| ≥ 3 dB` | `2 / 10` | `20.0%` | `13.2%` | `0.375` | `0.438` | `18.1%` | `0.386` | `0.515` |
| | `\|ΔSNR\| ≥ 6 dB` | `0 / 10` | `0.0%` | `1.9%` | `1.000` | `1.000` | `5.4%` | `1.000` | `1.000` |
| | `\|drift\| ≥ 1 Hz` | `7 / 13` | `53.8%` | `49.2%` | `0.375` | `0.500` | `56.9%` | `0.545` | `0.545` |
| | `\|drift\| ≥ 2 Hz` | `0 / 13` | `0.0%` | `6.6%` | `1.000` | `1.000` | `5.1%` | `1.000` | `1.000` |
| | **Godfrey Dual** | **`1 / 10`** | **`10.0%`** | **`5.7%`** | **`0.250`** | **`0.508`** | **`15.0%`** | **`0.475`** | **`0.564`** |
| **Track D: Broken Ridge (`32.0°S`)** | `\|ΔSNR\| ≥ 3 dB` | `2 / 6` | `33.3%` | `27.3%` | `0.500` | `0.553` | `15.6%` | `0.178` | `0.307` |
| | `\|ΔSNR\| ≥ 6 dB` | `0 / 6` | `0.0%` | `9.1%` | `1.000` | `1.000` | `5.0%` | `1.000` | `1.000` |
| | `\|drift\| ≥ 1 Hz` | `6 / 10` | `60.0%` | `51.4%` | `0.500` | `0.451` | `49.0%` | `0.475` | `0.416` |
| | `\|drift\| ≥ 2 Hz` | `1 / 10` | `10.0%` | `0.0%` | `0.125` | `0.213` | `3.8%` | `0.188` | `0.307` |
| | **Godfrey Dual** | **`1 / 6`** | **`16.7%`** | **`15.2%`** | **`0.500`** | **`0.661`** | **`11.2%`** | **`0.317`** | **`0.436`** |

### Corridor Radius & Steelman Sensitivity (`R = 50 km`, `200 km`, `500 km`)
- **`R = 50 km`**: Zero tracks achieve `p < 0.05` on any metric (see [results.json](results.json)).
- **`R = 200 km`**:
  - Across all 4 tracks, **0 / 48** intersecting spots with baselines show `|ΔSNR| ≥ 6 dB`.
  - Track C (Godfrey's claimed track) scores **`2 / 17 (11.8%)`** Godfrey Dual vs `18.6%` for 100 null tracks (`p_null100 = 0.614`, `p_placebo_night = 0.250`, `p_fisher = 0.443`).
  - Tracks A, B, D all have `p_null100 ≥ 0.277` and `p_fisher ≥ 0.072` across every metric.
- **Steelman `R = 500 km` on Track C**:
  - `56` intersecting spots (`42` with baselines): `|ΔSNR| ≥ 3 dB` = `6 / 42 (14.3%, p_null100 = 0.881)`; `|drift| ≥ 1 Hz` = `32 / 56 (57.1%, p_null100 = 0.475)`; Godfrey Dual = `3 / 42 (7.1%, p_null100 = 0.911)`. Widening the corridor makes Godfrey's track perform *worse* than ~90% of random null tracks.

---

## 3. Forensic Conclusion

1. **Sparsity + Background Noise Floor**: Over the entire 6-hour SIO flight (`18:25–00:19 UTC`) on `2014-03-08`, only **7 to 13** real WSPR spots pass within `100 km` of any physically plausible MH370 trajectory (`4–10` with valid `±1 h` link baselines). Meanwhile, across the broader Indian Ocean / SE Asia / Australia box, `33.9%` of all spots naturally fluctuate by `|ΔSNR| ≥ 3 dB`, `28.6%` have `|drift| ≥ 1 Hz` (65.5% from just two drifting ham transmitters `VK3DXE` and `HB9CZF`), and `9.2%` satisfy the combined Godfrey Dual criterion — **indistinguishable from the 7 placebo nights** (`40.9%`, `22.8%`, `8.5%`).
2. **Exact Empirical Falsification**: Under a strictly blind, placebo-controlled protocol, **Godfrey's WSPRnet MH370 tracking hypothesis is FALSIFIED**. On Godfrey's own claimed `33.177°S` track (`R = 100 km`), `2014-03-08` yields **1 / 10 (`10.0%`)** Godfrey Dual anomalies (`p_placebo_night = 0.250`, `p_fisher = 0.508`, `p_null100 = 0.475` — *below* the `15.0%` mean of 100 shifted null tracks on the same night) and **0 / 10** strong (`≥ 6 dB`) SNR anomalies. Apparent "tracks" constructed from WSPRnet anomalies on `2014-03-08` are post-hoc selections from normal ionospheric fading and amateur oscillator drift, not physical aircraft-scattering detections.

---

## 4. Reproducibility

- Fetch script: [fetch_wspr_data.py](fetch_wspr_data.py)
- Audit script: [wspr_audit.py](wspr_audit.py)
- Verification tests: [test_wspr_audit.py](test_wspr_audit.py)
- Full machine-readable output: [results.json](results.json)
