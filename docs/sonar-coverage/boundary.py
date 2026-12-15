"""Check the FE0196 edge directly on the original L1 construction grid."""
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from pyproj import Geod, Transformer
from shapely import Point, box, union_all
from shapely.geometry import shape

from replay import TARGETS, features, project

SOURCES = {
    "masks_S34_35.npz": "9780501caa1c28bde3255b8322a9869b3535bbd45419e768483933987fde3426",
    "L13R4940C6207.png": "748c94f0dd187941d0f39b50897084afcdb83cfcffc60737f323a8c95eb7f2e3",
    "contacts.geojson": "bbbc06127de5b0901fc6957a455df7498d1b490ef51169a18343a0374d6fc644",
}


def check(folder):
    for name, digest in SOURCES.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Review changed input: {name}")

    # Use the original service location, independent of the Study 28 centre.
    (record,) = [f for f in features(folder / "contacts.geojson")
                 if f["properties"]["CONTACT_RE"] == "FE0196"]
    lon, lat = record["geometry"]["coordinates"]
    with np.load(folder / "masks_S34_35.npz") as data:
        xs, ys, region = data["lons"], data["lats"], data["h460"]
    col, row = np.argmin(abs(xs - lon)), np.argmin(abs(ys - lat))
    dx, dy = abs(xs[1] - xs[0]), abs(ys[1] - ys[0])

    # Invert the public web tile pixel centres into geographic coordinates.
    with Image.open(folder / "L13R4940C6207.png") as tile:
        visible = np.asarray(tile.convert("RGBA"))[:, :, 3] > 0
    half = np.pi * 6378137
    offset = (np.arange(256) + .5) / 256
    east = (6207 + offset) * 2 * half / 8192 - half
    north = half - (4940 + offset) * 2 * half / 8192
    x, y = Transformer.from_crs(3857, 4326, always_xy=True).transform(east, north)
    cells = []
    counts = {}
    for i in range(row - 1, row + 2):
        for j in range(col - 1, col + 2):
            if not region[i, j]:
                continue
            if abs(xs[j] - lon) > 2 * dx or abs(ys[i] - lat) > 2 * dy:
                raise ValueError("Contact outside expected grid")
            pixels = visible[np.ix_(abs(y - ys[i]) < dy / 2, abs(x - xs[j]) < dx / 2)]
            if not pixels.size:
                raise ValueError("Cell outside expected tile")
            counts[i, j] = (int(pixels.sum()), pixels.size)
            print(f"row {i} col {j}: {pixels.sum()}/{pixels.size} visible")
            if pixels.mean() < .5:
                cells.append(box(xs[j] - dx/2, ys[i] - dy/2, xs[j] + dx/2, ys[i] + dy/2))

    if counts[row, col] != (128, 169) or counts[row, col-1] != (8, 156):
        raise ValueError("Contact or neighbouring tile count changed")

    # The nearest qualifying cell is a direct neighbour, so the 3x3
    # window contains the nearest boundary. No simplification or disk buffer.
    local = union_all(cells)
    (lane,) = [shape(f["geometry"]) for f in features(TARGETS)
               if f["properties"]["id"] == "CLAUDE-L1"]
    az = Transformer.from_crs(4326, f"+proj=aeqd +lon_0={lon} +lat_0={lat} +ellps=WGS84",
                              always_xy=True)
    geod = Geod(ellps="WGS84")
    pitch = min(geod.inv(lon, lat, lon+dx, lat)[2], geod.inv(lon, lat, lon, lat+dy)[2])
    print(f"Shorter cell dimension: {pitch:.2f} m")
    for name, polygon in (("local cells", local), ("exported L1", lane)):
        projected = project(polygon, az.transform)
        distance = projected.distance(Point(0, 0))
        print(f"{name}: {distance:.2f} m")
        if polygon.covers(Point(lon, lat)) or not (133 < distance < 135 and distance < pitch):
            raise ValueError(f"Recheck FE0196 against {name}")
        for west, expected in ((100, False), (150, True)):
            if projected.covers(Point(-west, 0)) != expected:
                raise ValueError(f"Check {west} m westward stress test for {name}")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
