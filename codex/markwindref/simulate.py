"""Rebuild the physical model independently per class and seed from checked fields."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from scipy.sparse import csr_matrix, save_npz

from model.catalog import CLASS_ORDER, WINDAGE_CLASSES
from model.fields import OceanWindFields, verify_data_checksums
from model.model_b_physics import ModelBPhysics

SEEDS = (42, 1177, 3219, 9835, 17945, 37876)


def run(pair):
    s, i = pair
    base = Path("cache1000") / f"{s}_{i}.npz"
    if base.exists():
        return
    c = WINDAGE_CLASSES[CLASS_ORDER[i]]
    b = ModelBPhysics(OceanWindFields("raw"))
    e = b.run_forward_ensemble(
        c.windage_alpha, c.leeway_angle_deg, c.leeway_scatter_deg, 1000, s + 101 * i
    )
    d = e.density
    save_npz(base, csr_matrix(d.reshape(21 * 32, -1)))
    print(s, i, flush=True)


if __name__ == "__main__":
    verify_data_checksums("raw", "raw/data_checksums.json")
    Path("cache1000").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        list(pool.map(run, [(s, i) for s in SEEDS for i in range(3)]))
