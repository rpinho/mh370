# Referee record: joinnoise

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Why do the five-parameter fits that drop 19:41 predict it so poorly?
* Headline: All 51 fits that omit 19:41 put the turn at its earliest bound (−1784 s); linear amplification ≈7×; linear shortcut misses by >120 μs
* Numbers rerun: `validate.py` rerun OK (15/216.38, 2/27.65, 0/0.597, 1/1.517 match `cross.csv`); 51/51 at bound recomputed from `longwidth/hold.csv`; 7.05–7.10×, n0 0.141–0.142, min miss 124.53 μs
* Referee notes: `noise.py` needs unstaged `earlierarc` so no CSV regenerated; README:13 garbled; noise models are thought experiments (disclosed)

## Referee detail

#### Question
Why does dropping the 19:41 timing from the five-parameter bend_speed ground fits (51 longwidth states) give such poor predictions? The study uses a local linear null-contrast analysis and synthetic noise sensitivity checks.

#### Headline
"All 51 fits that omitted 19:41 put the turn at its earliest allowed time." The linear approximation amplifies a miss about 7x (weight n0 about 0.14). The linear shortcut misses the real held residual by >120 μs at every site/weather pairing.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- Copy: mh370_w3b_refwork/groupA/mh370_w3b/joinnoise. `shasum -a 256 -c SHA256SUMS`: linear.csv, cross.csv and noise.csv all OK.
- `noise.py` NOT rerun: it imports `../earlierarc/earlier.py` (noise.py:5-6), and earlierarc is not staged. Only longwidth is present.
- Ran `runlocked.py <copy>/joinnoise 120 -- venv312/bin/python -B validate.py`, rc=0. All asserts pass. Output: omit0 bounds 15, max dev 216.38; omit1 2, 27.65; omit2 0, 0.597; omit3 1, 1.517. These match cross.csv.
- Recomputed from CSVs with pandas:
  - longwidth/hold.csv (staged, SHA OK), omit=0: turn in [-1784.0, -1783.99998] for 51/51, i.e. at the lower bound (-1784 per noise.py:59). Headline verified. |held| ranges from 110.19 to 130.86 μs.
  - linear.csv: maximum_multiple 7.047–7.098 ("sevenfold" OK). n0 0.1409–0.1419 ("near 0.14" OK). max_projection_error min 124.53 (>120 OK).
  - noise.csv over 51 rows:
    - small_any 0.500–0.503 ("about half" OK); small_all = 0.
    - bounded_all 0.2534–0.2539 ("about a quarter" OK).
    - common_all = 0 ("never" OK). This is also a mathematical consequence: |sum n|/n_i is too small for a ±29 shift to exceed 29 on n2.
  - cross.csv: 132 rows (4 zero + 4x32). Zero-noise max |nonlinear| 1.9e-6 (<0.0001 OK). Omit-0 rows at bound (turn_margin<1e-4): 15/33 OK. Max difference 216.38 OK.

#### Checks done
SHA256 check, validate.py rerun, recomputation of every README number from the CSVs plus the staged longwidth/hold.csv, and a code read of noise.py's contrast, noise and cross sections.

#### Notes/caveats
- The linear/noise/cross CSVs cannot be regenerated here because earlierarc is not staged. The numbers are checked for internal consistency only, not reproduced.
- README:13 is garbled: "Each reports the fraction of individual predictions outside tolerance" presumably means the columns ending in `each`.
- The synthetic noise models are thought experiments. The README says so (README:7), so this is not overclaimed.
- Cross-check fits reuse the same constraints and satellite data. The README acknowledges this (README:9).

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
