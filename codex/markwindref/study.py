"""Independent scoring of replayed trajectories plus selection and dependence tests."""

import csv
import hashlib
from pathlib import Path

import numpy as np
from scipy.special import logsumexp, softmax

from export import export, summarize
from model.catalog import CLASS_ORDER, WINDAGE_CLASSES
from model.model_a_gdp import ModelAGDP
from probe import b, get, items, lat, read, ref
from simulate import SEEDS

classes = np.array([CLASS_ORDER.index(t.class_id) for t in items])


def pool(seeds, i):
    # The propagated step-0 total was unity prior to conditioning.
    counts = 0
    for s in seeds:
        d = read(s, i)
        assert np.allclose(d[:, 10:, b.wio_mask].sum((1, 2)), 1)
        x = d / d[:, 0].sum(1)[:, None, None] * 1000
        assert np.max(abs(np.rint(x) - x)) < 1e-8
        counts = counts + np.rint(x)
    mass = counts[:, 10:, b.wio_mask].sum((1, 2))
    return counts / mass[:, None, None], mass / (1000 * len(seeds))


def spatial(grid, y, x, sigma):
    dy = grid.cell_lat - y
    dx = (grid.cell_lon - x) * np.cos(np.deg2rad(y))
    res = np.exp(-(dy * dy + dx * dx) / (2 * sigma**2))
    return res / (res.sum() + 1e-12)


def time_weights(days, nt, wait=60, strict=False):
    dt = days - 30 * np.arange(nt)
    if strict:
        ok = (dt >= 0) & (dt <= 180)
    else:
        ok = (dt > -30) & (dt < 210)
    ok[0] = False
    z = ok * np.exp(-np.maximum(0, dt) / wait)
    return z / z.sum()


def scores(cubes, grid, wait=60, sigma=2.5, strict=False, floor=1e-6):
    out = []
    for i, t in zip(classes, items):
        k = spatial(grid, t.lat, t.lon, sigma)
        w = time_weights(t.days_since_crash, cubes[i].shape[1], wait, strict)
        out.append(
            np.log(np.einsum("abc,c,b->a", cubes[i], k, w, optimize=True) + floor)
        )
    return np.array(out)


def check(ll, key):
    model = ref[key]
    assert abs(logsumexp(ll.sum(0)) - np.log(21) - model["ln_Z0"]) < 5.01e-5
    for c, name in enumerate(CLASS_ORDER):
        assert (
            max(
                abs(
                    softmax(ll[classes == c].sum(0))
                    - model["classes"][name]["posterior"]
                )
            )
            < 5.01e-7
        )
    p = softmax(ll.sum(0))
    err = max(abs(p - model["combined_posterior"]))
    assert err < 5.01e-7
    return err


def summary(p):
    return [
        p @ lat,
        np.sqrt(p @ (lat - p @ lat) ** 2),
        lat[p.argmax()],
        p[:6].sum(),
        p[0],
    ]


