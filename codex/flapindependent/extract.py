"""Rebuild prefix from supplied ship.npz (argument 1)."""
import sys, numpy as np
a=np.load(sys.argv[1])
np.savez_compressed('prior.npz',**{k:a[k][:1731468-1711961] for k in a.files})
