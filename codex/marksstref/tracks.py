"""Version 4 Feb25 drifter IDs, endpoints and raw SST alignment. This is a sensitivity test."""

import numpy as np
from scipy.stats import spearmanr

from audit import D, records, write


def dtw(A, y, h=3):
    assert A.shape[1] == y.shape[-1]
    # B tracks previous row, columns relative to diagonal
    N = y.shape[-1]
    B = np.full((2 * h + 3, len(A)), np.inf)
    B[h + 1] = 0.0
    for i in range(N):
        U = np.full_like(B, np.inf)
        for j in range(max(0, i - h), min(N, i + h + 1)):
            k = h + 1 + j - i
            U[k] = (
                np.minimum(np.minimum(U[k - 1], B[k + 1]), B[k])
                + (A[:, i] - y[..., j]) ** 2
            )
        B = U
    return np.sqrt(B[h + 1])


def distance(x, y, u=55.5, v=-21.1):
    x, y, u, v = map(np.deg2rad, [x, y, u, v])
    return 12742 * np.arcsin(
        np.sqrt(
            np.sin((y - v) / 2) ** 2 + np.cos(y) * np.cos(v) * np.sin((x - u) / 2) ** 2
        )
    )


def controls(daily, coords):
    rng = np.random.default_rng(27431)
    K, M = 2048, 16
    idx = rng.choice(
        np.flatnonzero(np.isfinite(daily).all(axis=1)), (K, M), replace=False
    )
    lat = coords[idx, 1]
    bank = daily[idx].reshape(K * M, -1)
    truth = daily[idx[:, 0]]

    def run(signals):
        scores = dtw(bank, np.repeat(signals, M, axis=0)).reshape(K, M)

        def result(pred):
            return {
                "mae": np.mean(abs(pred - lat[:, 0])),
                "corr": np.corrcoef(pred, lat[:, 0])[0, 1],
            }

        best = scores.argmin(1)
        other = scores[:, 1:].argmin(1) + 1
        pred = lat[np.arange(K), best]
        return {
            "matched": np.mean(best == 0),
            "with_truth": result(pred),
            "heldout": result(lat[np.arange(K), other]),
            "scrambled": result(rng.permutation(pred)),
        }

    injection = run(truth + rng.normal(0, 0.2, size=truth.shape))
    random = run(
        daily[
            rng.choice(
                np.setdiff1d(np.flatnonzero(np.isfinite(daily).all(axis=1)), idx), K
            )
        ]
    )
    assert (
        injection["matched"] > 0.95
        and abs(injection["scrambled"]["corr"]) < 0.08
        and abs(random["with_truth"]["corr"]) < 0.08
    )
    return {"n": K, "candidates": M, "injection": injection, "random": random}


def main():
    a = np.load(D / "Feb25.npz")
    S = a["temp"].astype(float)
    coords = a["coords"]
    rank = np.loadtxt(D / "DTWscore_fromFeb25.csv", delimiter=",", skiprows=1)
    assert np.array_equal(np.sort(rank[:, 0]), np.arange(1, 50001))
    base = rank[np.argsort(rank[:, 0]), 1]
    _, (t, y), (td, yd) = records()
    bound = np.hypot(S[:, 0] - yd[0], S[:, -1] - yd[-1])
    daily = S[:, ::2]
    valid = np.isfinite(daily).all(1)
    dist = distance(*coords[:, 2:].T)

    def summary(sc):
        idx = np.argsort(sc)
        top = idx[:5]
        g = np.isfinite(base + sc)
        r = {
            "top_ids": (top + 1).tolist(),
            "scores": sc[top].tolist(),
            "coords": coords[top].tolist(),
            "distance_km": dist[top].tolist(),
            "T_end": S[top, -1].tolist(),
            "endpoint_error": bound[top].tolist(),
            "n_finite": g.sum(),
            "spearman_vs_posted": spearmanr(base[g], sc[g]).statistic,
        }
        for k in [5, 50, 500, 5000, len(idx)]:
            p = idx[:k]
            r[str(k)] = {
                "within100": int(np.sum(dist[p] < 100)),
                "within250": int(np.sum(dist[p] < 250)),
                "lat_range": [coords[p, 1].min(), coords[p, 1].max()],
                "lon_range": [coords[p, 0].min(), coords[p, 0].max()],
            }
        return r

    qc = controls(daily, coords)
    sc = dtw(daily, yd)
    sc_alt = dtw(daily, np.interp(td, t, y))
    sc_direct = np.sqrt(np.mean((daily[:, t.astype(int)] - y) ** 2, axis=1))
    g = np.isfinite(base + sc)
    report = {
        "controls": qc,
        "n_noon_or_midnight_NaN": np.sum(~np.isfinite(S).all(1)),
        "n_published_inf": np.isinf(base).sum(),
        "n_inf_and_temp_NaN": np.sum(np.isinf(base) & (~np.isfinite(S).all(1))),
        "n_violate_bound": int(np.sum(base + 1e-5 < bound)),
        "n_match_1e_4": int(np.sum(abs(base[g] - sc[g]) < 1e-4)),
        "n_same_complete": g.sum(),
        "n_valid_daily": int(valid.sum()),
        "posted": summary(base),
        "daily": summary(sc),
        "linear": summary(sc_alt),
        "direct": summary(sc_direct),
    }
    write("drifters.json", report)


if __name__ == "__main__":
    main()
