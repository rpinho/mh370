# Track 2: sonar gaps, bathymetry and search theory, re-audited

23 December 2026. Blind track (Claude Opus 5.6), unrefereed. No location for the aircraft is claimed and this is not a search recommendation.
Every number comes from `results/*.json`, written by `scripts/` (`scripts/run_all.sh`, about 31 s; all outputs reproduced on rerun).

## Summary

1. **The hub's terrain penalty is about 13 times too harsh.** Its slope law (Studies 04, 11, 14, 17) implies 14,409 km² of missed seabed inside
   the 2014–17 footprint because of terrain. The ATSB's own catalogue of gaps and low-confidence areas implies 1,133 km² (1,635 km² if every
   low-confidence area is rated at its 50% floor, a ratio of 8.8).
2. **Fixing it cuts the chance that the search missed an aircraft in the narrow band from about 23% to 7%, and pushes weight outward.** The failed
   search now favours a wide end-of-flight spread (σ 45 NM over 10 NM) by a factor of 6.0–6.9, not 2.4–2.6.
3. **The L1 lane at 34.6°S looks like two half-gaps, each probably covered by a different campaign.** The ATSB's Figure 73 leaves the northern 254 km²
   bare, and 2018 Ocean Infinity shading covers 99.7% of it. The southern 105 km² is full of shadow and low-confidence polygons the ATSB
   digitised, which need sonar data that Geoscience Australia (GA) has not published.
4. **H03 and H04, the hub's "unsearched" boxes, are slivers within 1.7 and 2.9 km of mapped coverage**, about the
   size of the error in the maps that define them.
5. **What is left:** unsearched ground is mostly the north-west flank, 25–45 NM from the arc. Which part of it matters depends on the latitude prior.

## 1. The terrain penalty

The hub uses POD = 0.90·exp[−(slope/15°)² − (relief/150 m)²]. Neither constant was calibrated.

**Controls**
- I rebuilt the hub's POD grid from native data: median absolute difference 1×10⁻¹⁰ over 512 cells.
- My imaged area is 119,771 km², against the ATSB's roughly 120,000.

| Terrain loss (km² of fully missed seabed) | Hub law | ATSB catalogue | Ratio |
|---|---|---|---|
| Final, after AUV infill, low-confidence areas at 70% | 14,409 | 1,133 | 12.7 |
| Same, low-confidence areas at the 50% floor | 14,409 | 1,635 | 8.8 |
| First deep-tow pass only, before infill (conservative) | 12,353 | 2,890 | 4.3 |

| Mean POD by area | Hub | ATSB Fig 73 |
|---|---|---|
| "Orange" area, about 34–36°S | 0.740 | 0.924 |
| "Red" area, about 36–39.5°S | 0.793 | 0.945 |

**Independent physics check.** I wrote a separate line-of-sight trace on ~50 m GMRT depths, using the ATSB's stated geometry (1,700 m lines, 1,000 m
accepted range, 100 m altitude).
- In the three rough boxes, 1.6–2.2% of the ground is shadowed in one pass (0.3% in a flat box). The ATSB reports about 2% gaps on a single pass.
- On 25–35° slopes, 15% is shadowed. The hub removes 98% of POD there.
- The hub contradicts itself: Study 11 gives H01 a POD of 0.10, while Study 20's ray trace leaves 14.9% of it blind on one pass and 2.1% on two.

**The hub finds the right places but gets the size wrong.** I digitised Figure 73, the ATSB's map of its own gaps. Flags cover 65% of the seven steep
hub targets still under 2014–17 imagery (H01, H02, H05–H09), against 24% of all imaged ground. So these are genuinely weaker spots:

| Target | Hub POD | Fig 73 POD, worst case | Fig 73 POD, central |
|---|---|---|---|
| H01 | 0.07 | 0.49 | 0.90 |
| H02 | 0.12 | 0.77 | 0.77 |
| H05 | 0.08 | 0.63 | 0.76 |
| H09 | 0.13 | 0.66 | 0.80 |
| Seven targets, area-weighted | 0.10 | 0.63 | 0.83 |

