# FREEZE — MH370 Unified 252 Hz + Calibrated-POD Posterior v2 (Correlated Misses, Final-Descent BFO Bayes Court & 28-Endpoint Coverage Audit)

**Pre-registered:** 2026-12-26 (before running any v2 target computations)  
**Directory:** `$OPEN_SCIENCE_ROOT/mh370_unified_posterior_v2_1226/`  
**Social Embargo:** STRICTLY LOCAL SCIENCE + GITHUB/ZENODO PREP ONLY. Zero X/IG/TikTok posts or drafts.  
**Disclaimer:** Conditional model calculation only. This analysis does **not** locate MH370.

---

## 1. Frozen Inputs (Existing Verified Datasets on Disk)

1. **Trajectory Replay (`252 Hz` Arc 6 Fix):**
   - `$OPEN_SCIENCE_ROOT/mh370_megaswarms_1223/swarm_astra63/track1_bto_bfo_radar_kinematics/results/replay_draws.npz` (`196,353` retained proposals; `120,123` passing `fuel_ok & mekar_ok`; 12 standardized residuals: cols 0–5 BTO Arcs 2–7, cols 6–10 BFO Arcs 2–6, col 11 `23:14` call BFO).
   - `$OPEN_SCIENCE_ROOT/mh370_megaswarms_1223/corpus_mh370_hub/codex/markclockdata/messages.csv` (`00:10:59.928 UTC`, `252 Hz`, `18040 µs`).
   - `$OPEN_SCIENCE_ROOT/mh370_megaswarms_1223/swarm_astra63/track1_bto_bfo_radar_kinematics/results/paired.csv` (regression anchor).
2. **Seabed Pixels, Bathymetry & Calibrated POD (`32°S–40°S`):**
   - `$OPEN_SCIENCE_ROOT/mh370_megaswarms_1223/swarm_opus56/track2_sonar_gaps_bathymetry_search/data_cache/px_{32..39}.npz` (`7,634,953` native pixels with `lat, lon, alat, off, area, z, slope, sz, deeptow, dhj, gophoenix, auv, oi, oibox`).
   - `$OPEN_SCIENCE_ROOT/mh370_megaswarms_1223/swarm_opus56/track2_sonar_gaps_bathymetry_search/results/pod_calibration.json` (`k = 4.498623`, `k_LPD50 = 3.715501`).
   - `$OPEN_SCIENCE_ROOT/mh370_search_theory_1213/s34_35_coverage/sources/oi2025/csv/caption_{7806_phase1,7806_phase2,8605_phase3,8605_live}.csv` (2025–26 Armada vessel dwell proxy: `sog_kts <= 4`, `>= 3` fixes within `15 km`, `3.2 km` buffer).
3. **Reference 7th Arc & Wider-Domain Coverage Polygons (for 28-Endpoint Audit):**
   - `$OPEN_SCIENCE_ROOT/mh370_megaswarms_1223/corpus_mh370_hub/codex/markgrid/raw/doc.kml` (`Arc 7 at 20000ft`).
   - `$OPEN_SCIENCE_ROOT/mh370_search_theory_1213/shared_data/phase2_{sss_deeptow,sas_dhj,sas_gophoenix}.geojson`.
   - `$OPEN_SCIENCE_ROOT/mh370_search_theory_1213/s34_35_coverage/sources/oi2018/lilani/oi-2018-coverage-traced.geojson` and `oi-2018-sites.geojson`.
4. **Final-Descent BFO & OCXO Reference Tables:**
   - `$OPEN_SCIENCE_ROOT/mh370_megaswarms_1223/swarm_astra63/track1_bto_bfo_radar_kinematics/results/descent.csv` and `warmup.csv`.
   - `00:19:29 UTC` (`+182 Hz`) and `00:19:37 UTC` (`-2 Hz`), $\Delta t = 8.0\text{ s}$, $\partial\text{BFO}/\partial v_z = 1.7513\text{ Hz}/(100\text{ fpm})$ at `35°S`, level-flight baseline `256.51 / 256.57 Hz`, `18:25 UTC` calibrated OCXO $A = +161.6\text{ Hz}, \tau = 96.5\text{ s}$ (8 s drop `12.90 Hz`, strictly positive sign).

---

## 2. Frozen Methodology

