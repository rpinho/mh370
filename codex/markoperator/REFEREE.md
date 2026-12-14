# Referee record: markoperator

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: What do the 2019 and 2024 operator maps show in the disputed 22 NM window?
- Headline: "The operator's 2019 chart strongly favors the Malaysian strip interpretation of how the search was drawn." No independent accepted 2018 AUV record; keep the window for a records check.
- Numbers rerun / recomputed: Not rerunnable (PDFs, KML, relief, vessel cache absent). Recomputed from `results.txt`: 85.85 / 7.70 / 6.44; 49.58 / 0.81 / 49.61; held residuals 1.69 / 4.26, 1.92 / 7.75, 2.05 / 25.18; grey minima under shifts 81.23 / 73.51 / 60.75 / 35.17.
- Referee notes: "Strongly" is stronger than the numbers. Only the 2019 slide supports it. The 2024 map is half unreadable (49.61% unclear). The two maps share geography (99.62% agreement), so they are not independent. A 10 km registration shift drops grey to 60.75% and 20 km to 35%. The target lies inside the older (grey) polygon. The conclusion, no change to coverage or detection probability, is well hedged. Suggest "favours", not "strongly".

## Referee FATAL-list items and release flags

- Wording the referee judged stronger than the numbers: "strongly favors" (one slide; a 10 km registration shift drops grey to 60.75%).
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: results.txt: target grey/OI/unknown 85.85/7.70/6.44. Shift minima at 2/5/10/20 km: 81.23/73.51/60.75/35.17. GMT 87.41. vessel.csv has 30 rows in the window (README 30).
- Ledger rigor notes: Freeze 142ddec. Color thresholds chosen visually after the plan (stated, ±10-level sensitivity given). Held residual median 1.69 km but max 11–47 km.
- Location relevance (ledger): NONE. Supports keeping the old 2014–17 credit in the window.
- Dropped threads: Query OI/Malaysia for mission IDs, underwater nav and accepted swaths at 14 Mar 00–14 UTC and 28 Mar 17–21 UTC 2018. Never done (needs contact, Ricardo's call).


## Excluded from this staged copy

- Directories: `.reg/`, `__pycache__/`, `.git/`, `tmp/`, `.replay/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: (noext) (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
