"""Recompute the evidence tables, offline. Acceptance is a documentary judgment."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Geod, Transformer
from rasterio.features import geometry_mask, geometry_window
from rasterio.errors import WindowError
from shapely import get_parts, is_valid, transform, union_all
from shapely.geometry import Point, shape

ROOT = Path(__file__).resolve().parents[2]
TARGETS = ROOT / "studies/28_unified_fork_a_targets/unified_3harness_targets.geojson"
TRACE = ROOT / "codex/marknewcoverage/oi-2018-coverage-traced.geojson"
UTM = Transformer.from_crs(4326, 32746, always_xy=True).transform
GEOD = Geod(ellps="WGS84")
CLUSTERS = {"U-01", "U-02", "U-03", "U-04"}


def features(path):
    return json.loads(path.read_bytes())["features"]


def project(geom, projection=UTM):
    """Preserve the polygon union if reprojection creates overlapping parts."""
    if not geom.is_valid:
        raise ValueError("Invalid source geometry")
    result = transform(geom, projection, interleaved=False)
    if not result.is_valid and result.geom_type == "MultiPolygon":
        # L1 has 523 parts. Straight projected edges with different vertex
        # spacing can cross at seams. Count each overlapping sliver once.
        parts = get_parts(result)
        if is_valid(parts).all():
            result = union_all(parts)
    if result.is_empty or not result.is_valid:
        raise ValueError("Invalid geometry after projection")
    return result


def targets():
    rows = []
    for f in features(TARGETS):
        p = f["properties"]
        if p["unified_cluster_id"] in CLUSTERS or p["id"] == "CODEX-M167-FE0194":
            g = shape(f["geometry"])
            if not g.is_valid or g.area == 0:
                raise ValueError(p["id"])
            rows.append((p["unified_cluster_id"], p["id"], p["lon"], p["lat"], g))
    if len(rows) != 17 or len({r[1] for r in rows}) != 17:
        raise ValueError("Review changed Study 28 membership")
    return sorted(rows)


def point_distances(x, y, xy):
    a, b = np.asarray(xy, dtype=float).T
    return GEOD.inv(np.full_like(a, x), np.full_like(b, y), a, b)[2] / 1000


def read_tracks(folder):
    tracks = {}
    for stem in ("sc1", "sc2", "sc3", "sc4", "phase1", "phase2", "phase3", "tracking"):
        text = (folder / (stem + ".js")).read_text()
        data = json.JSONDecoder().raw_decode(text[text.index("{"):])[0]["data"]
        (series,) = data.values()
        for t, lat, lon, *_ in series:
            date = t[:10]
            if stem.startswith("sc"):
                group = "2018"
            elif stem == "tracking":
                group = "late_2026"
            elif date < "2025-03-25":
                group = "early_2025"
            elif "2025-03-25" <= date <= "2025-03-28" or "2025-12-31" <= date <= "2026-01-23":
                group = "contract_dates"
            else:
                group = "other_2025_jan26"
            tracks.setdefault(group, []).append((t, float(lon), float(lat)))
    return tracks


def overlays(folder, rows):
    area = union_all([project(shape(f["geometry"]))
                      for f in features(TRACE) if f["properties"]["kind"] == "covered"])
    if area.is_empty or not area.is_valid:
        raise ValueError("Invalid 2018 trace union")
    pts = features(folder / "contacts.geojson")
    extras = [f for f in features(folder / "examples.geojson") if f["properties"]["CONTACT_CL"] == "3"]
    if (len(pts), len(extras)) != (43, 4):
        raise ValueError("Review changed contact selection")
    samples = [(f["properties"]["CONTACT_RE"], shape(f["geometry"])) for f in pts + extras]
    lane = project(next(g for _, name, _, _, g in rows if name == "CLAUDE-L1"))
    for cluster, name, x, y, g in rows:
        poly = project(g)
        centre = Point(*UTM(x, y))
        signed = centre.distance(area.boundary) * (1 if area.covers(centre) else -1)
        dist = point_distances(x, y, [(p.x, p.y) for _, p in samples])
        inside = [ref for ref, p in samples if g.covers(p)]
        yield dict(cluster=cluster, member=name, lon=x, lat=y,
                   area_km2=f"{poly.area/1e6:.4f}",
                   trace18_pct=f"{100 * poly.intersection(area).area/poly.area:.2f}",
                   inside18_km=f"{signed/1000:.3f}",
                   to_L1_m=f"{centre.distance(lane):.1f}",
                   in_L1_pct=f"{100 * poly.intersection(lane).area/poly.area:.2f}",
                   contacts_inside="|".join(inside) or "none",
                   closest_contact=samples[dist.argmin()][0], contact_km=f"{dist.min():.3f}")



def surface(folder, rows):
    tracks = read_tracks(folder)
    for cluster, name, x, y, _ in rows:
        for group, records in tracks.items():
            dist = point_distances(x, y, [(lon, lat) for _, lon, lat in records])
            yield dict(cluster=cluster, member=name, period=group, records=len(records),
                       nearest_km=f"{dist.min():.3f}", nearest_utc=records[dist.argmin()][0],
                       within_2km=int((dist <= 2).sum()), within_5km=int((dist <= 5).sum()))


def pixels(ds, g):
    """Count each layer on its own grid. Outside the file is not a zero pixel."""
    try:
        window = geometry_window(ds, [g])
    except WindowError:
        return 0, 0, 0, 0
    counts = np.zeros(4, dtype=np.int64)
    # Clip scan strips to avoid allocating the whole diagonal L1 bounding box.
    for offset in range(0, int(window.height), 256):
        band = rasterio.windows.Window(window.col_off, window.row_off + offset,
                                       window.width, min(256, window.height - offset))
        mask = geometry_mask([g], (int(band.height), int(band.width)),
                             ds.window_transform(band), invert=True)
        if mask.any():
            v = ds.read(1, window=band)[mask]
            counts += [v.size, (v == 0).sum(), (v == 256).sum(), ((v > 0) & (v != 256)).sum()]
    if counts[0] != sum(counts[1:]):
        raise ValueError("Unexpected sample values")
    return counts


def imagery(paths, rows):
    pins = [("U-01", "H01-pocket-1", 93.88521, -34.51317, None),
            ("U-01", "H01-pocket-5", 94.03966, -34.47208, None)]
    polygons = {name: g for _, name, _, _, g in rows}
    lane = polygons["CLAUDE-L1"]
    disk = polygons["CODEX-M167-FE0196"]
    split = [("U-02", "FE0196-disk-in-L1", None, None, disk.intersection(lane)),
             ("U-02", "FE0196-disk-outside-L1", None, None, disk.difference(lane))]
    for label, path in zip(("GP", "DHJ", "AUV", "DeepTow"), paths, strict=True):
        with rasterio.open(path) as ds:
            if ds.crs.to_epsg() != 4326 or ds.count != 1:
                raise ValueError(path)
            for cluster, name, x, y, g in rows + pins + split:
                raw = "NA"
                if x is not None:
                    i, j = ds.index(x, y)
                    raw = "outside"
                    if 0 <= i < ds.height and 0 <= j < ds.width:
                        raw = int(next(ds.sample([(x, y)]))[0])
                count, zeros, fill, visible = pixels(ds, g) if g is not None else (0, 0, 0, 0)
                yield dict(cluster=cluster, member=name, layer=label, reference_value=raw,
                           cells=count, zero=zeros, value256=fill, visible=visible,
                           visible_pct=f"{100*visible/count:.4f}" if count else "NA")


def save(path, data):
    records = list(data)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--rasters", nargs=4, type=Path, metavar=("GP", "DHJ", "AUV", "DEEPTOW"))
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    paths = {f.name: f for f in (TARGETS, TRACE)}
    if args.rasters:
        paths.update(zip(("gp.tif", "dhj.tif", "auv.tif", "deeptow.tif"), args.rasters, strict=True))
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, filename = line.split()
        if not args.rasters and filename.endswith(".tif"):
            continue
        with paths.get(filename, args.inputs / filename).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"Check input version: {filename}")
    rows = targets()
    save(args.output / "overlays.csv", overlays(args.inputs, rows))
    save(args.output / "surface.csv", surface(args.inputs, rows))
    if args.rasters:
        save(args.output / "imagery.csv", imagery(args.rasters, rows))
