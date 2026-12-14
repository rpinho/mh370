"""Private sensitivity checks, not a geolocation posterior. Run in this directory."""

import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from scipy.special import softmax

D = Path("data")


def read(name):
    return json.loads((D / name).read_text())


def write(path, v):
    def rounded(o):
        if isinstance(o, dict):
            return {k: rounded(v) for k, v in o.items()}
        if isinstance(o, (tuple, list)):
            return [rounded(x) for x in o]
        if isinstance(o, (float, np.floating)):
            return round(float(o), 8)
        if isinstance(o, np.integer):
            return int(o)
        return o

    Path(path).write_text(json.dumps(rounded(v), indent=2, allow_nan=False) + "\n")


def tables():
    root = ET.fromstring(
        zipfile.ZipFile(D / "Lepas supplemental Commons.docx").read("word/document.xml")
    )

    def text(c):
        return "".join(e.text or "" for e in c.findall(".//{*}t")).strip()

    def tab(n):
        return [
            [text(c) for c in r.findall("./{*}tc")]
            for r in root.findall(".//{*}tbl")[n - 1].findall("./{*}tr")
        ]

    return tab


def records():
    raw = np.array([r[2:5] for r in tables()(7)[3:-1]], float)
    assert len(raw) == 77 and np.all(np.diff(raw[:, 0]) > 0)

    def data(name):
        x = np.genfromtxt(D / name, delimiter=",", skip_header=1, usecols=(3, 2))
        return x[np.isfinite(x).all(axis=1)].T

    return raw.T, data("Isotope_day2.csv"), data("Isotope_day_interpolate.csv")


def aq(c, w):
    return 19.0 - 4.63 * (c - (w - 0.27))


def kn(c, w):
    return 22.14 - 4.37 * (c - w) + 0.07 * (c - w) ** 2


def kinv(t, w):
    return w + (4.37 - np.sqrt(4.37**2 - 0.28 * (22.14 - t))) / 0.14


def cov(t, ind=0.6, eddy=1.05, common=1.0, tau=55):
    return (
        ind**2 * np.eye(len(t))
        + eddy**2 * np.exp(-np.abs(t[:, None] - t) / tau)
        + common**2
    )


def white(x, C):
    return x @ np.linalg.inv(np.linalg.cholesky(C)).T


def weights(pred, y, C):
    return np.exp(-0.5 * (white(pred - y, C) ** 2).sum(axis=-1))


L = np.arange(-40, -24.99, 0.5)


def summary(w):
    p = w / w.sum()
    return {
        "mean": p @ L,
        "sd": np.sqrt(p @ (L - p @ L) ** 2),
        "mode": L[p.argmax()],
        "south36": p[L < -36].sum(),
        "north30": p[L > -30].sum(),
        "bits": p @ np.log2(np.maximum(p * 31, 1e-300)),
        "max_min": p.max() / p.min() if p.min() > 0 else None,
        "ratio35_31": p[L == -35][0] / p[L == -31][0] if p[L == -31][0] else None,
        "p": p.tolist(),
    }


def pseudo(T, W, ext):
    # independent closed form of source growth increments, valid while length <39.9 mm
    age, err, n, obs = (450, 30, 28, 0.14) if ext else (154, 25, 20, 0.12)
    u = np.linspace(0.02, 0.98, n)
    knots, temps = (
        ([0, 0.35, 0.78, 1], [24, 18, 26.2, 25]) if ext else ([0, 1], [27, 24.5])
    )
    k = np.searchsorted(knots, u) - 1
    f = (u - np.array(knots)[k]) / np.diff(knots)[k]
    sst = np.array(temps)[k] + np.diff(temps)[k] * (1 - np.cos(np.pi * f)) / 2
    y = kinv(sst, 0.45)
    sigma = np.sqrt(0.15**2 + (0.6**2 + 0.3**2) / 4.37**2)
    C = cov(u * age, obs, 1.05 / 4.37, sigma)
    offsets = np.arange(-30, 31, 15)
    calc = kinv(T - 0.2, W).astype("f4")
    score = 0
    for off, pr in zip(offsets, softmax(-0.5 * (offsets / err) ** 2)):
        start = 10 * round((508 - age + off) / 10)
        for q in [1, 1.4, 1.8, 2.2]:
            a = 0.11 / 42 * q ** ((T[..., start:-1] - 0.2 - 22) / 10)
            growth = 1.0 - np.cumprod(1 - a, axis=-1)
            assert growth.max() < 0.95
            g = np.pad(growth / growth[..., [-1]], ((0, 0), (0, 0), (1, 0))).reshape(
                6200, -1
            )
            c = calc[..., start:].reshape(6200, -1)
            grid = np.linspace(0, 1, 65)
            pred = np.stack(
                [
                    np.interp(u, grid, np.interp(grid, x, r).astype("f4"))
                    for x, r in zip(g, c)
                ]
            ).reshape(31, 200, n)
            score += pr * weights(pred, y, C).mean(1) / 4
    return summary(score)


