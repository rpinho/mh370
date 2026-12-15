# Referee record: flapradar

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Did any archived SAR, or the L-band salinity sensors (Aquarius, SMOS), observe the FD0078 area early enough to choose between HYCOM and BRAN?
* Headline: Unresolved. No local SAR was found in the subset checked. The salinity tests lack power. The closest SMOS sample (00:06 UTC) is before the 00:20 release.
* Numbers rerun: **Script rerun**: score.py and independently.py were rerun from samples.csv and smos.csv. score.txt, stress.csv and independently.txt reproduced byte for byte. An h5py stub was needed because h5py is not in the venv and its functions are not called. All README numbers match these outputs, plus verify.txt, ellipse.txt and archive.txt.
* Referee notes: archive.py, sample.py, smos.py, ellipse.py and verify.py cannot run (../raw and ../local are missing, and shapely and h5py are not in the venv). The "BRAN better at 100 and 150 km" sentence holds for SMOS only. For Aquarius at 100 km around the launch point, HYCOM is lower.

## Referee detail

- **Rerun.**
  - `score.py` was rerun in a copy. Its output is identical to score.txt, and stress.csv is byte-identical.
  - `independently.py` was rerun. Its output is identical to independently.txt.
  - The venv lacks h5py, so I added a stub module. sample.py imports h5py but its functions are not called on this path.
- **Claim vs files.**
  - Aquarius and CAP 120 km and ellipse rows, and the SMOS 50 km and rain-corrected rows, match.
  - Dropping the 15-center A692 pass makes SMOS favor BRAN (0.5764 vs 0.5735).
  - At 100 and 150 km, SMOS favors BRAN for all three widths, both retrievals and all three centers. I checked all 18 cases.
  - Correlated recovery: 61–62% for SMOS at 100 km, 72–73% for SMOS at 200 km, 63.5–64.2% for Aquarius. The 10× controls are at least 99.9%. Scrambled data prefer HYCOM 100% of the time.
  - Nearest SMOS sample: 11.469 km at hour 0.105 (00:06 UTC), observed 34.698 ± 0.723, models 35.202/35.239.
  - The March 13 comparison gives 0.444 vs 0.355 within 50 km and −0.014 within 100 km.
  - The archive counts (434 global records; 257/28/22 SAR, none intersecting; ASF 0 and 85) match archive.txt.
- **Caveats.**
  - The sentence "At both 100 and 150 km BRAN has smaller residuals …" applies to SMOS. For Aquarius at FD ≤100 km, HYCOM is lower (0.16015 vs 0.16140).
  - The SAR search covers a public subset of catalogs. Several catalogs timed out or needed authentication (stated).
  - Salinity is a tracer, not a current, and the recovery tests are well under the study's own 95% bar (stated).
  - archive.py, sample.py, smos.py, ellipse.py and verify.py could not be rerun.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `.git/`: excluded dir (vendored/cache/git/raw)  
- `.gitignore`: type excluded (noext) 13 32dae3052f331ee34d628ef535709b301259a45df7c7522c4d35dcf49873f00b

`SHA256SUMS`: 193 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
