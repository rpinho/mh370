import hashlib
import json
import unittest
from pathlib import Path

import numpy as np

from audit import D, L, aq, at, cov, kinv, kn, read, records, white
from tracks import dtw


def load(s):
    return json.loads(Path(s + ".json").read_text())


class Audit(unittest.TestCase):
    def test_order(self):
        from audit import ordered

        for t, answer in [
            ([25, 18, 25], 1),
            ([25, 25, 18], 0),
            ([18, 25, 25], 0),
            ([23.5, 18.5, 24.5], 0.5),
        ]:
            self.assertAlmostEqual(ordered(np.array(t)), answer)

    def test_usf(self):
        for name, info in load("usf_manifest").items():
            file = D / name
            if file.is_file():
                self.assertEqual(
                    hashlib.sha256(file.read_bytes()).hexdigest(), info["sha256"]
                )

    def test_timestamps(self):
        _, (t, y), (td, yd) = records()
        self.assertTrue(np.all(np.diff(t) > 0))
        np.testing.assert_array_equal(td, np.arange(155))
        self.assertAlmostEqual(float(np.max(abs(np.interp(td, t, y) - yd))), 0.53)
        self.assertEqual(len(t), 49)
        self.assertEqual(t[-1], 153)
        self.assertAlmostEqual(np.sum(t > 57), 5)

    def test_convention(self):
        self.assertAlmostEqual(aq(-0.89, 0.40), 23.7226)
        self.assertAlmostEqual(kn(-0.89, 0.40), 27.893787)
        np.testing.assert_allclose(kn(kinv(-L, 0.45), 0.45), -L)

    def test_vectorized_dtw(self):
        rng = np.random.default_rng(1917)

        def ref(x, y, h):
            n = len(x)
            W = np.full((n + 1, n + 1), np.inf)
            W[0, 0] = 0.0
            for i in range(1, n + 1):
                for j in range(max(1, i - h), min(i + h, n) + 1):
                    W[i, j] = (
                        min(W[i - 1, j], W[i, j - 1], W[i - 1, j - 1])
                        + (x[i - 1] - y[j - 1]) ** 2
                    )
            return W[n, n] ** 0.5

        x, y = rng.normal(size=(2, 1100, 13))
        for h in (0, 1, 3, 12):
            result = dtw(x, y, h)
            np.testing.assert_allclose(result, [ref(a, b, h) for a, b in zip(x, y)])
            self.assertTrue(
                np.all(
                    result >= np.hypot(x[:, 0] - y[:, 0], x[:, -1] - y[:, -1]) - 1e-10
                )
            )

    def test_dtw_endpoint(self):
        scores = load("drifters")["posted"]
        self.assertEqual(scores["top_ids"][3], 7228)
        self.assertLess(scores["scores"][3], abs(scores["T_end"][3] - 23.6))

    def test_whitening(self):
        x = np.array([0.0, 1.0, 5.0, 40.0])
        C = cov(x)
        self.assertAlmostEqual(
            float(np.sum(white(x, C) ** 2)), float(x @ np.linalg.solve(C, x))
        )

    def test_age(self):
        x, *_ = records()[0]
        self.assertEqual(x[-1], 18.18)
        self.assertAlmostEqual(
            np.exp((-0.58 + 1.16 * x[-1] + 5.333) / 6.7041), 47.21096965
        )
        np.testing.assert_allclose(
            at(np.arange(509), np.array([0.0, 507.3, 508.0])), [0.0, 507.3, 508.0]
        )

    def test_replay(self):
        for tag, k in [
            ("cosine", "A2_G1_AlQattan2023_154d"),
            ("extended", "Extended_ATSB_DeDeckker_24_18_25"),
        ]:
            src = read("barnacle_sst_unblind.json")["targets"][k]["C"]
            got = load("result")["replay"][tag]
            self.assertEqual(round(got["mean"], 3), src["mean_lat"])
            self.assertEqual(round(got["sd"], 3), src["sd_lat"])
            self.assertEqual(round(got["south36"], 4), src["p_south_of_36S"])
            self.assertAlmostEqual(sum(got["p"]), 1.0, places=6)

    def test_argo(self):
        out = load("argocheck")
        self.assertEqual(out["n"], 7595)
        self.assertAlmostEqual(out["both"]["oracle"], 1.20645144397)
        self.assertAlmostEqual(out["both"]["blind"], 0.98536449088)
        self.assertAlmostEqual(out["sst"]["oracle"], 0.19668395)
        self.assertTrue(out["both"]["multi"] > 0.1)
