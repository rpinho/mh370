"""Referee B: independent forward transport from the three fixed origin kernels.
Written from the BRIEF/PLAN specification; inputs are copies under ../inputs.
Usage: python -I transport.py <inputs_dir> <out_dir>
"""
import sys, re, csv, datetime as dt
from pathlib import Path
import numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI
from scipy.stats import qmc, norm
from pyproj import Geod

INP = Path(sys.argv[1]); OUT = Path(sys.argv[2])
GEOD = Geod(ellps="WGS84")
A_WGS, E2 = 6378137.0, 0.00669437999014
T0, T1 = 20.0 / 60.0, 364.0          # hours after 2014-03-08T00:00Z: 00:20 on 8 Mar to 04:00 on 23 Mar
assert dt.datetime(2014, 3, 23, 4) - dt.datetime(2014, 3, 8) == dt.timedelta(hours=364)

CENTERS = [(92.8, -35.6, 0.65, 28.0), (92.6, -34.7, 0.20, 30.0), (91.8, -35.3, 0.15, 30.0)]
SEEDS = (121500, 121510)
LEEWAY = (0.0, 0.012, 0.03)
N = 512


# ---------- fields (all return m/s east, north at (t_hours, lat, lon)) ----------
def hycom():
    f = np.load(INP / "velocity.npz")
    uv = f["uv"].astype(float) / 1000.0           # stored mm/s (2, t, y, x)
    assert np.abs(uv).max() < 5
    return RGI((f["t"], f["y"], f["x"]), np.moveaxis(uv, 0, -1), bounds_error=False, fill_value=np.nan)


def bran(year):
    comps = []
    for v in "uv":
        raw = (INP / f"{year}_{v}.dods").read_bytes()
        head, body = raw.split(b"Data:\n", 1)
        assert b"Int16" in head
        off = 0

        def take(n, dtype):
            nonlocal off
            cnt = np.frombuffer(body, ">i4", 2, off)
            assert (cnt == n).all()
            a = np.frombuffer(body, dtype, n, off + 8)
            off += 8 + a.nbytes
            return a
        val = take(18 * 101 * 141, ">i4").reshape(18, 101, 141)   # XDR promotes int16 to 4 bytes
        t, z, y, x = (take(n, ">f8") for n in (18, 1, 101, 141))
        assert off == len(body) and val.min() > -32768
        comps.append(val * 3.051851e-4)
    th = (t - (dt.date(2014, 3, 8) - dt.date(1979, 1, 1)).days) * 24.0
    assert th[0] == -12 and th[-1] == 396 and abs(z[0] - 2.5) < 1e-6
    return RGI((th, y, x), np.stack(comps, -1), bounds_error=False, fill_value=np.nan)


def noaa():
    with np.load(INP / "noaa.npz") as v:
        t = v["time"][:].astype(float) / 3600.0 - dt.datetime(2014, 3, 8, tzinfo=dt.timezone.utc).timestamp() / 3600.0
        y = v["latitude"][:].astype(float); x = v["longitude"][:].astype(float)
        uv = np.stack([v["currents_U"][:].astype(float), v["currents_V"][:].astype(float)], -1)
    assert np.isfinite(uv).all()
    return RGI((t, y, x), uv, bounds_error=False, fill_value=np.nan)


def wind(tag):
    comps = []
    for v in ("uwnd", "vwnd"):
        s = (INP / f"{v}{tag}.txt").read_text()
        ax = {k: np.array(a.split(","), float) for k, a in re.findall(r"\.(time|lat|lon)\[\d+\]\n([^\n]+)", s)}
        arr = np.full((len(ax["time"]), len(ax["lat"]), len(ax["lon"])), np.nan)
        for i, j, line in re.findall(r"^\[(\d+)\](?:\[0\])?\[(\d+)\], (.+)$", s, re.M):
            arr[int(i), int(j)] = np.array(line.split(","), float)
        assert np.isfinite(arr).all() and np.abs(arr).max() < 40
        comps.append(arr)
    # hours since 1800-01-01 -> hours since 2014-03-08
    th = ax["time"] - (dt.datetime(2014, 3, 8) - dt.datetime(1800, 1, 1)).total_seconds() / 3600.0
    assert th[0] == 0 and th[-1] == 384
    o = np.argsort(ax["lat"])
    return RGI((th, ax["lat"][o], ax["lon"]), np.stack(comps, -1)[:, o], bounds_error=False, fill_value=np.nan)


# ---------- integrator ----------
def rate(cur, wnd, t, p, lee):
    q = np.column_stack((np.full(len(p), t), p[:, 1], p[:, 0]))
    vel = cur(q) + lee[:, None] * wnd(q)                      # downwind leeway fraction of 10 m wind
    lat = np.radians(p[:, 1]); w = 1.0 - E2 * np.sin(lat) ** 2
    rn = A_WGS / np.sqrt(w); rm = A_WGS * (1 - E2) / w ** 1.5   # WGS84 prime-vertical / meridional radii
    return np.degrees(np.column_stack((vel[:, 0] / (rn * np.cos(lat)), vel[:, 1] / rm))) * 3600.0


