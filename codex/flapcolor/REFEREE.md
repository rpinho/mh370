# Referee record: flapcolor

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; full replay with all inputs. Two earlier 12-15 runs gave FAIL only because staging left out its inputs, the second time four BRAN and wind files; disclosed here)

* Question: Do daily Aqua MODIS / VIIRS chlorophyll images (8–14 Mar 2014, near the hypothetical FD0078 site 92.2496°E 35.5550°S) pick HYCOM, BRAN2023 or a static field when the later image is advected backward?
* Headline: No model is selected. Only Mar 11–12 passes the sampling cut for both sensors. On the same 55 paired locations Aqua favors HYCOM (centered RMS .0471 vs static .0736, BRAN .0634) and VIIRS favors BRAN (.0310 vs .0401, .0598). Neither sensor has any finite pixel within 50 km on Mar 13–14.
* Numbers rerun: All of them: `sh replay.sh` (paths, compare, controls, referee, cross). All 8 CSVs, `baseline.txt` and both trajectory caches (`aqua.npz`, `viirs.npz`) are byte-identical to the committed ones; `git diff --exit-code` is clean; all 9 SHA256SUMS inputs are OK.
* Referee notes: The negative headline follows from the preregistered criteria. Every number quoted in the README matches the result files. The caveats are about scope and ordering (below), not errors.

## Referee detail

**Question and claim.** PLAN.md (commit 292fe99) preregisters the test: score backward-advected ocean-color detail (5 km blur minus 30 km background, centered RMS and Pearson r) for HYCOM, BRAN and static. A model counts as supported only if it beats static consistently, stays stable under the stricter mask, has adequate synthetic sensitivity, and gives the same answer on both products for at least 3 passing date pairs. The README concludes that the observations "fail to select a current model" and that "no location or debris origin follows."

**Reproduction.**
- All input hashes in `SHA256SUMS` verified: `raw/aqua.nc`, `raw/viirs.nc`, `flapnative/src/{velocity.npz,uwnd.txt,vwnd.txt}`, `flapnative/validated/{u,v}201403`, `flapfront/raw/{hy2,bran}`.
- `replay.sh` ran in about 11 s with exit code 0. The RK4 1 h vs 3 h step assertion (<100 m) passed, as did all referee assertions:
  - the SciPy score identities;
  - raw sampling returns exact source values;
  - no finite pixels within 50 km on Mar 13–14.
- `available.csv`, `pairs.csv`, `summary.csv`, `controls.csv` (4,096 trials per condition), `jackknife.csv`, `colocated.csv`, `sameday.csv`, `swap.csv` and `baseline.txt` are identical byte for byte to the committed versions.
- `work/flapcolor/check/` is an identical copy of `src/` (byte-compared).

**Claim-by-claim check against the result files.** Every item below matches.
- README table:
  - Aqua own set, n=68: S/H/B = .0690/.0496/.0622.
  - VIIRS own set, n=284: .0662/.0722/.0735.
  - Paired, n=55: Aqua .0736/.0471/.0634; VIIRS .0401/.0598/.0310.
  - Midpoints at 07, n=50: Aqua .0720/.0445/.0599; VIIRS .0385/.0602/.0299.
  - In all six rows the correlation picks the same winner as RMS.
- Tile jackknife: `HHHHHHHHH` (Aqua) and 25×`S` (VIIRS). I also ran a jackknife on the paired 55-point rows, which the study does not report: `HHHHHHHH` for Aqua and `BBBBBBBB` for VIIRS across all 8 tiles, so the paired disagreement survives dropping any one tile.
- Timing sensitivity at 05 and 09 UTC keeps Aqua→H and VIIRS→B on both metrics. 05 UTC leaves n=49, below the 50-point cut, which the README discloses.
- Cross-sensor swaps:
  - Aqua earlier → VIIRS later favors BRAN on both metrics.
  - VIIRS earlier → Aqua later at 07: RMS picks HYCOM (.0492 vs BRAN .0498, a 0.0006 margin) while r picks BRAN.
