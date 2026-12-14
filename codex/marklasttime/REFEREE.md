# Referee record: marklasttime

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Do archived Arc 7 endpoints fit the 00:19:29 log-on timing, and does timing rank them?
- Headline: At an assumed 10 km height every archived Arc 7 point passes the 2σ (124 µs) request screen. The ordering within the set is fragile. No impact point can be inferred.
- Numbers rerun / recomputed: Rerun: `audit.py` controls (4 s). It matches the README exactly: bias −495679.070 µs, SD 31.09, SE 7.54, 3 seeds at 95.25–95.79% recovery, shuffles 2.03–2.22%, permutations 1.30–1.39%. Recomputed from `trial.txt`: every table row (2822/2907; 2748/2820; 2399/2459; top-tenth retention 32.6/39.0, 61.4/58.3, 0; 2623/2691; 2815/2898).
- Referee notes: The archive step is not reproducible here. `../../markgrid` seeds, `results.log` and `requirements.in` are absent, so the 2822/2907 counts rest on `trial.txt` alone. The "2822 and 2904 pass for every displacement" claim and the stress.py "disjoint top tenths" claim have no output file here. Passing is nearly guaranteed by construction (preselected endpoints, wide 124 µs gate, median offset +30 µs), which the README says. The folder bundles full-text copies of three third-party papers.

## Referee FATAL-list items and release flags

- Claim(s) with no supporting output file in this folder, read as unverified: "2822 and 2904 pass for every displacement" and the "disjoint top tenths" stress result.
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: results.log: bias mean −495679.070 µs, SD 31.09, SE 7.54 (matches). Primary rows show pass 1.0 for both archives. bias−10 top-tenth retained 0.3262/0.3897 (README 32.6%/39.0%). Corner test 2399/2822 (README 2399).
- Ledger rigor notes: Freeze 4db3a14 before endpoint access. Injection recovery 95%, shuffles ~2%. Two post-freeze stress tests labeled as such. Says plainly that timing can't pick a latitude (10,000 points from 15–39°S match to 1e-10 µs).
- Location relevance (ledger): NONE. Shows the BTO cannot separate Arc 7 latitudes.
- Dropped threads: None. Median residual +29.75 µs agrees with markprearc's +29.55 baseline.


## Excluded from this staged copy

- Directories: `__pycache__/`, `.venv/`, `.git/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: (noext) (1), .in (1), .log (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Withheld after referee review: full-text copies of three third-party publications (not Codex work, and not read by any script). Cite the originals instead:
  - `ashton2015.txt` d4d403075165048e08e175c0f612e1d21276114cc2f2e0e47091bf8ece82ff53
  - `DSTG_2016.txt` 8b5bd15902f46d267c4d96fd75bf12b06bad3a39e90e015d047a04b0f0be4e29
  - `holland_1702.02432.txt` 59cd343e25a324bc33d58e14e47a6a50a35a0407cf5a48cd044221547a9a8392
- `requirements.in` was staged after the referee run started, so the referee reported it absent.
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
