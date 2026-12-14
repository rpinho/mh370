from pathlib import Path
from datetime import datetime
import re, xml.etree.ElementTree as ET
import numpy as np
from pyproj import Geod, Proj
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union

G = Geod(ellps="WGS84")
nm = 1852.0
files = sorted(Path("input").glob("*Phase*.kml")) + list(
    Path("input").glob("tracking*kml")
)


def track(f):
    root = ET.parse(f)
    data = []
    for p in root.findall(".//{*}Placemark"):
        xy = p.findtext("{*}Point/{*}coordinates")
        if xy is None:
            continue
        name = p.findtext("{*}name")
        t = datetime.fromisoformat(name[:17])
        when = p.findtext("{*}TimeStamp/{*}when")
        if when:
            assert datetime.fromisoformat(when) == t
        sp = re.search(r"([0-9.]+)kts", name)
        data.append((t, *map(float, xy.split(",")[:2]), float(sp[1]) if sp else np.nan))
    lines = [
        list(map(float, xy.split(",")[:2]))
        for xy in root.findtext(".//{*}LineString/{*}coordinates").split()
    ]
    t, x, y, s = map(np.array, zip(*data))
    assert np.array_equal(lines, np.c_[x, y])
    dt = np.array([d.total_seconds() / 3600 for d in np.diff(t)])
    assert np.all(dt > 0)
    az, _, m = G.inv(x[:-1], y[:-1], x[1:], y[1:])
    return t, x, y, s, dt, az % 360, m / nm / dt


def xyproj(x, y, project):
    return np.array(project(x, y), dtype=float).T / nm


def segment(start, end, length, project, step=0.075):
    n = int(length / step)
    path = [start] + (G.npts(*start, *end, n) if n else []) + [end]
    return LineString(xyproj(*zip(*path), project))


def via_edge(block, project, starts, ends):
    # Minimize WGS84 path length via each edge, using a common edge point.
    points = np.array(block.exterior.coords)
    a, b = points[:-1], points[1:]

    def length(f):
        pos = a + (b - a) * f[:, None]
        x, y = project(*(nm * pos.T), inverse=True)
        return sum(
            G.inv(np.full_like(x, u), np.full_like(y, v), x, y)[2] / nm
            for u, v in (starts, ends)
        )

    lo = np.zeros(len(a))
    hi = lo + 1
    for _ in range(36):
        r = (2 * lo + hi) / 3
        q = (lo + 2 * hi) / 3
        left = length(r) < length(q)
        hi = np.where(left, q, hi)
        lo = np.where(left, lo, r)
    return min(length(lo).min(), length(hi).min())


def controls():
    rng = np.random.default_rng(390843084509)
    # arbitrary point pairs, planted crossings, displaced misses
    for mode in ("pairs", "injected", "displaced"):
        b = Polygon([(-5, -5), (5, -5), (5, 5), (-5, 5)])
        p = rng.uniform(-20, 20, (5000, 2, 2))
        if mode != "pairs":
            p[:, :, 0] = rng.uniform(6, 14, (5000, 2)) * np.array([-1, 1])
            p[:, :, 1] = rng.uniform(-4, 4, (5000, 2)) + (
                10 if mode == "displaced" else 0
            )
        t = np.sort(
            (np.array([[[-5], [5]]]) - p[:, :1, :]) / (p[:, 1:, :] - p[:, :1, :]),
            axis=1,
        )
        ref = np.maximum(0, t[:, 0].max(axis=1)) <= np.minimum(1, t[:, 1].min(axis=1))
        test = np.array([LineString(l).intersects(b) for l in p])
        assert np.array_equal(ref, test)
        if mode != "pairs":
            assert np.all(test == (mode == "injected"))
        print(mode, len(p), "hits", test.sum(), "geometry errors", (ref != test).sum())
    v = rng.uniform(0, 12, (5000, 10))
    x, y, _ = G.fwd(
        np.full(v.shape, 94.0),
        np.full(v.shape, -34.0),
        rng.uniform(0, 360, v.shape),
        v * nm,
    )
    _, _, m = G.inv(np.full(v.shape, 94.0), np.full(v.shape, -34.0), x, y)
    calc = m / nm

    def consistent(label):
        return np.abs(calc - label).max(axis=1) < 0.06

    assert (
        consistent(np.round(v, 1)).all()
        and not consistent(rng.permuted(v, axis=0)).any()
    )
    print(
        "5000 ten-leg speed label controls, accepted intact",
        consistent(np.round(v, 1)).sum(),
        "scrambled 0",
    )
    assert LineString([(-10, 0), (10, 0)]).crosses(b)
    assert not b.covers(Point(5.001, 0))
    project = Proj(proj="aeqd", lat_0=0, lon_0=0, ellps="WGS84")
    u, v = project(0, 10 * nm, inverse=True)
    assert abs(via_edge(b, project, (u, v), (u, v)) - 10) < 1e-6