### Module 1 — AF447-Calibrated Terrain-Coupled Correlated Sonar Misses (`LEADS.md` #47)
- **Baseline reproduction gate:** Must reproduce Wave 2 `unified_posterior.py` at $\rho = 0$ to `< 10⁻¹⁰` (`P(no detection) = 11.0170%, 25.5111%, 48.7251%`; searched share `94.8645%, 33.1898%, 11.8663%`).
- **Gaussian-copula multi-campaign miss model:** For any pixel $c$ covered by active campaign set $S_c \subseteq \{\text{ATSB}, \text{OI18}, \text{Armada}\}$ with calibrated per-campaign detection probabilities $p_{c,s}$:
  - Detection on campaign $s$ occurs iff $\sqrt{\rho_c} Z_c + \sqrt{1 - \rho_c} \varepsilon_{c,s} < \Phi^{-1}(p_{c,s})$, with $Z_c, \varepsilon_{c,s} \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}(0,1)$.
  - Joint miss probability:
    $$M_c(\rho_c) = \int_{-\infty}^{\infty} \phi(z) \prod_{s \in S_c} \left[1 - \Phi\!\left(\frac{\Phi^{-1}(p_{c,s}) - \sqrt{\rho_c} z}{\sqrt{1 - \rho_c}}\right)\right] dz$$
    evaluated via 32-node Gauss-Hermite quadrature on all pixels with $|S_c| \ge 2$ (for $|S_c| = 1$, $M_c(\rho_c) \equiv 1 - p_{c,s}$ identically; for $\rho = 0$, $M_c = \prod(1 - p_{c,s})$; for $\rho = 1$, $M_c = 1 - \max_s p_{c,s}$).
- **Grid:** $\rho \in \{0.0, 0.25, 0.50, 0.75\}$ primary, plus $\rho = 1.0$ upper bound.
- **Terrain-coupled primary model (`terrain_coupled`):** $\rho_c = \rho$ on rough/steep seabed (`slope >= 10°` OR `sz >= 100 m`, where acoustic shadow/layover persists across campaigns), and $\rho_c = \rho / 4$ on benign seabed (`slope < 10°` AND `sz < 100 m`).
- **Uniform sensitivity (`uniform`):** $\rho_c = \rho$ on all multi-campaign pixels.
- **Outputs:** Posterior shifts across all 8 partition regions, multiply-covered pixel share (`|S_c| >= 2`), hard-terrain share, and `P(no detection)` for $\sigma \in \{10, 25, 45\}\text{ NM}$.

### Module 2 — Joint Empty-Search + `00:19 UTC` Final-Descent BFO + Single-Relaxed-Assumption Bayes Court (`LEADS.md` #50)
- **Part A (Joint Empty-Search × Final-Descent BFO):**
  - Compute exact marginal likelihoods `log Z_BFO` for `(00:19:29 = +182 Hz, 00:19:37 = -2 Hz)` under:
    - `H_steep` ($\sigma = 10\text{ NM}$): $v_{z1} \sim U(-15000, 0)\text{ fpm}$, $a_z \sim U(-1.0, 0)\ g$, OCXO $A \in [0, 162]\text{ Hz}$ (minimal or calibrated).
    - `H_glide` ($\sigma = 25\text{ NM}, 45\text{ NM}$): $v_{z1} \sim U(-3000, 0)\text{ fpm}$, $a_z \sim U(-0.05, +0.05)\ g$, calibrated positive OCXO ($A = 161.6\text{ Hz}, \tau = 96.5\text{ s}$).
  - Evaluate across $\sigma_{\text{BFO}} \in \{4.3, 10.0, 20.0\}\text{ Hz}$ and $\sigma_{\Delta f_0} \in \{1.52, 5.0, 15.0, 30.0\}\text{ Hz}$.
  - **Single-point-of-failure sensitivity:** Drop `00:19:37 UTC` (`-2 Hz`) and evaluate `00:19:29 UTC` (`+182 Hz`) alone.
  - Multiply `BF_search × BF_BFO` to obtain the joint Bayes factor (`steep` vs `25 NM` and `45 NM` glide).
