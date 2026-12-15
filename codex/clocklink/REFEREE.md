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

`SHA256SUMS`: 1 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
