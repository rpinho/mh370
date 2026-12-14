# Fetching the external input `fig65.jpg`

`fig65.jpg` is not included here because it is a third-party figure. `area.py`, `register.py`, `plot.py` and `replay.sh` need it in this folder.

- **Source:** Australian Transport Safety Bureau, *The Operational Search for MH370*, final report, 3 October 2017. Figure 65 is on PDF page 97.
  https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=97
- **Expected file:** `fig65.jpg`, the JPEG image embedded in that page, 886 x 771 pixels.
- **Expected SHA-256:** `44478b606fd1cacab7df07720c3be40eb42664f60b27d19f1693bda9b67c4672`. `area.py` asserts this hash before it reads the image.

## Steps

1. Download the report PDF from the URL above.
2. Extract the embedded image from page 97 without re-encoding it. For example, with poppler:
   `pdfimages -j -f 97 -l 97 operational-search-for-mh370_final_3oct2017.pdf p97`
   This writes the page's embedded JPEG streams as-is (`p97-000.jpg`, ...).
3. Find the 886 x 771 image, rename it `fig65.jpg` and place it in this folder.
4. Check it with `shasum -a 256 fig65.jpg` against the hash above. A screenshot or re-rendered page will not match. Only the original embedded JPEG stream will.
5. Run `sh replay.sh`.

These steps were not executed during staging: the PDF was not downloaded. The hash comes from the study's own `SHA256SUMS` and the assertion in `area.py`, and it matches Codex's local copy. If a later edition of the PDF re-encodes the figure, the hash check fails, and the Figure 65 claims remain external-input claims.
