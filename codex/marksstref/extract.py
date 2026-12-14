"""Optional full published trajectory verification and reduction."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

doc = json.loads(Path("usf_manifest.json").read_text())
m = doc["All_Drifters_Simulated_Trajectories_fromFeb25.csv"]
file = Path(sys.argv[1])
with file.open("rb") as stream:
    assert hashlib.file_digest(stream, "sha256").hexdigest() == m["sha256"]
temp = np.empty((50000, 309), dtype="f4")
starts = np.empty((50000, 4))
n = 0
for df in pd.read_csv(file, chunksize=309 * 1000, usecols=[0, 1, 2, 3, 4]):
    a = df.to_numpy().reshape(-1, 309, 5)
    stop = n + len(a)
    assert np.all(a[:, :, 0] == np.arange(n + 1, stop + 1)[:, None])
    assert np.all(a[:, :, 4] == 1424822400 + 43200 * np.arange(309))
    temp[n:stop] = a[:, :, 3]
    starts[n:stop] = a[:, [0, -1], 1:3].reshape(-1, 4)
    n = stop
assert n == 50000
np.savez_compressed("data/Feb25.npz", temp=temp, coords=starts)
