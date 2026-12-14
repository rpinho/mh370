"""Optional reconstruction from original project-local sources."""
from pathlib import Path
import hashlib,sys
import numpy as np
import pymupdf
def check(path,digest):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest
grid,report=sys.argv[1:]
check(grid,'a853e0485bfe7bedbe59a33f8e162a49e663ca1d487d5123ce19ea178bc6a7d5')
with np.load(grid) as d:
    grids=np.stack([np.stack([d[k][5*i:5*i+5,40:45] for k in ['lon_grid','lat_grid']],-1) for i in (39,43)])
np.save("blocks.npy",grids)
check(report,'bb6ccea27d83d42caeaea2dfaad9c8b0b8e9e12c7e75c103fbf0e09628509bf3')
with pymupdf.open(report) as d:
    for fig,pn,xref in [(53,84,236),(65,97,280)]:
        assert xref in [a[0] for a in d[pn-1].get_images()]
        pymupdf.Pixmap(d,xref).save(f'atsbf{fig}.png')
