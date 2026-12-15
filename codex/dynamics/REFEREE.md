# Referee record: dynamics

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can a recovered glide reach the northern gap A from the last two transmissions?
* Headline: Yes in the model, and equally for every comparison site
* Numbers rerun: solve, verify, stress, steep, earlier, holdout rerun: 9 outputs byte-identical; regenerated path_B/C/SE/W match the excluded files' SHA256
* Referee notes: Start point back-solved from each destination; terminal timing fit by construction, frequency partly so; earlier fit worst miss ≈2.1× the 29 μs scale

## Referee detail

- **Fully self-contained and fully reproduced.** solve, verify, stress, steep, earlier and holdout (each under 8 s) give byte-identical witness, path_A, sensitivity, negative, earlier, holdout, verification.txt and parameters.json. The regenerated path_B/C/SE/W.csv match the SHA256 that _STAGING.txt records for the excluded originals.
- **Checked:**
  - Five-site table: holds, headings, 44.52 / 44.65 / 43.77 / 42.24 / 48.48 NM, 524.3–525.9 s.
  - Terminal timing and frequency table (18,034.9 / 251.86; 18,382.1 / 179.67; 18,388.3 / −4.24).
  - 16,020 ft/min; 0.246–1.406 g; 305 KCAS.
  - Negative control z = −13.2; speed flag at 25.7–25.8 s.
  - Earlier-track table (313 / 439, 39.8 / 60.9, 36.1 / 50.2 μs; 479.38 kt at 180.33°; trend fits all at 485 kt); relocation controls 32.2–47.9 μs and 3.3–5.0 Hz.
  - C6 call +3.10 / +3.10 / +3.17 / +4.80 / +4.06 Hz, controls +0.87..+5.51, 222.36 Hz.
  - Sensitivity table (280 / 352 / 334 / 341 / 316 / 336 / 321 KCAS; 376 s); ATSB slope misses by 10.4 Hz; east and south winds fail 00:11.
  - Replay 0.14 m / 0.16 J/kg.
- **Caveats:**
  - Each start is back-solved from its destination with z targeted to 0, so the terminal timing match is by construction. Descent rates come from the frequencies, so that agreement is partly by construction too (the REPORT says so).
  - The "Yes" is an existence result in a prescribed-control point-mass model that reaches all five sites alike, so it has no locating power.
  - The earlier-track worst miss of 61 μs is ≈2.1× the 29 μs scale.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `path_B.csv`: over 500 KB 712992 3f62c1d6899cf9718b24738a52ed5ac680c6c37cd7a63e425ec68906f0cc5a94
- `path_C.csv`: over 500 KB 713213 bf5944f4beb760c23a3eeae0b72590e25a20c77343013a1cab53326b6e5c5bfb
- `path_SE.csv`: over 500 KB 711627 a10cf5226a54995c7a64dbb1da8afdcaf7a0e71d086fe6ac9eed340607708b45
- `path_W.csv`: over 500 KB 713447 4cc61d04ed506d3bb031abca45434831ba8a8c1a7a913baac8f2751b762a064b

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
