"""Held-out simulated WIO catalogs. Different seeds for generation and inversion."""

import json
from pathlib import Path

import numpy as np
from scipy.special import softmax

from study import SEEDS, b, classes, lat, pool, spatial, time_weights

N = 4096
grid = b.grid


def score_grid(d):
    # Separable Gaussian position kernel evaluated at every cell center
    a = grid.lat_centers
    x = grid.lon_centers
    y = np.exp(-0.5 * ((a[:, None] - a) / 2.5) ** 2)
    y /= y.sum(1)[:, None]
    out = y @ d.reshape(21, 32, len(a), len(x))
    for i, angle in enumerate(a):
        l = np.exp(-0.5 * ((x[:, None] - x) * np.cos(np.deg2rad(angle)) / 2.5) ** 2)
        l /= l.sum(1)
        out[:, :, i, :] = out[:, :, i, :] @ l
    return out.reshape(d.shape)


def ingest(truth, cid, rng):
    train = pool(SEEDS[:3], cid)[0]
    test = pool(SEEDS[3:], cid)[0]
    smoothed = score_grid(train)
    for cell in (1, 451, 2898, grid.ncells - 2):
        direct = train @ spatial(grid, grid.cell_lat[cell], grid.cell_lon[cell], 2.5)
        np.testing.assert_allclose(smoothed[:, :, cell], direct, atol=1e-13)
    count = np.count_nonzero(classes == cid)
    pick = np.empty((N, count), dtype=np.int64)
    t = test.copy()
    t[:, :10, :] = 0
    t[:, :, ~b.wio_mask] = 0
    for i in range(21):
        p = t[i].ravel()
        assert abs(p.sum() - 1) < 1e-9
        nz = np.flatnonzero(p)
        pick[truth == i] = rng.choice(nz, size=(sum(truth == i), count), p=p[nz])
    month, cell = np.divmod(pick.ravel(), grid.ncells)
    delay = np.exp(-np.arange(7) / 2)
    found = month + rng.choice(7, len(cell), p=delay / delay.sum())
    lat_noise = rng.normal(0, 2.5, len(cell))
    lon_noise = rng.normal(0, 2.5, len(cell)) / np.cos(np.deg2rad(grid.cell_lat[cell]))
    y = np.clip(
        grid.cell_lat[cell] + lat_noise, grid.lat_centers[0], grid.lat_centers[-1]
    )
    x = np.clip(
        grid.cell_lon[cell] + lon_noise, grid.lon_centers[0], grid.lon_centers[-1]
    )
    obs = grid.coords_to_cell(y, x)
    assert (obs >= 0).all()
    values = np.empty((len(cell), 21))
    for k in np.unique(found):
        ww = time_weights(30 * k, 32)
        f = smoothed[:, ww > 0][:, :, obs[found == k]]
        values[found == k] = (ww[ww > 0] @ f).T
    return np.log(values.reshape(N, count, 21) + 1e-6)


def main():
    rng = np.random.default_rng(84192)
    src = rng.integers(0, 21, N)
    pieces = np.concatenate([ingest(src, i, rng) for i in range(3)], axis=1)
    ll = pieces.sum(1)
    pred = softmax(ll, axis=1) @ lat
    scr = sum(p[rng.permutation(N)] for p in pieces.transpose(1, 0, 2))
    scrambled = softmax(scr, axis=1) @ lat
    truth = lat[src]
    paired = rng.permutation(truth)

    def r(x, y):
        return np.corrcoef(x, y)[0, 1]

    def describe(x, y):
        return {
            "correlation": r(x, y),
            "mae": np.mean(abs(x - y)),
            "within_2deg": np.mean(abs(x - y) <= 2),
        }

    null = np.array([r(pred, rng.permutation(truth)) for _ in range(4096)])
    out = {
        "n": N,
        "matched": describe(pred, truth),
        "random_pairs": describe(pred, paired),
        "scramble_each_item": describe(scrambled, truth),
        "flat_mae": np.mean(abs(-30 - truth)),
        "null_abs_corr_99": np.quantile(abs(null), 0.99),
        "permutations": len(null),
        "null_ge_matched": int(sum(null >= r(pred, truth))),
        "null_max": float(max(null)),
    }
    print(json.dumps(out, indent=2))
    assert r(pred, truth) > max(null) and np.mean(abs(pred - truth)) < out["flat_mae"]
    assert max(abs(r(pred, paired)), abs(r(scrambled, truth))) < out["null_abs_corr_99"]
    Path("controls.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
