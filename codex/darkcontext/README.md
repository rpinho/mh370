# A dark patch at the edge of an image

The [window check](../native_ref/README.md) flagged one of 840 nearby windows. In a broader view the dark area follows a long band across the seafloor image. **Its apparent size changes from tens of metres to over a kilometre with the intensity cutoff.** These are connected areas in a processed mosaic. They do not identify a physical object or establish an acoustic shadow.

![Source pixels at two scales with simulated point indicated](context.png)

The green rectangle encloses the smaller image. Both panels use the same 0–255 grayscale. The cross marks the pixel containing a modeled water contact. The right panel shows the middle part of the wider extraction. The gray diagonal boundary illustrates changes in image intensity across the mosaic. Its cause cannot be determined from these pixels.

| Intensity below | Pixels in the main connected area | Largest pixel-center separation |
|---|---:|---:|
| 80 | 127 and 88 across two areas | 157 m and 87 m |
| 100 | 284 | 272 m |
| 120 | 352 | 274 m |
| 150 | 1,948 after merging with a neighboring area | 1,136 m |

At the cutoff of 100, 173 of the 284 pixels are inside the earlier cutout. Its nearest pixel is 237 m from the modeled point. The long axis is oriented 118° clockwise from north. Elsewhere in the 641 × 641 extraction another area at this same cutoff spans 973 pixels. The 284-pixel region does not intersect the raster tile boundaries. Tile boundaries and acquisition boundaries are different. At a cutoff of 80, three pixels in the earlier crop join the second component via pixels outside that crop. This explains the difference from counting only within the crop.

## Replay

Run `sh replay.sh` with Python, NumPy, SciPy and pyproj. Optional `python3 plot.py` uses Matplotlib. [Plan](PLAN.md) · [Results](result.txt). The analysis registers the exact original 101 × 101 pixels, uses eight-neighbor connectivity and checks 4,096 injected rectangles and inverse-contrast controls. The wider sample was selected after seeing the neighboring image. It supplies no estimate of a finding rate. To reconstruct the pixels, use `python3 recover.py PATH_TO_COPY` with the same [cached source ranges and north scripts](../powernative/README.md). The four tiles use two of the original 15 verified ranges.

Derived imagery from [MH370 Phase 2](https://doi.org/10.4225/25/5b0cd3b139def), Geoscience Australia, Governments of Australia, Malaysia and the People's Republic of China, 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
