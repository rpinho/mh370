# Referee record: hindcast

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can objects drifting from the arc contacts reach the Pléiades objects of 23 March 2014?
* Headline: At 1.2% wind drift, FD0078 ends 754 m from PHR4_19; the second wind dataset gives 6.67 km. The match is not robust.
* Numbers rerun: Trajectories not rerunnable (`velocity.npz` excluded; `../timing` absent). The disk row of `controls.csv` recomputed from `disk.npz`: exact (912/976/1038; 4/37/105). Wind-file hashes match
* Referee notes: The buoy check ("157 and 373 km") has no code, data or log here, so it cannot be checked. The claim that the "included files suffice offline" is false. The match was selected post hoc from 12 × 3 × 70 combinations (disclosed)

## Referee detail

- **Rerun:**
  - `verify.py` fails without `velocity.npz` (excluded), and `arc.py` needs the absent `../timing`.
  - The disk row of `controls.csv` was recomputed from `disk.npz` and is exact: 912/976/1038 end in a scene; 4/37/105 end within 754 m of the target, any grade-5 object and any object; 607 and 1414 end within 5 and 10 km.
  - Wind-file hashes match `challenge.log`.
- **Consistency:**
  - The REPORT table matches `endpoints.csv` and `overlap.csv`.
  - 754 m and 6.67 km appear in `wind_test.csv` and `challenge.log`; the independent integrator in `verify.log` agrees to 0.007 m and 1.5 m.
  - Timing and wind-drift sensitivities: 2.26 / 1.24 km and 2.29 / 1.03 km.
  - Exactly one of 36 runs ends inside a scene.
  - Step-halving changes endpoints by ≤11.5 m.
- **Caveats:**
  - The buoy validation ("157 and 373 km") has no code, data or log in the folder, so it is unverifiable.
  - The "included files suffice offline" statement is false (`velocity.npz`, `grid.csv`, `tracks.npz` and `../timing` are missing).
  - "Sixteen current values matched" and "125 intervals" cannot be checked.
  - The match was selected post hoc from 12 contacts × 3 wind settings × 70 objects. This is disclosed, and the conclusion (not robust) is appropriately cautious.
  - Inherits the pleiades footprint caveats (the files are byte-identical).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `REPORT.md.bak`: type excluded (.bak) 4430 78f8a8c8680e6bf41907ce736aa12208319683bcccf78028684dd37a6ec1b2da
- `axes`: type excluded (noext) 171896 c6649e62629a74a65811a89352064e14bef4aed1e060ed21bc81ad287b0b6477
- `das`: type excluded (noext) 4615 11215938d6a311c5d915ca20b4c9504c5b2aa519bfe658f1f73c3c9a24ae1cfa
- `dds`: type excluded (noext) 2342 6202ae376e68dd29bf904dc6cf6f730ce7545ad8fb150cee0b7313429c4317ec
- `drift.png`: type excluded (.png) 198533 6c493322f7d3af3b89b4f1c5487d047389a5f68288e1e0050d51dadc645714ae
- `grid.csv`: over 500 KB 679462 a7491a061333af9a38827fb85eaa55f10bd21d05ec4b5619c0d7cdb4fbea61c6
- `grid.py.bak`: type excluded (.bak) 493 724a63952c2ad8c16be05f05206bdd0c53ee79f598aa94b372d2a56289ff29a0
- `plot.py.bak`: type excluded (.bak) 3618 2284bd44934b9145ec2ab40c63149d6379dcd2c77a7809e4bd37417a0882ae14
- `small.png`: type excluded (.png) 87076 51ca3c8e9cd3e32123800ff03eb6815b08390ebc363d46d61fb5bcbb0e088bef
- `tracks.npz`: array over limit 107765 2516f752e7b041b457de5b5c2ce1a5b6218787792e504d9f5ee91d8f191d1c53
- `uv519-519.dods`: type excluded (.dods) 177667 2f4324e399c84e49214dae77898ab388a38b172dfd55ca7f184bbcb30b8e516d
- `uv519-530.dods`: type excluded (.dods) 2129157 c304a578280dfc075efb476028c276624e1335fff571fd9afdc3bfacf4ad4b05
- `uv531-542.dods`: type excluded (.dods) 2129157 a642abe7809092532e22cc396fae860f87acbfb5bcad64079e8f5874681d7d06
- `uv543-554.dods`: type excluded (.dods) 2129157 eef5609b92de66cbee8c6ced1f7e2c60035c7dfe721464ca57893ec46d79bc63
- `uv555-566.dods`: type excluded (.dods) 2129157 12b93a4867926f56293582875f6528c615f12dd507e259a789286eb9d83aa40f
- `uv567-578.dods`: type excluded (.dods) 2129157 449b1d458d7a889f889ec5a5749b551c6b1999be0b63a433bb6c856d3fd2bd9c
- `uv579-590.dods`: type excluded (.dods) 2129157 817f71a9eb3788acb9547f9ebb086939c768350206f63681a1ed1fcd8fb91832
- `uv591-602.dods`: type excluded (.dods) 2129157 6245d12c6d2632da92b0657e995700393a060968ba297b9a52e33a11d9b78700
- `uv603-614.dods`: type excluded (.dods) 2129157 876c9daf9791e08b0c49afcb287ccdbba8f774d98cdb16bc751f90168726718d
- `uv615-626.dods`: type excluded (.dods) 2129157 15c053d6d7612b9235fde12663894da3a1901ce2817c66059f2ac5b4bc7b2b83
- `uv627-638.dods`: type excluded (.dods) 2129157 036ac97fb9a5fe4ccda12711a38f2e0aa9270cb2c6ee2e3b05d837c3beaa30a8
- `uv639-644.dods`: type excluded (.dods) 1064707 7b8c3dccf580320ec6c6c9933237394716c48824eda0bc11cedb705f8dfd5640
- `velocity.npz`: array over limit 7567776 7ee2995446dd586958aed75349429ab4f7791b8b8126493295eb165f73d8872a
- `wind.das`: type excluded (.das) 1896 8f151254127edf39b969f799e46a6313d73419a010570063b6cba610503a00f5
- `wind2.das`: type excluded (.das) 2616 a1e018253675eadc5dbac9ca593a7bb7f83e7af2c7d232a9a0f0ae4818f60fbb

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
