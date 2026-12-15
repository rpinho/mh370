# Referee record: fuelend

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does forcing routes through the light raise fuel needed?
* Headline: 34 pairs need 345–783 kg more; −3% clears all
* Numbers rerun: check.py passes; tables and stress counts recomputed: match
* Referee notes: end.py needs absent siblings; light constraint confounded with 21:30 vs 21:00 turn time (said in the body, not the title)

## Referee detail

- end.py and stress.py need `../routeweather`, `../longwidth` and `../lightbend` (absent; `../fuelwidth` is present). SHA OK; check.py passes (paired 645.5–782.8 and 345.2–543.4 kg; step ≤0.049 kg; ground-hold ≤0.585 kg).
- **Recomputed:**
  - Margins: prior −267..+114 / −292..−21; light −1,047..−534 / −835..−368 kg.
  - 7.71–8.47 min outside the table; climb ≈70 kg; joins ≤4.4 mm.
  - Light-family stress: −1% 0/0, −2% 14/27, −3% 34/34.
- **Caveats:**
  - The title attributes the extra fuel to "forcing the route through the light". The pairs also differ in turn time (21:30 vs 21:00), which the body discloses, so the effect is not isolated.
  - The stress test is post hoc.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