def writecsv(name, data):
    with open(name + ".csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerows(data)


def main():
    assert (
        hashlib.sha256(
            Path("raw/windage_backtrack_unblind.json").read_bytes()
        ).hexdigest()
        == "15a915db3b03e2a6f797adf1c69eb2000edae197a6bfbf5262a3e44039f4793d"
    )
    assert all(
        all(getattr(t, k) == v for k, v in r.items())
        for t, r in zip(items, ref["items"], strict=True)
    )
    assert (
        list(lat) == ref["lat_grid"]
        and len(items) == 12
        and list(classes[:3]) == [0, 0, 1]
        and list(classes).count(0) == 2
    )
    g = ModelAGDP("raw/gdp_tracks_io_2005_2024.npz")
    llA = scores(
        [
            g.propagate_densities(WINDAGE_CLASSES[c].gdp_undrogued_weight)
            for c in CLASS_ORDER
        ],
        g.grid,
    )
    ll = get(42)
    print(
        "source max node err A B:",
        check(llA, "model_a_preregistered"),
        check(ll, "model_b_preregistered"),
    )
    export(ll)
    profiles = {"A_raw": softmax(llA.sum(0)), **summarize(ll)}
    for s in SEEDS:
        l = get(s)
        profiles[f"B_seed_{s}"] = softmax(l.sum(0))
        np.testing.assert_allclose(
            l, scores([read(s, i) for i in range(3)], b.grid), rtol=1e-12
        )
    for t, x in zip(items, llA):
        profiles["A_" + t.item_id] = softmax(x)
    for k, p in zip(("B_no_C1", "B_no_C2", "B_no_C3"), range(3)):
        profiles[k] = softmax(ll[classes != p].sum(0))
    for t, r, x in zip(items, ref["loo_jackknife_model_b"], ll):
        pp = softmax(ll.sum(0) - x)
        assert (
            t.item_id == r["dropped_item"]
            and abs(pp @ lat - r["combined_mean_lat"]) < 5.01e-5
        )
        profiles["B_no_" + t.item_id] = pp
    for label, seeds in [("B", (42,)), ("B_pool", SEEDS)]:
        cubes, mass = zip(*(pool(seeds, i) for i in range(3)))
        x = scores(cubes, b.grid)
        if label == "B":
            np.testing.assert_allclose(x, ll, atol=1e-10)
        for name, p in summarize(x).items():
            profiles[label + name[1:]] = p
        for name, kwargs in {
            "strict_time": {"strict": True},
            "wait30": {"wait": 30},
            "wait120": {"wait": 120},
            "sigma1.5": {"sigma": 1.5},
            "sigma4": {"sigma": 4},
            "floor1e-7": {"floor": 1e-7},
            "floor1e-5": {"floor": 1e-5},
        }.items():
            p = softmax(scores(cubes, b.grid, **kwargs).sum(0))
            if label == "B" and name.startswith("wait"):
                assert (
                    abs(
                        p @ lat
                        - ref["sensitivity_wait_prior"]["wait_" + name[4:] + "d"][
                            "combined_mean_lat"
                        ]
                    )
                    < 5.01e-5
                )
            profiles[label + "_" + name] = p
        profiles[label + "_class_mean_log"] = softmax(
            sum(x[classes == i].mean(0) for i in range(3))
        )
        profiles[label + "_source_confirmed_tags"] = softmax(
            x[[t.status == "Confirmed" for t in items]].sum(0)
        )
        # Counterfactual occupancy, not an alternative validated observation law.
        un = [c * m[:, None, None] for c, m in zip(cubes, mass)]
        profiles[label + "_unconditioned"] = softmax(scores(un, b.grid).sum(0))
        profiles[label + "_unconditioned_matched_floor"] = softmax(
            (x + np.log(np.array(mass)[classes])).sum(0)
        )
        writecsv(
            label + "_inputs",
            [
                ["lat", "wio1", "wio2", "wio3", *[t.item_id for t in items]],
                *zip(lat, *mass, *x),
            ],
        )
    z = (lat + 32.4062) / 4.6524
    profiles["Gaussian"] = softmax(-z * z / 2)
    profiles["Student3"] = softmax(-2 * np.log1p(z * z / 3))
    dist = lambda p, q: abs(p - q).sum() / 2
    header = [
        "model",
        "mean_lat",
        "sd_lat",
        "mode_lat",
        "mass_35_to_40S",
        "mass_40S",
        "TV_to_B",
        "TV_to_B_pool",
    ]
    rows = [
        [k, *summary(p), dist(p, profiles["B"]), dist(p, profiles["B_pool"])]
        for k, p in profiles.items()
    ]
    writecsv("sensitivity", [header, *rows])
    writecsv("profiles", [["lat", *profiles], *zip(lat, *profiles.values())])
    # Boundary and off-grid times must pass their respective strictness checks.
    for day in range(300, 931):
        dt = day - 30 * np.arange(32)
        good = time_weights(day, 32, strict=True)
        assert good.sum() > 0.999999 and not good[(dt < 0) | (dt > 180)].any()
        assert np.array_equal(good > 0, (dt >= 0) & (dt <= 180))
    w = np.array([time_weights(t.days_since_crash, 32) for t in items])
    dt = np.array([t.days_since_crash for t in items])[:, None] - 30 * np.arange(32)
    future = (w * (dt < 0)).sum(1)
    assert np.all((future > 0.29) & (future < 0.40))
    assert np.allclose(profiles["B_no_C1"], softmax(ll[classes != 0].sum(0)))
    writecsv(
        "time_check",
        [
            ["id", "days", "future_days", "future_mass", "older_than_180_mass"],
            *zip(
                [t.item_id for t in items],
                dt[:, 0],
                (-dt[:, 0]) % 30,
                future,
                (w * (dt > 180)).sum(1),
            ),
        ],
    )
    print("future mass", np.round(future, 4))


if __name__ == "__main__":
    main()