def at(T, t):
    t = np.asarray(t)
    assert (t >= 0).all() and (t <= 508).all()
    i = np.minimum(t.astype(int), 507)
    return T[..., i] + (T[..., i + 1] - T[..., i]) * (t - i)


def assess(T, W):
    (x, c, _bb), (t, y), (td, yd) = records()
    ages = np.exp((-0.58 + 1.16 * x + 5.333) / 6.7041)
    tab1 = np.array([[r[4], r[1]] for r in tables()(1) if r[0].isdigit()], float)
    assert len(tab1) == 45
    out = {
        "n_s7": len(x),
        "n_day": len(t),
        "n_interp": len(td),
        "n_after57": int((t > 57).sum()),
        "s9_refit": np.polyfit(*tab1.T, 1).tolist(),
        "s9_10_d": ages[-1],
        "mm_needed_154": (6.7041 * np.log(154) - 5.333 + 0.58) / 1.16,
        "max_interp_difference": abs(np.interp(td, t, y) - yd).max(),
        "min_day": y.min(),
        "last_day": y[-1],
        "min_day_at": t[y.argmin()],
        "aq_min": aq(c, 0.4).min(),
        "aq_end": aq(c[-1], 0.4),
        "kn_code_end": kn(c[-1], 0.4),
        "rms_cosine_at_days": np.sqrt(
            np.mean((y - (27 - 1.25 * (1 - np.cos(np.pi * t / 154)))) ** 2)
        ),
    }
    scores = {}

    def fit(label, a, t, y, water=False, shift=0, common=1.0, eddy=1.05):
        times = 508 - a + t
        pred = at(T, times) + shift
        if water:
            pred = pred + 4.63 * (0.4 - at(W, times))
        wt = weights(pred, y, cov(t, common=common, eddy=eddy))
        scores[label] = {
            **summary(wt.mean(1)),
            "path_ESS": wt.sum() ** 2 / (wt**2).sum(),
        }

    for a in [47, 115, 154, 193]:
        fit(f"USF_{a}", a, t * a / 154, y)
        fit(f"S7_scaled_{a}", a, ages / ages[-1] * a, aq(c, 0.4), True)
    fit("S7_literal", ages[-1], ages, aq(c, 0.4), True)
    fit("USF_154_GISS", 154, t, y, True)
    fit("USF_154_GISS_minus_skin", 154, t, y, True, -0.2)
    fit("USF_154_more_error", 154, t, y, common=1.5, eddy=2.0)
    fit("USF_154_no_common", 154, t, y, common=0)
    fit("USF_154_kn_code", 154, t, kn((19 - y) / 4.63 + 0.13, 0.4))
    fit("USF_154_cosine", 154, t, 27 - 1.25 * (1 - np.cos(np.pi * t / 154)))
    fit("USF_154_interpolated", 154, td, yd)
    fit("USF_154_first57", 154, t[t <= 57], y[t <= 57])
    fit("USF_154_tail", 154, t[t > 57], y[t > 57])
    scores["no_data"] = summary(np.ones(len(L)))
    return {"record": out, "sensitivities": scores}


