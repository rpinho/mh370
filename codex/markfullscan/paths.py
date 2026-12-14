import os
from pathlib import Path
root=Path(os.environ.get("WORK","../..")).resolve()
paths=[root/p for p in ["surveygap/raw/gp.tif","turncomplete/raw/dhj_full.tif","markrepeat/raw/phase0.tif","markrepeat/raw/phase1.tif"]]