*Hub POD here is the 2014–17 pass alone. Worst case treats every gap-coloured pixel as a true gap. The figure's thick symbols overstate gap area 16–48 times, so the
central column scales them to the published totals.*

## 2. What it does to the posterior

| Latitude prior (σ across arc 10 NM) | P(missed), hub POD | P(missed), ATSB-based | Wide:narrow Bayes factor, hub → ATSB-based |
|---|---|---|---|
| Zero-loiter (R1) | 0.226 | 0.066 | 2.4 → 6.8 |
| Delay allowed (R2) | 0.225 | 0.074 | 2.6 → 6.9 |
| DSTG 2016 | 0.232 | 0.077 | 2.4 → 6.0 |

- If the terrain loss were three times the ATSB's figure, the factors would still be 5.0–5.7.
- A 10% prior on the wide case becomes 40–43%, not 21–22%. This uses only the search result. The hub's burst-frequency analysis argues strongly for
  a steep dive, so this is a pull in the other direction, not a verdict.
- With σ = 45 NM, 21–25% of the prior falls outside the mapped tiles (about ±40 NM). I count all of it as unsearched.

## 3. The L1 lane (359 km², 34.34–34.86°S)

The published S34–35 release left it open whether the lane was ever imaged. It set Figure 73 aside as too coarse. At 1.02 km per pixel the lane is
4–5 pixels wide, and the figure can be registered well: the ATSB's published 7th arc, not used in the fit, lands within a median 0.40 px.

| | L1 north of 34.7°S | L1 south of 34.7°S |
|---|---|---|
| Area | 254 km² | 105 km² |
| Bare basemap in Fig 73, ≥1 km from GA imagery | 70% (28–80% over ±2 px shifts) | 1% (1–15%) |
| ATSB data symbols, same ground | 20% | 99% (85–99%) |
| Under 2018 Ocean Infinity shading | 99.7% | 4.5% |
| Fugro Equator AUV ink in Fig 65 | 29% | 96% |

- The two maps switch at the same place. In 0.05° slices going north from 34.75°S, bare share goes 1%, 26%, 79%, while the 2018 shading goes
  12%, 99%, 100%.
- A white grid line hidden under the ATSB's coverage layer reappears at full brightness (241 of 255) only where it crosses L1 north.
- None of 713 placebo lanes on covered ground is more than 24% bare. (The placebos overlap, so they are not independent.)
- Reading: this favours "unpublished Equator data exist" for L1 south. **It isn't proof of acceptance or quality.** Dense shadow polygons mean the
  data there may be poor, with POD anywhere from 0.11 to 0.91.
- The ATSB's 0.7% gap figure for this area (~90 km²) can't include L1 and L2 (411 km²). Counting them would make it about 3.9%.

## 4. Other errors in prior work

- **H03 (247 km²) and H04 (84 km²)** are described as "100% unsearched".
  - Every point of H03 is within 1.7 km of mapped coverage, and every point of H04 within 2.9 km (90% of it within 2 km). The 2018 tracing error is 1–2 km plus a pixel, and the
    box outlines are good to about 2 km.
  - Both sit under the ATSB's area outline in Figure 73, so that figure can't settle them. Site 1's traced coverage is also 1,724 km² short of the
    official total.
- **Latitude applied in the wrong place (Studies 14 and 17).** The latitude prior is defined where the aircraft crosses the arc, but it is applied at the
  impact point's latitude. At 30–40 NM off the arc that is a 0.42–0.43° error. It misplaces 18% of the wide-glide residual and moves the top cell
  from 34.37°S, 92.70°E to 33.88°S, 93.32°E.
- **Cropped coverage.** Eleven hub cells treat 1,497 km² of imaged seabed as unsearched, worst at 37.12°S, 90.5–90.7°E (39% covered in the hub, 100% in
  native data). The Codex audit had found one of these.
