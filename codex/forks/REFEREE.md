# Referee record: forks

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: What does one extra second of bank do to the endpoint?
* Headline: Same history allows endpoints 124 km apart; ±1 s ≈1.9 km
* Numbers rerun: fork.py rerun: endpoints.csv and branches.csv byte-identical, log identical; table checked against mask.csv
* Referee notes: classify.py needs ../joint; Inside/Outside rests on 0.15–1 km margins from approximate public outlines

## Referee detail

- fork.py rerun (4.9 s, using ../dynamics): endpoints.csv and branches.csv byte-identical; stdout = fork.log. classify.py needs `../joint`, so mask.csv was not regenerated. branches.png is not staged.
- **Table checked against endpoints.csv and mask.csv:** −5: 9.50 km in/in; −1: 1.90 km in/out (+0.147 km); 0: out/out; +1: 1.89 km in/out (+0.330 km); +5: 9.44 km out/in. 123.835 km; the 80 s case is 32.854 NM from the arc.
- **Caveats:** Inside/Outside margins of 0.15–1 km are smaller than the uncertainty of digitised public outlines, so they are not coverage facts. The fitted example was built to hit A (disclosed).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `branches.png`: type excluded (.png) 192739 06ab5a6307fe3d8c4b6ddd10decdbccfb5e5e02fcfa509ca99497609e726c544
- `plot.py.bak`: type excluded (.bak) 3914 e8582f90985b4a5504122a2b728337c5a2831a299aec81feee17c40c1c6af88e

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
