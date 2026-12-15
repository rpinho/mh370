# Referee record: clocklink

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can either radar clock link to the proposed 18:28 route?
* Headline: Australian clock links under a linear speed change; Boeing clock needs extra speed
* Numbers rerun: Full replay: cases.csv byte-identical; all four reports match results.txt exactly
* Referee notes: "Link" means ≤2 timing widths (none ≤1); every level example misses the 18:27 frequencies by 10–29 Hz; Boeing counterexample is post hoc

## Referee detail

- Self-contained. Reran run.py (2 s): cases.csv byte-identical. report + validate + boundary + doppler output equals results.txt exactly. SHA OK.
- **Checked:**
  - The table is the increment-0, 5 NM rows (B 32/0/0; D 48/24/13; V 32/32/16; proxy 16/0/0).
  - 144 = sum of turn-limited 10 NM rows over 4 models × 3 increments; all ≤2 widths, none ≤1.
  - 71 level examples; 18:27 residuals −29.0 to −9.9 Hz; 0 within 7 Hz.
  - B needs 49.648 NM against a 47.875 NM budget.
  - The unshifted 49.09 NM is not printed by any script; my own WGS84 geodesic from proxy to target gives 49.093.
  - B at 290.50° / 40 kt: 4.13 NM, 0.56°/s, 1.56 widths.
  - Independent integration: 6.1 mm / 2e-5 μs (README rounds to 0.007 m / 0.00003 μs).
- **Caveats:**
  - The headline "permits a link" means position plus ≤2 early-timing widths; no case meets 1 width.
  - Every level D example misses the 18:27 frequencies by 10–29 Hz.
  - The 73 climbing cases have no Doppler check.
  - The Boeing counterexample comes from a post hoc finer sweep with a 40 kt increment.
  - `.scratch/test/` is a stale duplicate (no cases.csv) and should be ignored.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `.scratch/test/.git/`: excluded dir (vendored/cache/git/raw)  
- `.scratch/test/cases.csv`: over 500 KB 664134 a80ec87d77c46751ed62632758701622b5a518c3954d744bca8ffd8bf548bfab

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.

Removed from the release on 2026-12-15 because release folders may not contain dot-folders: `.scratch/` (12 files; in this repository's git history before that date):

* `.scratch/test/PLAN.md` (1454 bytes) sha256 51f7a802890e2a8d5799baa92562dc73cf192d03522f19e2c6f296dd8e6767cd
* `.scratch/test/README.md` (3981 bytes) sha256 53d59d4d684447feb242aee6668fe45a770a749f2e68d20d60f72e430cd9b658
* `.scratch/test/SHA256SUMS` (921 bytes) sha256 3aaf976b9210fc02d17a5a8daf7edf7c241cdbe996d17661a9548eb1a24e3132
* `.scratch/test/boundary.py` (548 bytes) sha256 8f8e8e54ebb958319368ce4f268dbf8e46c0604475dd7fb119252b10fbf76686
* `.scratch/test/doppler.py` (1233 bytes) sha256 cd26ad1ca3ac8882fa0fa84c7a6511b58ed5b86706b6bbc5a72de5f5b26d0c34
* `.scratch/test/measurements.csv` (404 bytes) sha256 aca98567d7b7317b95c9d5909b77fd1098ba01ec8be34e76917ad39f7eb3d083
* `.scratch/test/radio.csv` (5382 bytes) sha256 2809c67dd6eb9b504e81d17007f1b82889650a3292ec312ece8299536acba773
* `.scratch/test/replay.sh` (175 bytes) sha256 a0d56da50290ade3f7c8cca8821f184ccaa661d0485214266f2dba2cb8593ea9
* `.scratch/test/report.py` (775 bytes) sha256 c53b4746eab1a7dc95d1b351c4a527ce91858e1f1f140058dd41f5d3a40ddc20
* `.scratch/test/results.txt` (7984 bytes) sha256 22340175cf676defeaccd8d19f9dba1774294580eef9dfb1c6b155392703159b
* `.scratch/test/run.py` (3808 bytes) sha256 0ff7f02e5221b0cc30e64d1ebb4008e2172f71ee6d5533b053ef6a971f3bc883
* `.scratch/test/validate.py` (3001 bytes) sha256 86d9ecc4c396eea1c5d8a8d7eb19e752ca01ca4c295d25a2f401ab571d5cf988

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