def controls(T, seed):
    # Leave out entire members, 50 per latitude. Invert each held-out sample in a 150-member bank.
    rng = np.random.default_rng(seed)
    _, (t, _y), _ = records()

    def run(field):
        C = cov(t)
        a = white(field, C)
        ind = np.stack([rng.permutation(200) for _ in L])
        a = np.take_along_axis(a, ind[..., None], 1)
        bank = a[:, :150].reshape(-1, len(t))
        z = a[:, 150:].reshape(-1, len(t))
        z = z + rng.normal(size=z.shape)
        dist = (z * z).sum(1)[:, None] + (bank * bank).sum(1) - 2 * z @ bank.T
        p = softmax(-dist / 2, axis=1).reshape(len(z), 31, 150).sum(2)
        true = np.repeat(L, 50)
        pred = p @ L

        def metrics(lbl):
            return {
                "corr": np.corrcoef(pred, lbl)[0, 1],
                "mae": np.abs(pred - lbl).mean(),
                "accuracy": (L[p.argmax(1)] == lbl).mean(),
                "within_1": (abs(pred - lbl) <= 1).mean(),
                "bits": np.log2(
                    31 * p[np.arange(len(p)), np.searchsorted(L, lbl)]
                ).mean(),
            }

        null = metrics(rng.permutation(true))
        truth = metrics(true)
        assert abs(null["corr"]) < 0.1
        return {
            "n": len(z),
            "truth": truth,
            "scrambled": null,
            "baseline_mae": np.abs(true + 32.5).mean(),
        }

    A = run(at(T, 354 + t))
    B = run(at(T, 354 + t) + 2 * (L[:, None, None] + 32.5))
    assert B["truth"]["corr"] > 0.96 and B["truth"]["mae"] < 0.9
    return {"heldout": A, "strong_injection": B}


def ordered(T, cold=19.0):
    """Maximal Eq. 21 thermal score over ordered triplets; no endpoint factor."""
    pre = np.maximum.accumulate(T, axis=-1) - 23
    post = np.maximum.accumulate(T[..., ::-1], axis=-1)[..., ::-1] - 24
    mid = cold - T
    ok = (pre >= 0) & (mid >= 0) & (post >= 0)
    return np.max(
        np.where(
            ok, (np.minimum(pre, 1) + np.minimum(post, 1) + np.minimum(mid, 1)) / 3, 0.0
        ),
        axis=-1,
    )


def extra(T):
    from scipy.stats import t

    r = read("barnacle_sst_unblind.json")["targets"][
        "Extended_ATSB_DeDeckker_24_18_25"
    ]["C"]
    shift = read("argo_seal_sst_unblind.json")["model_c_primary_kn1982_io"][
        "dlat_combined_local"
    ]["est"]
    s = np.hypot(r["sd_lat"], shift)
    o = {
        "t3_scale": s,
        "t3_untruncated_sd": s * np.sqrt(3),
        "grid_t3": summary(t.pdf(L, 3, r["mean_lat"], s)),
    }
    for a in (508, 450, 193, 154):
        for cold in (19.0, 21.0):
            w = ordered(T[..., 508 - a :], cold)
            o[f"ordered_{a}_{int(cold)}"] = {
                "passing": int((w > 0).sum()),
                "summary": summary(w.mean(1)) if w.sum() else None,
            }
    return o


def main():
    a = dict(np.load(D / "ensemble_lagrangian.npz"))
    assert np.array_equal(a["lats_arc"], L)
    T = a["sst"].astype(float)
    W = a["d18o_sw"].astype(float)
    import concurrent.futures

    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        ctrl = list(pool.map(lambda s: controls(T, s), [1850, 2823, 8783]))
        write("controls.json", ctrl)
        result = assess(T, W)
        result["extra"] = extra(T)
        result["replay"] = dict(
            zip(
                ["extended", "cosine"],
                pool.map(lambda b: pseudo(T, W, b), [True, False]),
            )
        )
    write("result.json", result)


if __name__ == "__main__":
    main()