def main():
    controls()
    grid = np.load("input/master_grid_2x2nm.npz")
    lat = grid["lat_grid"].astype(float)
    lon = grid["lon_grid"].astype(float)
    generic = next(Path("input").glob("*06 - MH*"))
    assert generic.read_bytes().strip() == files[1].read_bytes().strip()
    print("Generic file duplicate of Phase 2 excluding final whitespace")
    tracks = [track(f) for f in files]
    assert [len(r[0]) for r in tracks] == [571, 798, 857, 1048]
    assert len(set(t for tr in tracks for t in tr[0])) == 3274
    assert sorted(t for tr in tracks for t in tr[4] if t > 1) == [2, 6, 9]
    for f, (t, x, y, s, dt, az, v) in zip(files, tracks):
        print("max observed leg speed", round(v.max(), 4))
        print(f, len(t), t[0], t[-1], "unchanged position", np.sum(v == 0))
        valid = (dt == np.median(dt)) & np.isfinite(s[1:]) & np.isfinite(s[:-1])
        for label, kts in [("arrive", s[1:]), ("depart", s[:-1])]:
            err = np.abs(kts - v)[valid]
            if label == "arrive":
                assert err.max() < 0.11
            print(
                label,
                len(err),
                "MAE, max, errors >0.1,>1",
                round(err.mean(), 4),
                round(err.max(), 4),
                sum(err > 0.1),
                sum(err > 1),
            )
    for i, j in [(39, 8), (43, 8), (45, 9)]:
        a, b = 5 * i, 5 * j
        cx, cy = lon[a + 2, b + 2], lat[a + 2, b + 2]
        project = Proj(proj="aeqd", lat_0=cy, lon_0=cx, ellps="WGS84")
        xy = xyproj(
            lon[a - 1 : a + 6, b - 1 : b + 6].ravel(),
            lat[a - 1 : a + 6, b - 1 : b + 6].ravel(),
            project,
        ).reshape(7, 7, 2)
        corners = (xy[:-1, :-1] + xy[1:, :-1] + xy[:-1, 1:] + xy[1:, 1:]) / 4
        cells = [
            Polygon(
                [
                    corners[u, w],
                    corners[u + 1, w],
                    corners[u + 1, w + 1],
                    corners[u, w + 1],
                ]
            )
            for u in range(5)
            for w in range(5)
        ]
        block = unary_union(cells)
        ctr = Point(0, 0)
        frac = grid["oi2526_frac"][a : a + 5, b : b + 5].flatten()
        print(
            "\nBLOCK",
            i,
            j,
            "center",
            cy,
            cx,
            "area sq nm",
            round(block.area, 5),
            "OI2526 mean",
            round(float(frac.mean()), 6),
            "nonzero cells",
            (frac > 0).sum(),
        )
        totals = []
        excursions = []
        slow = []
        slow_center = []
        all_legs = []
        check_integral = 0.0
        observed = 0
        nearest = np.inf
        for f, (t, x, y, s, dt, az, v) in zip(files, tracks):
            xp = xyproj(x, y, project)
            dist = np.linalg.norm(xp, axis=1)
            idx = np.argmin(dist)
            near = []
            for k in range(len(dt)):
                if (
                    min(dist[k : k + 2]) < 200
                    and (dist[k] + dist[k + 1] - 16) / dt[k] < 30
                ):
                    excursions.append(
                        (
                            via_edge(block, project, (x[k], y[k]), (x[k + 1], y[k + 1]))
                            / dt[k],
                            t[k],
                            dt[k],
                        )
                    )
                if dt[k] > np.median(dt):
                    print(
                        "GAP",
                        t[k].isoformat(),
                        dt[k],
                        round(dist[k], 3),
                        round(dist[k + 1], 3),
                        "center nmi. min speed to touch block lower bound",
                        round(
                            sum(block.distance(Point(p)) for p in xp[k : k + 2])
                            / dt[k],
                            2,
                        ),
                    )
                    continue
                if min(dist[k : k + 2]) > max(55, dist[idx] + 20) + v[k] * dt[k]:
                    continue
                line = segment(
                    (x[k], y[k]), (x[k + 1], y[k + 1]), v[k] * dt[k], project
                )
                if v[k] <= 5:
                    slow.append((line.distance(block), t[k], v[k]))
                    slow_center.append((line.distance(ctr), t[k], v[k]))
                if line.distance(ctr) < 9:
                    # Independent dense quadrature in nominal block axes.
                    axes = np.array([xy[5, 3] - xy[1, 3], xy[3, 5] - xy[3, 1]]) / 8
                    sample = np.asarray(G.npts(x[k], y[k], x[k + 1], y[k + 1], 4000))
                    loc = xyproj(*sample.T, project) @ np.linalg.inv(axes)
                    check_integral += (
                        (np.abs(loc).max(axis=1) < 5).mean() * dt[k] * v[k]
                    )
                near.append((line.distance(ctr), line.distance(block), k, line))
            d, _, k0, _ = min(near)
            edge = min(near, key=lambda z: z[1])[1]
            nearest = min(nearest, edge)
            print(
                f.stem[:22],
                "nearest fix",
                t[idx].isoformat(),
                round(dist[idx], 4),
                "nearest valid leg",
                t[k0].isoformat(),
                round(d, 4),
                "nearest edge",
                round(edge, 4),
            )
            assert abs(G.inv(cx, cy, x[idx], y[idx])[2] / nm - dist[idx]) < 1e-7
            for center, gap, k, line in near:
                if gap > 3:
                    continue
                inside = line.intersection(block).length
                if inside > 0:
                    fine = segment(
                        (x[k], y[k]), (x[k + 1], y[k + 1]), v[k] * dt[k], project, 0.01
                    )
                    assert abs(inside - fine.intersection(block).length) < 1e-5
                    totals.append(
                        (
                            inside,
                            inside / max(line.length, 1e-12) * dt[k],
                            v[k],
                            k,
                            line,
                            s[k],
                            s[k + 1],
                            t[k],
                        )
                    )
                    all_legs.append((k, t[k]))
                print(
                    t[k].strftime("%Y%m%d %H%M"),
                    "dcenter,dedge,in_nm,kt,az,labels(start,end)",
                    *(
                        round(float(q), 3)
                        for q in [center, gap, inside, v[k], az[k], s[k], s[k + 1]]
                    ),
                    "fix inside",
                    block.covers(Point(xp[k])),
                )
            for k in np.where(dist <= 10)[0]:
                if block.covers(Point(xp[k])):
                    observed += 1
                    print("inside fix", t[k], x[k], y[k], s[k])
        assert observed == {39: 6, 43: 0, 45: 0}[i]
        assert abs(nearest - {39: 0, 43: 2.3564, 45: 1.6738}[i]) < 1e-4
        print(
            "counts observed",
            observed,
            "direct quadrature centered affine estimate nmi",
            round(check_integral, 4),
        )
        assert abs(check_integral - sum(r[0] for r in totals)) < 0.1
        print("nearest <=5 kt center nmi, start, knots", min(slow_center))
        print("nearest <=5 kt edge nmi, start, knots", min(slow))
        for speed, t0, gap in sorted(excursions):
            if gap > 1 or (not totals and speed < 15):
                print(
                    "shortest excursion via edge, kt, start, hours",
                    round(speed, 4),
                    t0,
                    gap,
                )
        if not totals:
            assert not any(r[0] < 10 for r in excursions)
        if totals:
            print(
                "contiguous groups",
                1 + sum(b[0] != a[0] + 1 for a, b in zip(all_legs, all_legs[1:])),
            )
            for idx in [2, 5, 6]:
                print(
                    "speed <=5 using",
                    {2: "geodesic", 5: "start label", 6: "end label"}[idx],
                    [r[7].isoformat() for r in totals if r[idx] <= 5],
                    "nmi",
                    round(sum(r[0] for r in totals if r[idx] <= 5), 4),
                )
            print(
                "total segments",
                len(totals),
                "nm and hours",
                np.round(np.sum([r[:2] for r in totals], axis=0), 4),
            )
            for threshold in (1, 3, 5, 6, 8, 10, 20):
                selected = [r for r in totals if r[2] <= threshold]
                hits = np.array(
                    [
                        any(cell.intersection(r[4]).length > 1e-7 for r in selected)
                        for cell in cells
                    ]
                )
                print(
                    "kt cutoff",
                    threshold,
                    "nlegs",
                    len(selected),
                    "nm",
                    round(sum(r[0] for r in selected), 4),
                    "hours",
                    round(sum(r[1] for r in selected), 4),
                    "hit cells",
                    hits.sum(),
                    "hits with frac>0",
                    (hits & (frac > 0)).sum(),
                )
            assert (i, j) == (39, 8) and len(totals) == 10 and hits.sum() == 15
            assert [r[7].hour for r in totals if r[2] <= 5] == [7, 8]
            assert abs(sum(r[0] for r in totals) - 27.6781) < 0.0001
            print(
                "cell frac",
                np.round(frac.reshape(5, 5), 2),
                "hit",
                hits.reshape(5, 5).astype(int),
            )


if __name__ == "__main__":
    main()
