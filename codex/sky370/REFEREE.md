# Referee record: sky370

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Is the satellite clear of the horizon at the final events?
* Headline: Elevation 38.72–38.85° at 00:21:06; clearance ≥33.70°; ≥12.98° under a 100 km satellite shift
* Numbers rerun: `clearance.csv` reproduces the stated values; an independent spherical calculation gives ≈38–39°
* Referee notes: `sky.py` needs unstaged `terminalfootprint`/`earlierarc`; the README truncates rather than rounds (33.7052→33.70, 12.988→12.98), which is conservative; margins are tens of degrees

## Referee detail

#### Question
At the missed connection time (00:21:06 UTC), could Earth curvature or the aircraft's own wing plane have blocked line of sight to the satellite along the 313 modeled controlled post-burst continuations?

#### Headline
README.md:3-5: in all 313 continuations at 00:21:06, satellite elevation was 38.72-38.85°, clearance above the wing plane was at least 33.70°, and the heading-independent bound with a 100 km satellite displacement was at least 12.98°. "Earth curvature does not explain the missed connection in these examples."

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- sky.py NOT rerun. It imports `spatial` from `../terminalfootprint` and reads `../terminalfootprint/starts.csv` and `mapped.csv`; the satellite state comes from earlierarc. None of these were staged, and even controls() cannot run because the import fails at module level.
- `shasum -a 256 -c SHA256SUMS`: clearance.csv OK.
- Recomputed from clearance.csv: 2817 rows = 313 routes × 3 times × 3 pitch offsets. 313 distinct (i, mode) pairs.
  - t = 88.557 s (00:19:37.443 + 88.557 = 00:21:06.000): elevation 38.7194-38.8534 (matches 38.72-38.85). Clearance min 33.7052 (README "33.70"). Worst min 12.9880 (README "12.98").
  - t = 68.557: elevation 38.763-38.847, clearance min 24.99, worst min 13.03.
  - t = 108.557: elevation 38.680-38.875, clearance min 33.89, worst min 23.52.
  - So the bounds stay well above zero at ±20 s, and "same qualitative conclusion" holds.
- Independent rough sanity check (my own spherical calculation): a GEO satellite at 64.5E, 0-1.6N seen from 88.8E, 37.8S at 8.5 km gives an elevation of 37.7-39.3°. The 100 km stress angular radius is about 0.15°. This is consistent with the file.

#### Checks done
- Code review of sky.py. The `worst` bound = elevation - wing-plane tilt (acos n_z) - asin(1e5/rho). That is heading-independent, as claimed. There are asserts that body clearance >= worst bound and that the ellipsoidal and spherical elevations agree to within 0.002 rad. Controls cover 4096 random rotations against SciPy, a mispairing test and a limb-intersection test.

#### Notes/caveats
1. Regeneration is not possible from staged files (terminalfootprint and earlierarc are missing). The conclusion rests on the hash-matched clearance.csv plus the independent rough elevation check.
2. The README truncates rather than rounds: 33.7052 is given as "33.70" (rounds to 33.71) and 12.9880 as "12.98" (rounds to 12.99). This is conservative and immaterial.
3. Results are conditional on the assumed bank and pitch (air-path angle + 0/5/10°) and no sideslip, and the satellite is frozen at its 00:20 state. The README discloses all of these. "Allowing any heading" is accurate, but other attitudes are not covered, and the README says "a different attitude ... remain[s] possible". The negative claim is scoped to "these examples", so it does not overclaim.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
