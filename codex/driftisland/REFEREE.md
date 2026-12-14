# Referee report: driftisland

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** Could historical drifters starting near the 313 modeled contacts reach Réunion (within 300 km) inside the 508-day window?

**Headline:** Two buoy tracks account for every encounter. Neither came within 100 km. This cannot rank locations.

**Numbers rerun or recomputed:** Not rerun: `check.py` needs sibling folders (`terminalfootprint`, `driftwide/wide.csv.xz`, drift archive) and `new0.csv.xz`. Recomputed from `cohort.csv` and `groups.csv`: at 50 km, 115 IDs, 49 full, 1 hit (132634, day 390.25, ends day 392.25 at 260.456 km), 65 incomplete without a hit. At 25 km, 85 IDs, 33 full, 2 hits (132634; 300234066023030 at 504.75 d), 51 incomplete. No `inner` (≤100 km) flag anywhere. The closest approach is 189 km at 25 km. Feb–Apr drogue-lost subset: 15 IDs, 4 full, 0 hits at both radii. Left-turn: 93 of 102 contacts have a 50 km encounter and 0 of 102 at 25 km.

**Referee notes:** `cohort.csv` and `groups.csv` hash-match. `new0.csv.xz` is unstaged, so the three queried tracks and the 14-gapped-ID claim cannot be rechecked. The 508-day cut is a bound (recovery date), and the README says so. The "every encounter" wording is true only at the 300 km definition. The one 50 km hit ends only 2 days after crossing. The README is open about the clock-sensitivity (510.25 vs 504.75 d). Per-contact hit counts (211 of 313 at 50 km, 102 at 25 km) are not independent, as the README warns.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NONE.

Preregistered about 2 minutes before the results. The single 50 km hit would vanish if complete follow-up were required.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `new0.csv.xz` (84752 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