def integrate(cur, wnd, p0, lee, h=1.0):
    n = int(round((T1 - T0) / h)); ts = T0 + (T1 - T0) * np.arange(n + 1) / n
    p = p0.copy()
    for a, b in zip(ts[:-1], ts[1:]):
        d = b - a
        k1 = rate(cur, wnd, a, p, lee)
        k2 = rate(cur, wnd, a + d / 2, p + k1 * d / 2, lee)
        k3 = rate(cur, wnd, a + d / 2, p + k2 * d / 2, lee)
        k4 = rate(cur, wnd, b, p + k3 * d, lee)
        p = p + (k1 + 2 * k2 + 2 * k3 + k4) * d / 6
    return p


def starts():
    """(center, scramble, i) -> lon, lat.  2-D scrambled Sobol -> normal -> geodesic offset."""
    out = np.zeros((3, 2, N, 2))
    for c, (lon, lat, _, sig) in enumerate(CENTERS):
        for s, base in enumerate(SEEDS):
            u = qmc.Sobol(d=2, scramble=True, seed=base + c).random(N)
            z = norm.ppf(u) * sig * 1000.0                      # east, north metres
            az = np.degrees(np.arctan2(z[:, 0], z[:, 1])); r = np.hypot(z[:, 0], z[:, 1])
            lo, la, _ = GEOD.fwd(np.full(N, lon), np.full(N, lat), az, r)
            out[c, s] = np.column_stack((lo, la))
    return out


def main():
    cur = {"HYCOM": hycom(), "BRAN2020": bran(2020), "BRAN2023": bran(2023), "NOAA": noaa()}
    wnd = {"R1": wind(""), "R2": wind("2")}
    st = starts()
    np.save(OUT / "starts.npy", st)
    p0 = np.tile(st.reshape(-1, 2), (3, 1))                    # leeway-major ordering
    lee = np.repeat(LEEWAY, 3 * 2 * N)
    log = []
    ends = {}
    for ck, c in cur.items():
        for wk, w in wnd.items():
            e = integrate(c, w, p0, lee)
            bad = ~np.isfinite(e).all(1)
            # half-hour repeat on a sample (every 16th trajectory)
            idx = np.arange(0, len(p0), 16)
            e2 = integrate(c, w, p0[idx], lee[idx], h=0.5)
            ok = np.isfinite(e[idx]).all(1) & np.isfinite(e2).all(1)
            dd = GEOD.inv(e[idx][ok, 0], e[idx][ok, 1], e2[ok, 0], e2[ok, 1])[2]
            ends[f"{ck}_{wk}"] = e.reshape(3, 3, 2, N, 2)       # leeway, center, scramble, i, lonlat
            log.append(dict(current=ck, wind=wk, n=len(p0), domain_fail=int(bad.sum()),
                            halfhour_n=int(ok.sum()), halfhour_max_m=float(dd.max()), halfhour_median_m=float(np.median(dd))))
            print(log[-1], flush=True)
    np.savez_compressed(OUT / "endpoints.npz", **ends)
    with open(OUT / "transport_log.csv", "w") as f:
        wr = csv.DictWriter(f, log[0].keys()); wr.writeheader(); wr.writerows(log)

    # control check against the 12 Dec study's published endpoints (zero and nonzero leeway, single points)
    ref = list(csv.DictReader(open(INP / "prior_comparison.csv")))
    pts = {r["name"]: (float(r["lon"]), float(r["lat"])) for r in csv.DictReader(open(INP / "prior_points.csv"))}
    rows = []
    for ck in ("HYCOM", "BRAN2020", "BRAN2023"):
        for wk in ("R1", "R2"):
            sel = [r for r in ref if r["model"] == ck and r["wind"] == wk]
            if not sel:
                continue
            p = np.array([pts[r["site"]] for r in sel]); l = np.array([float(r["windage"]) for r in sel])
            e = integrate(cur[ck], wnd[wk], p, l)
            d = np.asarray(GEOD.inv(e[:, 0], e[:, 1], [float(r["lon"]) for r in sel], [float(r["lat"]) for r in sel])[2])
            z = l == 0
            rows.append(dict(current=ck, wind=wk, n=len(sel), max_m=float(np.nanmax(d)), n_zero=int(z.sum()), max_zero_m=float(np.nanmax(d[z]))))
            print("control", rows[-1], flush=True)
    with open(OUT / "control_check.csv", "w") as f:
        wr = csv.DictWriter(f, rows[0].keys()); wr.writeheader(); wr.writerows(rows)


if __name__ == "__main__":
    main()
