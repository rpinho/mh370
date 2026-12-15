"""Run offline checks against the committed tables and pinned Study 28 geometry."""
import csv
from pathlib import Path
import unittest

from pyproj import Transformer

from replay import Point, project, targets

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open() as stream:
        return list(csv.DictReader(stream))


class CoverageChecks(unittest.TestCase):
    def test_contact_and_polygon_are_distinct(self):
        members = {name: (x, y, g) for _, name, x, y, g in targets()}
        x, y, disk = members["CODEX-M167-FE0196"]
        lane = members["CLAUDE-L1"][2]
        self.assertFalse(lane.covers(Point(x, y)))
        self.assertTrue(lane.intersects(disk))
        # Independent local projection and unsmoothed geometry.
        az = Transformer.from_crs(4326, f"+proj=aeqd +lat_0={y} +lon_0={x} +ellps=WGS84",
                                  always_xy=True)
        local_lane = project(lane, az.transform)
        self.assertTrue(local_lane.is_valid)
        distance = local_lane.distance(Point(0, 0))
        self.assertAlmostEqual(distance, 133.9, delta=0.2)
        overlays = {r["member"]: r for r in read("overlays.csv")}
        self.assertEqual(set(members), set(overlays))
        self.assertAlmostEqual(float(overlays["CODEX-M167-FE0196"]["to_L1_m"]), distance, delta=.2)
        self.assertEqual(overlays["CLAUDE-L1"]["contacts_inside"], "none")
        for site in ["CODEX-SITE-A", "CODEX-SITE-12062"]:
            lon, lat, area = members[site]
            self.assertTrue(lane.covers(Point(lon, lat)))
            # L1 consists of 523 fragments with floating-point seams.
            self.assertLess(project(area).difference(project(lane)).area, 1e-5)

    def test_projected_polygons(self):
        members = {name: project(g) for _, name, _, _, g in targets()}
        for name, geometry in members.items():
            self.assertTrue(geometry.is_valid, name)
        lane = members["CLAUDE-L1"]
        self.assertAlmostEqual(lane.area, 358795365, delta=1)
        row = next(r for r in read("overlays.csv") if r["member"] == "CLAUDE-L1")
        self.assertEqual(row["area_km2"], f"{lane.area / 1e6:.4f}")
        self.assertTrue(members["CLAUDE-B8"].covers(members["CODEX-B438"]))
        self.assertAlmostEqual(members["CLAUDE-B8"].distance(members["CODEX-B439"]), 169.2, delta=.1)
        self.assertTrue(members["CLAUDE-B5"].covers(members["CODEX-B673"]))
        disk = members["CODEX-B692"]
        self.assertAlmostEqual(members["CLAUDE-B6"].intersection(disk).area / disk.area,
                               .9611, delta=.00005)

    def test_raster_controls(self):
        data = {(r["member"], r["layer"]): r for r in read("imagery.csv")}
        self.assertEqual(len(data), 21 * 4)
        for group, name, *_ in targets():
            for layer in ("GP", "AUV", "DHJ", "DeepTow"):
                row = data[name, layer]
                count = int(row["cells"])
                self.assertEqual(count, sum(int(row[k]) for k in ("zero", "value256", "visible")))
                if name.startswith(("CODEX-B", "CODEX-SITE")):
                    self.assertEqual(int(row["visible"]), 0)
                if not count:
                    self.assertEqual((layer, row["reference_value"], row["visible_pct"]),
                                     ("GP", "outside", "NA"))
                if layer == "DHJ":
                    self.assertEqual(int(row["value256"]), count)
        self.assertEqual(data["CODEX-M167-FE0194", "AUV"]["reference_value"], "0")
        self.assertEqual(data["CODEX-M167-FE0196", "AUV"]["reference_value"], "159")
        for key in ("visible", "cells"):
            self.assertEqual(int(data["CODEX-M167-FE0196", "AUV"][key]),
                             sum(int(data["FE0196-disk-" + suffix, "AUV"][key])
                                 for suffix in ("in-L1", "outside-L1")))

    def test_surface_scope(self):
        rows = read("surface.csv")
        self.assertEqual(len({(r["member"], r["period"]) for r in rows}), 17 * 5)
        for r in rows:
            self.assertLessEqual(int(r["within_2km"]), int(r["within_5km"]))
            if r["period"] == "contract_dates":
                self.assertEqual(int(r["records"]), 28 * 24)
            if r["member"] in ("CODEX-B438", "CODEX-B439") and r["period"] == "2018":
                self.assertEqual(r["nearest_utc"], "2018-02-25 06:00Z")


if __name__ == "__main__":
    unittest.main()
