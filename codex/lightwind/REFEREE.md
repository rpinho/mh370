# Referee record: lightwind

## Blind referee verdict: PASS-WITH-NOTES (not reproducible here)

- Question: If the reported light marks the start of a single straight (geodesic) route, which crossings of the final range contour pass the radio timing screens, under NCEP R1/R2 winds?
- Headline: No latitude passes the 29 μs screen. Only 3–6 of 91 latitudes per weather/speed-law combination (all at 37.55–37.80°S) pass the looser 58 μs screen. None passes for constant ground speed.
- Numbers rerun or recomputed: `replay.sh` cannot run: `wind.py` imports and `chdir`s into the sibling `routeweather/` (not staged). Recount from `wind.csv` (n=240 rows, 546 = 6 combinations × 91 latitudes): 29 μs gives 0 passes everywhere. At 58 μs, R1 tas 5 (−37.80 to −37.60), R2 tas 6 (−37.80 to −37.55), R1 mach 3 (−37.80 to −37.70), R2 mach 5 (−37.80 to −37.60), ground 0 in both. This matches the README table exactly.
- Notes: The README's table is internally consistent with `wind.csv`. The weather inversion, the 4,096-case synthetic checks and the 0.73 m / 0.0041 μs integrator cross-check could not be rerun. `max_delay` does cover all five intermediate residuals (d0–d4). The 58 μs screen is a post-hoc 2σ descriptive gate, and the README says so. The accepted latitudes are only 0.05–0.25° wide and the README concedes coarse winds, no descent and unfitted Doppler. Wording is appropriately conditional. The link `../ulich36` and the `lightbend` comparison are absent.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: WEAKER
- Ledger check: wind.csv (n = 240): R1 TAS 5 passes (-37.80 to -37.60), R1 Mach 3, R2 TAS 6 (-37.80 to -37.55), R2 Mach 5, ground speed 0, and the minimum worst delay is 43.6 us, so the README table matches. However, every one of the 19 timing-passing rows has max_freq 7.58-8.03 Hz, all from the 19:41 BFO (-7.58 to -7.91). The README never says this.
- Rigor notes: Plan first (c842f26). The premise (light = aircraft, level geodesic) is flagged as unestablished. Omission: the timing passes all fail the +-7 Hz Doppler screen at 19:41.
- Location relevance: POINTS-TO 37.55-37.80 S on the 7th arc, only conditionally. Supportable claim: "only a 0.25 deg band passes 2-sigma timing, and all of it misses 19:41 BFO by 0.6-1.0 Hz beyond 1 sigma".
- Open or dropped threads: "How often does this accept nearby starting points?" was done in `displaced` (126/2048 controls pass), so it is not dropped. 19:41 BFO bias: see joint_ref.
- Flag not in the blind referee's notes: Ledger rated this WEAKER, which the referee did not. All 19 timing-passing rows in wind.csv have max_freq 7.58-8.03 Hz, all from the 19:41 BFO (-7.58 to -7.91 Hz), so every crossing that passes the 58 us timing screen fails the +-7 Hz Doppler screen at 19:41. The README does not say this. Supportable wording: "a 0.25 deg band passes 2-sigma timing, and every row in it fails 1-sigma BFO at 19:41."

## What was staged and what was excluded

Staged from the study's `src/` folder: 7 files, 290 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
