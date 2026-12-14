import json

import numpy as np
from scipy.sparse import load_npz

from model.catalog import CLASS_ORDER, LAT_GRID, get_official_mh370_catalog

lat = LAT_GRID
from model.model_b_physics import ForwardEnsembleResult, ModelBPhysics

with open("raw/windage_backtrack_unblind.json") as fp:
    ref = json.load(fp)
items = get_official_mh370_catalog()
b = ModelBPhysics(None)


def read(s, i):
    return load_npz(f"cache1000/{s}_{i}.npz").toarray().reshape(21, 32, -1)


def get(s):
    ll = []
    for i, c in enumerate(CLASS_ORDER):
        d = read(s, i)
        ll.extend(
            np.log(
                b._item_likelihood_from_ens(
                    ForwardEnsembleResult(0, 0, 1000, d, {}, 30), item
                )
            )
            for item in items
            if item.class_id == c
        )
    return np.array(ll)
