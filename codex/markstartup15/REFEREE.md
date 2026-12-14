# Referee report: markstartup15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Do public sources establish a hard bound (0–6 Hz) on how far the satellite-unit startup frequency can change in 8 s?
- Headline: No: 0–6 Hz is a useful sensitivity case, not a hard bound; larger decreases are possible in simple models; no historical pair has both a trusted request and an independently timed short outage in flight
- Numbers rerun or recomputed: check.py not rerunnable (raw/log.pdf, inmarsat.pdf, holland.pdf absent; only SHA256SUMS). Read audit.txt and recomputed: log pairs 7.040 s/−131 Hz and 8.027 s/184 Hz ✓; 142−273=−131, 182−(−2)=184 ✓; interval arithmetic 138–230 and 132–230 Hz ✓ (184 ±46 with 0 or 0–6 Hz thermal); −113…+119 Hz = 17−130 … 136−17 ✓; τ=60/150 s examples 12.52/5.21 Hz; Fig. 8 reading 7.097 s, 6.50–7.72 s (±0.5 px), 6.17–8.08 s (±1 px), 6.786 Hz scaling; rank control 0.13928 vs 1/7 = 0.14286 ✓
- Referee notes: The headline is a negative/limits claim and is worded as such. Figure-8 raster measurements (7.1 s event) are pixel readings with ±0.5–1 px sensitivity that already include 8.027 s at ±1 px, so they do not distinguish. All thermal examples are illustrative; no calibration data. Statement that the −131 Hz pair is "not an oscillator counterexample" depends on Holland's exclusion of that request (source not present to check).

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Log times: 00:19:37.443 − 00:19:29.416 = 8.027 s and 18:25:34.461 − 18:25:27.421 = 7.040 s ✓. Exponential examples 100(1 − e^(−8.027/60)) = 12.52 Hz and τ = 150 s gives 5.21 Hz ✓. Rank-symmetry 1/7 ✓.
- Rigor: Plan first (31b2555) before source analysis. Primary PDFs are hash-pinned.
- Location relevance: NONE directly. Undercuts every exclusion that relies on a 6 Hz cap (markradio15 / markradioaudit).
- Dropped threads: The raw paired timestamps, quality and channel data, and same-unit restart tests it lists are not public, so blocked.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.gitignore` ×1, `dir:.git` ×1, `dir:raw` ×1, `dir:tmp` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
