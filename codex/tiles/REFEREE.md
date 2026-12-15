# Referee record: tiles

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: What do the public 5 m layers show at Class 2 contacts FE0194 and FE0196?
* Headline: FE0194: no returns within 1 km in any layer. FE0196 texture sits at the control median, so there is no basis for identification.
* Numbers rerun: FE0194 layer 0 rerun: 0/1234 cells ≤100 m, 0/123,581 ≤1 km, edge 1525.7 m, identical to `pixels.csv`. Other 7 crops excluded
* Referee notes: Layers 2 and 3 are blank everywhere (at FE0196 too), so "all four layers" really rests on 2 layers. The report paraphrases the FE0196 catalogue text selectively (omits "long narrow object … not consistent with surrounding geology")

## Referee detail

- **Rerun:** FE0194 layer 0 reproduces `pixels.csv` row 1 exactly. `compare.py` cannot run (7 of 8 crops excluded). `extract.py` is a network fetcher and was not run.
- **Consistency:** `comparison.csv` "above" counts and target values match. At 75 m the median std is 15.391 against the target's 15.387. The `windows.csv` axis-angle and contrast-flip numbers match.
- **Caveats:**
  1. Layers 2 and 3 are uniformly blank at both sites (identical crop hashes), so they carry no information. The FE0194 claim rests on layers 0 and 1, and the layer-3 crop also depends on a heuristic offset recovery (`extract.py:19-37`).
  2. The REPORT paraphrases the FE0196 record as distortion under the vehicle. The catalogue text (`p2.geojson` CONTACT_DE) also says "long narrow object … not consistent with surrounding geology" and should be quoted in full. The display-only conclusion still stands.
  3. Some across-track control offsets are missing ("where coverage permits").
  4. FE0196's ring contrast at 75 m (0.99) is below 15 of 16 controls, so "median" holds for std only.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `FE0194_1.npz`: array over limit 90719 6cb3cd7b115c1052cb6c11e333a5bd88c927116565e0150a9269cac0d61951ad
- `FE0194_2.npz`: array over limit 14462 861cc34703d6b3b184b993171c54085a959b649b955ea0d11f7be62a95921498
- `FE0194_3.npz`: array over limit 14316 4950fc4de4c16f92f21fbc2519d578dca31c21bdd7355d930e39c9f43255b42f
- `FE0196_0.npz`: array over limit 442867 4cf4527e9efa481160ca96fe565e9b9d26afe1430632c5c4453c6f270d74bf75
- `FE0196_1.npz`: array over limit 612615 5e35ef25c2921cf542ec8d21306dc21f1545aeff938a4f1d82475d67d240fcc4
- `FE0196_2.npz`: array over limit 14456 687d54971b81579cad5021ab8fb3ee8ebb18caa1c7b604b953258a312db9eeb8
- `FE0196_3.npz`: array over limit 14307 4f5a640d5e5e3e39b9833f2c70b697c844c5a58edb03c1cf5951d8c7c7b6570f
- `contact.png`: type excluded (.png) 289295 79fc66ae6d308cc55c5e77a9bd9018d73a52767e30ff76751da56616c379a005
- `test.png`: type excluded (.png) 158899 34931b7085c07927ca07657417f37193a1a84734a4f767d6d53cea7399eddde3

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
