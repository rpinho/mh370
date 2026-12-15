# Referee record: markepochtrade

**Verdict: ≤ 6 m/s²)?** (blind clean-room referee, 2026-12-15; Amendment 1 re-referee with the study's inputs, after a first 12-15 run gave FAIL only because inputs were missing)

* Question: With the burst time free over t = 301.5–305.5 s, how much extra first-burst frequency correction δ is needed (jerk ≤ 3.155 m/s³, \
* Headline: a\
* Numbers rerun: "At most 6 Hz cannot fit either height convention." The certified minimum is δ ≥ 6.801326 Hz, a shortfall of 0.801 Hz. The table gives brackets for 3 velocity conventions × 2 height conventions.
* Referee notes: **PASS**

## Referee detail

**Question.** In the shared two-ephemeris broad model with Case 04 chart heights (exact, or each within ±0.5 ft), jerk ≤ 3.155 m/s³ and \|a\| ≤ 6 m/s², what is the smallest extra first-burst correction δ when the burst epoch t is free in [301.5, 305.5] s?

**Reproduction.**
- With `PY=<venv python> sh replay.sh` (the default `../../env/bin/python` is absent), the whole pipeline ran in about 11 s: LP phase scan, exact-rational curve construction, Arb verification of the upper witnesses, certificate rebuild and verification, and controls.
- All 22 INPUTS hashes match. All 10 OUTPUTS are byte-identical (`scan.csv`, `exact.csv`, `rounded.csv`, `epochs.json`, `fits.json`, `cert.json` and the four logs), and `git status` stays clean.

**Logic checked.**
- Combining the two observation windows gives F₁ − F₂ + δ ≥ 184 − 46 = 138 Hz. This is a valid relaxation, because dropping constraints can only lower the bound.
- The interpolation penalty J d² Σ\|C\|/8 is the standard bound for linear interpolation of a function whose second derivative (here the jerk) is bounded by J.
- The cell height enclosure ±0.9024 m = 0.1524 + 6/8 is correct.
- The transverse factor [1 − κL²/6, 1] matches the stated Jacobi argument.
- The certificate weights are exact rationals with moment cancellation asserted, and the kernel area is computed exactly.
- `verify()` asserts gapless coverage of 301.5–305.5 (48 and 50 cells) and floors the bounds to 1e-6.
- The upper witnesses are checked in exact or 140-bit arithmetic for: all 20 knot heights, \|a\| ≤ 6, peak jerk ≤ 3.155, Hermite integrals, timing gates and both ephemerides with a common shift in [17, 130].
- As an independent numeric check, `controls.py` draws 6,272 random admissible cubic pairs under all three velocity mappings, and every one sits inside the lower envelope (minimum slack 0.00145 Hz).

**Headline vs numbers.**
- The smallest lower bound is 6.801326 > 6, so the 0.801 Hz shortfall is correct.
- Fixed t = 303.5 gives 9.30 and 7.15, so the stated savings of 0.82 and 0.34 Hz are correct.
- The brackets are ≤ 0.007 Hz wide.

**Minor notes (no effect on verdict).**
- The result is conditional on the inherited model and inputs and on J = 3.155 as an arbitrary scale. The README states both prominently.
- The rigour of the lower bound also depends on pinned helper code (`certify.bound` and `find`, `kernel.kernel`, `envelope.drate`, `radio.radio`, `satellite`). I spot-checked it but did not audit it line by line.
- The upper witnesses have only ≈0.00025 Hz of residual margin. This is disclosed.
- Of 4,096 shuffled radio pairs, 2,540 pass the gate, so the gate has poor specificity. This is disclosed.
- "Both time windows have the same brackets" is unclear wording. It presumably means [303, 304] and [301.5, 305.5].
- The replay's default interpreter path does not resolve in this tree.

Verdict **PASS**.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `.gitignore`: type excluded (noext) 13 32dae3052f331ee34d628ef535709b301259a45df7c7522c4d35dcf49873f00b

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
