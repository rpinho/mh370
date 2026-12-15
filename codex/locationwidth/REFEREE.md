# Referee record: locationwidth

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: How wide is the band of endpoints passing the screen around a fixed model?
* Headline: Centre score 0.541; all 81 along-arc points pass; across-arc fails beyond ~±2–3 km; 15/17 samples pass
* Numbers rerun: `check.py` OK; `chart.py` reproduces `width.png` byte-identical (hash matches `_STAGING.txt`); all numbers match `spokes.csv`/`fixed.csv`
* Referee notes: `width.py` needs unstaged `fastcheck`/`reach25`/`flight13102`, so the 138° bearing and "byte for byte" are uncheckable; the "precision" in the opening sentence holds only within one fixed model

## Referee detail

#### Question
If the selected 13102 terminal trajectory (275 deg heading, 217 kt, 34 s bank hold, 200 s post-signal) is held fixed in air-relative terms and only the endpoint is translated, how far can it move along/across the local timing arc and still pass the final radio screen (2 conventions x 3 wind fields)?

#### Headline
README.md:3 - every 1 km step over 80 km along the arc (bearings 48/228) passed; across it (138/318) +/-2 km passed (0.852, 0.875) and both +/-3 km failed (1.029, 1.056). Of 17 reference samples 15 pass; 11518, 12062 and comparison A fail (README.md:11).

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- width.py: NOT rerun - imports ../fastcheck (signals, glide, examples.csv, path_*.csv) and ../reach25 (R1/R2 NCEP text) via model.py:3-6,15,37-38; polar.py imports prior (not on path). None of fastcheck/reach25/flight13102 are staged. walk.cpp therefore not compiled.
- check.py: `<local> <local> <local> 120 -- <local> -B check.py` -> rc=0, asserts pass; prints 48 41 0.663578 / 138 3 0.851708 / 228 41 0.564243 / 318 3 0.875076. Matches README.
- chart.py: `<local> <local> <local> 120 -- <local> -B chart.py` -> width.png sha256 674ba275...9873, byte-identical to the hash of the excluded width.png recorded in _STAGING.txt.
- shasum -a 256 -c SHA256SUMS in copy: fixed.csv, spokes.csv, wind.npz, samples.csv all OK.

#### Checks done
Recomputed from spokes.csv (skip=1): centre 0.540797 (README 0.541); az 48 and 228 pass all 41 km each (81/81 points incl. centre), max 0.663578 / 0.564243 (README 0.664); az138 km1..4 = 0.6747, 0.8517, 1.0288, 1.2059; az318 = 0.6940, 0.8751, 1.0561, 1.2371 -> matches 0.852/0.875 and 1.029/1.056. fixed.csv skip=1: 18 targets, failures exactly {11518 1.4606, 12062 1.7364, A 1.6785} -> 15/17 samples pass. skip=8 vs skip=1 classification agrees for every spoke point and every fixed target (README.md:15 claim verified). Other compass spokes: 0/180/270 last pass 3 km, 90 last pass 4 km, 135/315 last pass 2 km, 45/225 pass to 40 km - consistent with README description. Chart annotation "5 of 11 pass" correct.

#### Notes/caveats
- Result CSVs cannot be regenerated here; the trajectory template, bearing (138 deg "rounded", README.md:7), and the "match that test byte for byte" statement (README.md:15) rely on unstaged ../fastcheck, ../reach25, ../flight13102. Numbers in text were verified against the staged CSVs only (SHA256SUMS are author-produced, so they establish integrity, not provenance).
- The 4,096-sample controls in width.py:lab() were not executed.
- "This says how much precision we can extract from one set of radio measurements" (README.md:3) is within a fixed air-relative template; README.md:9,11 do qualify it (small margins, post-selected, no probability). Across-arc pass/fail margins are small (0.85-1.06).
- Along-arc outer limit is unknown beyond 40 km (stated).

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `width.png`: type excluded (.png) 124582 674ba2758785aee9857cb5ff5475d519b4ce3d516de089d98567177d8da69873

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
