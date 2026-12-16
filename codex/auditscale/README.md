# C · Terrain scale changes local rankings and calibration depends on the null model

**Holds** · 15 December 2026 · Hub README lines 104 at `7b0bba2`

Replacing terrain on adequately paired cells retains 1,259/1,534 (82.1%) of Model B’s top density percentile and 1,413/1,534 (92.1%) of C’s. The leading regions persist. Published tiles span 191–206 m. Geoscience Australia (GA) Phase 1 pixels are 150 m in Web Mercator and 117–127 m on the ground.

## Evidence and limits

The replacement requires at least 80% paired slope samples and 80% complete native 3×3 neighbourhoods (115,861 of 135,948 valid ±40 NM cells). Elsewhere terrain is unchanged. Priors, masks and detection settings stay fixed. The percentile uses all positive densities in the corridor. At native physical spacing 19,208 replaced cells switch 5°/15° slope class. The two grids may share source data.

On 113,142 strictly paired cells, changing the native slope offset to 200 m moves 14,664 (13.0%) across classes. Doubling the interval moves 18,475 (16.3%). Slope offset dominates. Raw terrain ruggedness also increases with step length. These comparisons cannot isolate instrument effects.

* The synthetic top-fifth recovery is circular. Its generator uses the prior multiplied by Model C survival. Exact recovery on steep terrain is 87.35% B versus 94.07% C. Across all valid terrain the ordering reverses to 59.5% versus 56.5%.
* Of the 7,070 downsampled two-axis circular shifts, 527 (7.45%) leave no more mass than observed. Restricting to pure cross-track gives 13/70 (18.6%). Neither clears 5%.
* Of 400,000 latitude permutations, 41,152 (10.3%) meet that criterion with a zero-mass strip assigned zero survival. Dropping that strip gives 3.56%. Keeping only strips above 0.1% prior gives 90.1%. A second digitization gives 130,829/400,000 (32.7%) with all strips. Neighbouring strips are correlated. This is inconclusive for calibration.

## What would change this conclusion

Independent detections or simulations generated outside both fitted models, prespecified shifts and mass cutoffs, and detection parameters calibrated at the actual measurement scale would test these conclusions.

## Replay

Run `sh replay.sh` from a fresh copy of this folder. Set `PYTHON` to select the interpreter. The script checks inputs.sha256 before and after execution. Python 3.12 and NumPy suffice. check.py recomputes rank overlap from unlocated rank pairs, class changes from transition tables, and permutations from strip sums in comparisons.npz. It recounts shift_ds_full.npy against the observed statistic in calibration.json and checks the recorded recovery ordering. The full model outputs are in terrain_models.json and calibration.json. Regenerating terrain, shifts and the recovery probabilities requires the upstream inputs.

## Clean replay

Passed in a separate copy. The default checks use evidence and code from the independent review. This packaging passed final review on 16 December 2026.

## Sources and full rebuild

The reference is the [residual map at 094363d](https://github.com/rpinho/mh370-armada-residual-map-2026/tree/094363dbd79252567e264fb7fee0ed4a42d178a4) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reconstruction adapts the blind referee's analysis and uses the published model for the underlying grid, loaders and detection functions. The default replay uses derived evidence. No raw tracks, track footprints or claim of accepted coverage are included.

For an optional upstream rebuild use a separate working copy, the release's Python environment, and only data you are authorized to use. Export MODEL as the release root containing src and DATA as its original data directory including the tracking inputs. Work from this folder. The rebuild writes intermediate spatial data locally. Keep those intermediates out of the repository.

Also export GA as the extracted [GA Phase 1 bathymetry raster](https://files.ausseabed.gov.au/survey/Southern%20Indian%20Ocean%20(MH370)%20Bathymetry%202017%20150m.zip) and TILES as the parent of small, wide and mask [GMRT](https://doi.org/10.1029/2008GC002332) tile folders. upstream.txt pins these inputs. The small and wide tiles also appear in [auditterrain](../auditterrain/). Survey credit goes to Geoscience Australia and the governments of Australia, Malaysia and the People’s Republic of China.

Create out/ and run rebuild/01_baseline.py through 05_models.py in numeric order, then `python rebuild/reduce.py . out`. Compare out/comparisons.npz by array with the supplied reduction. The alternate digitization is in inputs/.