- **Nadir counted as blind (Study 20).** 8.6 points of each single-pass blind figure are the strip under the towfish. The ATSB filled that strip with
  multibeam and tested detection there.
- **The repass lane's best blank cluster (34.0–34.3°S, 93.5–93.9°E)** is closed: 99.95% lies under GA imagery or the 2018 shading.

## 5. Where unsearched probability sits now

Shares use a three-prior average (R1, R2, DSTG) with my chosen spread weights: 45% σ 10, 35% σ 25, 20% σ 45 NM. **The weights are a judgement.** The last
column shows how much the answer moves.

| Box | Centre | Off arc | Unsearched km² | Share of residual | Range over the nine priors |
|---|---|---|---|---|---|
| A. North-west flank, south | 37.01°S 88.66°E | −45 to −30 NM | 4,544 | 6.9% | 0.1–22% |
| B. North-west flank, north | 33.94°S 93.15°E | −45 to −25 NM | 3,771 | 3.3% | 0–13% |
| D. South-east flank | 34.77°S 94.25°E | +20 to +45 NM | 3,048 | 2.1% | 0–8% |
| C. Southern end, on the arc | 39.72°S 84.76°E | ±15 NM | 6,784 | 1.4% | 0–15% |
| E. L1 south + H04 | 34.82°S 92.61°E | −19 to −12 NM | 164 | 0.4% | 0–2.8% |

- **A** leads for zero-loiter and DSTG priors, **B** for the delay prior. No box leads under all of them.
- **C** matters only with DSTG and a narrow spread (15%). About 1.7% of the DSTG prior lies south of where imagery stops, at 39.45°S.
- **E** is a records question, not a search target: Equator's line files and the 2018 Site 1 line files would settle it cheaply.
- **Steep re-pass targets keep the highest value per km²** (H09 0.31–0.65% and H05 0.20–0.50% per 100 km², against 0.15% for box A), but together
  they hold under 1% of the residual.

## 6. Limits

- The ATSB figures are the operator's own ratings. If its ">95%" is optimistic everywhere, P(missed) rises. The four shipwrecks found give 0.82
  (0.46–0.98), which can't tell the two models apart. The claim here is about the *terrain* part.
- The ATSB-based map puts every catalogued gap on the roughest seabed. That is the harshest reading of its totals, not the true polygon positions.
- Figure 73 is a compressed JPEG with thick symbols. It supports statements about lanes several kilometres wide, not single gaps.
- 2018 shading is a traced progress map. Holes under a few kilometres can't be seen. Armada 2025–26 coverage is inferred from ship tracks (3.2 km radius).
- The across-arc prior is symmetric. An aircraft still moving south would favour the south-east side and weaken A and B.
- Terrain tiles end near ±40 NM; ground beyond is counted as unsearched, which slightly inflates the wide-spread factors.
- The trace covers four boxes on ~50 m depths, so finer relief and rock clutter are not in it.
- Checks were not pre-registered. An early box ranking was wrong (bins cut off by the tile edges); it was caught and replaced.

## 7. What would settle it

1. The ATSB sonar-coverage geodatabase (gap and low-confidence polygons). It would replace the slope law and settle L1 south.
2. Fugro Equator AUV navigation and line files for blocks 13A and 13C, November 2016 to January 2017.
3. Ocean Infinity's 2018 Site 1 line files, for L1 north, H03 and H04.

**Sources.** ATSB, *The Operational Search for MH370* (AE-2014-054, 2017): pp. 86–96, Figs 65 and 73, Fugro Table 4.1. GA/AusSeabed Phase 2 sonar (CC BY 4.0).
GMRT v4 depths. Lilani's mh370-open-search-map 2018 traces (CC BY 4.0). CAPTION ship tracks (used locally, not redistributed). The other swarm track was not read.
