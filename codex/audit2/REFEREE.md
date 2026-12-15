# Referee record: audit2

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Independent re-integration of 88 bank-hold forks
* Headline: Result reproduces; endpoints 123.835 km apart; ±1 s moves ≈1.9 km; still ≈6.8 km up at 00:21:06
* Numbers rerun: audit.py rerun: replay.txt and replay.csv byte-identical; all REPORT numbers checked
* Referee notes: Drift section (drift.py) needs an absent archive; independent code but identical frozen inputs

## Referee detail

- audit.py reads `../dynamics/{parameters.json,witness.csv}` and `../forks/endpoints.csv`, which are present. Rerun (1.2 s): replay.txt and replay.csv byte-identical.
- **Checked against replay.txt and replay.csv:**
  - 123.835 km.
  - ±1 s: 1.894 / 1.896 km, +1.539° / −1.536°, 0.032 s.
  - 80 adjacent integer pairs: 1.793–1.981 km, median 1.892 km.
  - Headings 196.5° / 319.8°.
  - 305.05 KCAS, M 0.760, lift 0.246–1.406 g, accelerations 0.744 g down / 0.402 g up, lift rate 0.69/s, heading rate 1.63°/s.
  - Drag work 106.71–106.72 kJ/kg; 253 kt at sea level.
  - 6,808–6,813 m at 00:21:06; satellite elevation 38.81–38.87°; 17.83 NM.
  - Maximum discrepancy against the original endpoints ≈1 cm.
- **Not rerun:** drift.py needs `../drift/deliver/observations.tar.xz`. drift.txt does match the text (161,057 / 381; 74 d 6 h; 74; 583.44 / 584.57 km; 522.25 / 495.75 / 470.25 d).
- **Caveats:**
  - "Independent" means independent code with the same frozen parameters, so it checks numerics, not physics (the REPORT says so).
  - The ±1 s inside/outside margins (147 / 330 m) come from ../forks/mask.csv and are below the precision of the outlines.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):



Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