- Passing tests within 100 km: Aqua 1, VIIRS 4. The VIIRS winners are H (10–11), S (10–12), S (11–12) and B (12–13). Median upstream separation ranges from 8.721 to 13.184 km. The 6-day test passes for neither sensor (n ≤ 1).
- Strict mask, FD 100 km: one VIIRS pass (11–12), static wins; Aqua has none. FD 50 km: Aqua has 0 passes. The moving H and B 100 km windows have 2 passes each for Aqua.
- At 200 km, mean centered error is lowest for static on both sensors (Aqua .169/.209/.180; VIIRS .172/.203/.183).
- Same-day paired spread is .0545 (Mar 11) and .0567 (Mar 12); Aqua's HYCOM–BRAN spread is .0570.
- Controls, truth = H or B: 77.8–100% correctly ranked with no growth, and 37.8–80.1% at growth 1. Under the null, a joint H-or-B win occurs in 46.6–61.5% of trials.

**Caveats a reader needs:**
1. **Timing of the preregistration.** The plan, design and analysis commits are 2 and 6 minutes apart (18:25, 18:27, 18:31 on 13 Dec). The raw files are timestamped 18:26, after PLAN.md, and the commit order is consistent with the README's ordering claim. But commit and file timestamps are self-asserted, so "plan and design predate motion scoring" cannot be checked independently. DESIGN.md was written after the data support had been inspected, as its commit message says.
2. **The bold "opposite currents" result is a secondary analysis.** The 55-point pairing, the midpoint re-integration and the swaps come after the primary screen (`cross.py` calls itself "exploratory", and the README says so). The primary preregistered result is the negative one: there are no ≥3 corroborating pairs. On its own sensor-valid set, VIIRS favors static, not BRAN. Restricting VIIRS to the 55 Aqua-paired points flips its winner from static to BRAN. Part of the cross-sensor disagreement therefore comes from which pixels are sampled, which the README's own table shows.
3. **"Static lowest at 200 km" is a statement about mean error only.** By joint win count at 200 km, Aqua gives BRAN 3 wins and static 2 (`summary.csv`, base/07/FD/200). Static has the lowest mean error, not the most pair wins.
4. **The strict-mask sentence refers to the 100 km fixed window.** Under the strict mask, the VIIRS 11–12 test also passes at 50 km and favors HYCOM there (RMS .0579, r .945).
5. **The score differences are small and not inferential.** Winning margins are a few thousandths to a few hundredths of log units. They are comparable to the same-day inter-sensor spread (~.055) and to the HYCOM–BRAN prediction spread. The points are spatially clustered (one tile holds 19 of the 55 paired points), and no p-values are given, which matches the plan. The controls show that a joint H-or-B "win" arises from unrelated imagery about half the time. The study states this itself, and it supports the "no verdict" reading.
6. **VIIRS product label.** The VIIRS variable's `long_name` says Kd490 while its other metadata say chlorophyll. The study discloses this and treats the comparison as an optical-pattern test only. Overpass time is assumed (07 UTC ± 2 h); there are no per-pixel times or quality flags.
7. **Replay convenience.** The `env` symlink points to `../flapleeway/env`, which is absent from this tree, so `replay.sh` only runs with `PYTHON=` set. `paths.py` rewrites `../aqua.npz` and `../viirs.npz` outside `src/`, which the README discloses. Neither affects the results.

**Wording.** The negative headline ("fail to select a current model", "no location or debris origin follows") is supported, and appropriately conservative. The one place that could mislead a quick reader is the bolded "Restricting both products to the same 55 nearby locations makes them favor opposite currents." It is numerically correct, but it is a post-hoc secondary comparison, and the margins sit inside the documented same-day sensor disagreement (caveats 2 and 5). It should not be read as evidence for either HYCOM or BRAN.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

`SHA256SUMS`: all 9 lines name inputs not published here (raw imagery and current fields), so the file was left out.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