- **Part B (Single Relaxed Assumptions on Real `252 Hz` Replay + `7.63M` Pixels):**
  - Exact importance-weight recomputation on `replay_draws.npz` (`196,353` draws) for:
    1. `baseline`: `252 Hz`, `calibrated_90`, $\sigma = 10\text{ NM}$, $\rho = 0$.
    2. `relax_1941_bfo_shift`: shift `19:41 UTC` BFO (`std_resid[:, 6]`) by $\{-8, -6, +6, +8\}\text{ Hz}$, plus `drop_1941_bfo` (zero weight on col 6).
    3. `relax_sdu_bias`: uniform bias shift $\Delta f_0 \in \{-10, -5, +5, +10\}\text{ Hz}$ across all 6 cruise BFOs (`cols 6..11`).
    4. `relax_fuel_gate`: drop `fuel_ok` gate (keep `mekar_ok` only).
    5. `relax_glide_25nm` / `relax_glide_45nm`: cross-arc spread $\sigma = 25, 45\text{ NM}$ (both search-only and joint with `00:19 UTC` BFO).
    6. `relax_pod_075`: flat-ground ATSB POD lowered from `0.90` to `0.75` (and OI/Armada `0.92 → 0.77`).
    7. `relax_corr_rho075`: terrain-coupled correlated misses $\rho = 0.75$.

### Module 3 — 28-Endpoint Coverage Audit (`rpinho/mh370` §7)
- Audit all **28 published location estimates** enumerated in `PRIOR_ART.md` §7 (7 Recent 7th-Arc Reconstructions, 8 South-of-40°S / Near-40°S, 8 North-of-30°S / 20°S–33°S, 5 Off-Arc / Fringe Entries).
- For every endpoint:
  1. Compute exact great-circle distance & signed cross-arc offset (NM, NW negative / SE positive) to the `Arc 7 at 20000ft` reference curve (`doc.kml`), plus nearest arc latitude.
  2. For endpoints in `32°S–40°S`: query native `px_{32..39}.npz` within `5 km` and `15 km` (and published radius if specified) for ATSB 4-layer imaged fraction, OI 2018 traced fraction, Armada 2025–26 dwell fraction, mean depth, mean slope, and calibrated POD.
  3. For all 28 endpoints (including `< 32°S` and `> 40°S`): query vector polygons (`phase2_sss_deeptow.geojson`, `phase2_sas_dhj.geojson`, `phase2_sas_gophoenix.geojson`, `oi-2018-coverage-traced.geojson`, `oi-2018-sites.geojson`) and full Armada vessel dwell fixes (`sog_kts <= 4`, `>= 3` fixes within `15 km`, `3.2 km` buffer, unfiltered by latitude).
  4. Classify deterministically: `COVERED_NATIVE_MULTI`, `COVERED_ATSB_ONLY`, `COVERED_OI2018`, `COVERED_ARMADA_PROXY`, `PARTIAL_COVERAGE`, `UNSEARCHED_NEAR_ARC`, `OUTSIDE_SEARCHED_CORRIDOR`, `OFF_ARC_FAR`.

---

## 3. Frozen Controls (Must Pass Before Interpreting Target Results)

1. **C1 — Wave 2 Exact Regression:** At $\rho = 0$, all 3 primary scenarios (`10, 25, 45 NM`) match Wave 2 `unified_posterior.json` to `rtol < 1e-10`.
2. **C2 — Copula Mathematical & AF447 Calibration Control:**
   - Quadrature matches exact $\rho = 0$ product and $\rho = 1$ `1 - max(p)` limits to `< 1e-10`; marginal per-pass POD preserved identically for single-pass pixels.
   - AF447 dead-beacon / multi-pass calibration check: verify that two-pass miss probability rises from `0.0025` ($\rho=0$) to `0.0124` ($\rho=0.50$) to `0.0500` ($\rho=1.0$) at $p=0.95$, and on a synthetic AF447-style 2-pass grid with true $\rho = 0.50$, the empirical missed-target fraction in multiply-covered cells matches the copula posterior within $2\text{ SE}$ while the independent ($\rho=0$) model underestimates it.
3. **C3 — Synthetic Planted-Assumption Identifiability Control (`LEADS.md` #50):**
   - 300 synthetic empty-search worlds with randomly planted assumption failures (Baseline, Glide-25, Glide-45, Low-POD, Correlated-Miss, Bias-Shift).
   - Measure top-1 recovery accuracy with **empty-search likelihood alone** vs **joint empty-search + `00:19 UTC` BFO likelihood** (expected: search-only is weakly diagnostic / biased toward Glide; adding `00:19 UTC` BFO sharply separates Glide from steep-descent hypotheses).
4. **C4 — 28-Endpoint Geometry Positive & Negative Controls:**
   - Known searched control (`37.80°S, 89.00°E`, IOS-001/002 ATSB shipwreck zone) must classify as `COVERED` (`>90%` ATSB imaged).
   - Known off-arc far control (`12.083°N, 104.150°E`, Cambodia) must classify as `OFF_ARC_FAR` with `0%` coverage and `>5000 km` from 7th Arc.
