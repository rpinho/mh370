"""Independent pointwise validation of synthetic Argo isotope inversion."""

import numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI

from audit import D, kinv, read, write


def invert(z, a, b):
    # a is meridional profiles, b the true latitude used ONLY for oracle estimator
    lat = np.linspace(-42, -20, 89)
    diff = a - z[:, None]
    w = np.exp(-0.5 * (diff / 0.1) ** 2)
    blind = np.nansum(w * lat, axis=1) / np.nansum(w, axis=1)
    oracle = []
    multi = []
    noroot = []
    for y, truth in zip(diff, b):
        v = np.isfinite(y)
        x = lat[v]
        f = y[v]
        assert len(f) >= 3
        k = np.flatnonzero(np.signbit(f[:-1]) != np.signbit(f[1:]))
        roots = x[k] - f[k] * np.diff(x)[k] / np.diff(f)[k]
        multi.append(len(roots) > 1)
        noroot.append(len(roots) == 0)
        oracle.append(
            roots[np.argmin(abs(roots - truth))] if len(k) else x[np.argmin(abs(f))]
        )
    return {
        "oracle": np.mean(oracle - b),
        "blind": np.mean(blind - b),
        "multi": np.mean(multi),
        "noroot": np.mean(noroot),
    }


def run():
    ar, s, g = [
        dict(np.load(next(D.glob(k + "*.npz")))) for k in ("argo_", "oisst_", "giss_")
    ]
    y, x = ar["lat"], ar["lon"]
    points = np.c_[y, x]
    t = np.empty(len(y))
    grad = np.empty(len(y))
    pro = np.empty((len(y), 89))
    grid = np.linspace(-42, -20, 89)
    gx, gy = np.broadcast_arrays(x[:, None], grid)
    gg = RGI((g["lat"], g["lon"]), g["d18o_sw"].astype(float))
    gw = gg(points)
    gwp = gg((gy, gx))
    for d, S in zip(s["dates"], s["sst"].astype(float)):
        idx = ar["date"] == d
        R = RGI((s["lat"], s["lon"]), S)
        t[idx] = R(points[idx])
        dy, dx = np.gradient(S)
        dy[[0, -1], :] = np.nan
        dx[:, [0, -1]] = np.nan
        grad[idx] = RGI((s["lat"], s["lon"]), np.hypot(dy, dx))(points[idx])
        pro[idx] = R((gy[idx], gx[idx]))
    assert set(ar["date"]) <= set(s["dates"])
    p = ar["psal_shallow"]
    io = 0.16 * p - 5.31
    temp = ar["temp_shallow"]
    good = np.isfinite(t + temp + io + gw + grad)
    profile = kinv(pro[good], gwp[good])
    out = {
        "n": int(good.sum()),
        "SST_bias": np.nanmean(temp - t),
        "water_bias": np.mean((io - gw)[good]),
    }
    for name, T, W in [
        ("both", temp, io),
        ("sst", temp, gw),
        ("water", t, io),
        ("same", t, gw),
    ]:
        out[name] = invert(kinv(T[good], W[good]), profile, y[good])
    r = read("argo_seal_sst_unblind.json")["model_c_primary_kn1982_io"]
    for k, col in [("both", "combined"), ("sst", "sst_only"), ("water", "sw_only")]:
        assert abs(out[k]["oracle"] - r["dlat_" + col + "_local"]["est"]) < 1e-6
    assert abs(out["both"]["blind"] - r["dlat_combined_blind"]["est"]) < 1e-6
    write("argocheck.json", out)


if __name__ == "__main__":
    run()
