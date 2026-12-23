# Study 29 — Strictly Blind Dual-Model Re-Audit (`GPT-6.3 Astra` vs. `Claude Opus 5.6`)

**Date:** 23 December 2026  
**Status:** Unrefereed AI re-audit of our own December 2026 MH370 hub (`studies/01`–`28`, `codex/`, and archived local runs). **We make no wreckage discovery claim and recommend no new seabed search box.** 239 people were aboard MH370, and this audit exists to find and publicly correct errors in our own published calculations.

## Protocol

Two independent frontier-model swarms ran in strict isolation (zero cross-talk, separate working directories, 3 parallel domain tracks + Stage 4 blind synthesis each):

1. **Swarm A (`GPT-6.3 Astra`)** — [`astra63/BLIND_SYNTHESIS.md`](astra63/BLIND_SYNTHESIS.md) · [`astra63/hotspots.json`](astra63/hotspots.json)  
   Tracks: [Track 1 (BTO/BFO/Radar)](astra63/track1_REPORT.md) · [Track 2 (Sonar/Bathymetry)](astra63/track2_REPORT.md) · [Track 3 (Hydro/Seismic/Debris/WSPR)](astra63/track3_REPORT.md)
2. **Swarm B (`Claude Opus 5.6`)** — [`opus56/BLIND_SYNTHESIS.md`](opus56/BLIND_SYNTHESIS.md) · [`opus56/hotspots.json`](opus56/hotspots.json)  
   Tracks: [Track 1 (BTO/BFO/Radar)](opus56/track1_REPORT.md) · [Track 2 (Sonar/Bathymetry)](opus56/track2_REPORT.md) · [Track 3 (Hydro/Seismic/Debris/WSPR)](opus56/track3_REPORT.md)

## Four Independent Convergences (Zero Cross-Talk)

Both blind swarms independently flagged the same four issues:

1. **SWAMS + CTBTO HA01 differential arrival pairing:** Subtracting Cape Leeuwin (`H01W2`) arrival time from `SWAMS 2` cancels emission time (~`181 s/deg` sensitivity near `35°S`; direct-path brackets `−789` to `−378 s` for `37–38°S` vs. `−293` to `+115 s` for `34.5–35.6°S`, though surface impacts may be too quiet to detect).
2. **Study 13 WSPR null overstatement:** With only 7 placebo nights, the minimum night-rank $p$-value is `1/8 = 0.125`, so failing `p < 0.05` was guaranteed by design; additionally, `0/16` retained late transmissions came within `500 km` of any tested track. Correct wording is **"no evidence"**, not **"falsified"** (the independent physics argument against WSPR tracking remains separate).
3. **Study 19 debris-drift sensitivity to Western Australia non-reporting:** The `34.5–35.5°S` vs. `37–38°S` ranking flips strongly depending on the Western Australia non-reporting odds (and Stokes drift weight); non-recovery needs independent effort calibration before ranking latitude bands.
4. **Study 11 holiday coverage proximity:** Targets `H01`, `H03`, `H04`, and `H08` lie within `1.7–2.9 km` (or `1.2–3.2%` proxy overlap) of mapped coverage — comparable to map registration error — and cannot be called strictly "100% unsearched" without native Fugro Equator / Ocean Infinity line files.

## High-Impact Model-Specific Catches

### Caught uniquely by `GPT-6.3 Astra`
- **Arc 6 BFO input bug in `codex/markproposal/src/physics.py:78`:** Scored the `00:10:59.928 UTC` burst as `240 Hz` instead of the recorded **`252 Hz`** (`codex/markclockdata/messages.csv:596` and Ashton et al., Tables 1 & 6). Rescoring all `196,353` retained trajectories with `252 Hz` shifts the model's mean airborne latitude at `00:19:29 UTC` **`2.81°` south (`33.483°S → 36.290°S`)** and raises weight south of `37°S` from **`2.57% → 37.88%`** (omitting that burst entirely gives `36.272°S`, confirming internal consistency).
- **Lead 50 disjoint-coverage probability bug:** Multiplying campaign-average misses across disjoint halves of 522 mixed cells overstated empty-search probability (`14.005% → 12.748%`).
- **Records-check persistence:** Under a 40 m grid screen with 3–5 km trace buffers, Southwest `L1` (`61.17 km²`) persisted while the western strip beside `H04` shrank from `76.60 km²` to `4.26 km²`; both sit under Fugro Equator markings on ATSB Figure 65, so native line files are required before treating either as a gap.

### Caught uniquely by `Claude Opus 5.6`
- **Uncalibrated steep-ground sonar POD in Studies 04, 11, 14, and 17:** Our terrain-loss formula removed **`14,409 km²`** of seabed versus **`1,133 km²`** (`1,635 km²` at 50% low-confidence weight) in the ATSB's own gap catalog (`4.3×–12.7×` harsher than operator records). Correcting terrain loss roughly halves modeled `P(missed)` close to the arc (`~23% → 11–12%`), lowers the case for "steep pocket" targets, and leaves `71–97%` of remaining steep-descent (`σ = 10 NM`) probability inside already-searched ground — while concentrating nearly all unmapped ground within 25 NM south of `39.2°S` (`~11,500 km²` vs. `~550 km²` between `32.25°S` and `39.2°S`).
- **Gaussian-tail Bayes factor artifact (Studies 05 & 22):** `log10 BF = +428` for dive vs. glide collapses to **`2–3.4`** once a realistic outlier/bad-reading allowance is included (still favoring a dive, without astronomical tail inflation).
- **Already-public `00:19:37` link quality:** Studies 05 and the hub synthesis requested release of `00:19:37` signal quality, which is already published in the 2018 Safety Investigation Report, Table 1.9D (`C/N0 = 43.38`, `BER = 0`).

## AI-Assistance Disclosure

This re-audit was executed by two independent AI agent swarms (`GPT-6.3 Astra` via Codex CLI and `Claude Opus 5.6` via Claude CLI) orchestrated and reviewed by Ricardo Pinho. All findings are unrefereed and should be verified directly against the cited source files and official ATSB / DSTG / Safety Investigation Report records.
