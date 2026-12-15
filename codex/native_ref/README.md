# A dark region near the edge of one comparison cutout

**No center window met the flatness, clipping, dark-patch or stripe thresholds. One of 840 neighboring windows met both the dark and stripe thresholds.** It was southwest of modeled position 10, numbered from zero in the [105 contact table](../powernative/mapped.csv). In that 25 × 25 pixel window, the darkest 7 × 7 block had median intensity 44 against a window median of 219. A stripe filter reached a contrast of 51. Both tests describe the same image.

Looking beyond that comparison window in the original 101 × 101 cutout, 173 connected pixels had intensities below 100. Their nearest pixel center lay 237 m from the nearest of the 105 modeled points. The region touches the left and bottom edges. Its full extent is unknown here. Changing the threshold to 80 splits it into two major regions of 77 and 61 pixels. A threshold of 120 gives 215 pixels. These [follow-up counts](dark.txt) use eight-neighbor connectivity. Brightness alone cannot distinguish terrain, shadow, acquisition geometry and image processing. Nothing here identifies an aircraft, validates a contact location or measures the quality of an inspection.

## Comparison design

The [plan](PLAN.md) used [public Deep Tow mosaic cutouts](../powernative/README.md). For each center, eight comparison windows sit at offsets of −32, 0 and +32 in each image axis. The windows do not touch within a cutout. Between cutouts there is substantial overlap. The 105 full image footprints form 25 connected groups by overlap. The smaller center windows form 59 groups. Treating all locations as independent could exaggerate differences.

* Flat means a 7 × 7 window with intensity standard deviation at most 1. Clipped means at least 32 of 625 pixels equal to 255. Dark means a 7 × 7 median at most 60% of the window median. No window met the flatness or clipping rules.
* Stripes are sampled with 19 × 3 templates at six orientations, each at five positions within two pixels of center. Both flanking medians four pixels away must differ from the central bar in the same direction by at least 30. Rounding oblique samples can repeat pixels. Lowering contrast to 15 flags eight comparison windows and raising it to 45 flags one. Center counts stay zero.
* The median adjacent absolute difference is 10 for both central and comparison windows. In 4,096 paired shifts choosing the same offset for all members of an overlap group, 713 mean standard deviations were at least as low as the center result. For mean stripe contrast, 3,564 were at least as high. These are sensitivity checks. Exchangeability of nearby windows is unverified.

## What the checks can miss

In 4,096 trials per class, the tests recovered every planted high-contrast block, saturation patch and aligned bar. No homogeneous noisy sample or scrambled block or bar met the main dark, flat or stripe thresholds. Two numerical implementations agreed on local variance, relative darkness and stripe contrast. On real neighboring windows, aligned bars darkened by 60 units triggered 4,083 of 4,096 flags. Moving the bar four pixels beyond the tested center offsets reduced that to 20. Reducing aligned contrast to 20 gave six. The detector is highly selective. This experiment cannot certify visibility of objects even in unflagged windows.

Run `sh replay.sh` with NumPy 2.5.5, SciPy and pyproj next to powernative. [Window metrics](checks.csv) · [Frozen controls](results.txt) · [Additional diagnostics](EXTRA.md). The table's positive y direction is down, or south. Attribution and source range receipts are retained in the parent imagery package.
