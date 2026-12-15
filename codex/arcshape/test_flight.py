import unittest
from flight import *


class Tests(unittest.TestCase):
    def test_nominal_time(self):
        r=simulate(Q,HOLD,step=1)
        self.assertAlmostEqual(r.t[-1],524.33115558,places=3)
        self.assertFalse(accepted(r.t[-1]-501,0))
        self.assertLess(np.linalg.norm(delta(END,forward(r))),2)

    def test_distinct_histories(self):
        q,h=single(501)
        r=simulate(q,h,step=1)
        self.assertAlmostEqual(q.glide,5.76396,places=4)
        self.assertAlmostEqual(r.t[-1],501,places=3)
        self.assertGreater(np.linalg.norm(delta(END,forward(r))),2400)
        self.assertGreater(np.linalg.norm(delta(ORIGIN,follow(*END,r)[0])),2400)
        self.assertAlmostEqual(calibrate(q),calibrate(Q),places=10)

    def test_boundaries(self):
        self.assertFalse(accepted(.011,0))
        self.assertFalse(accepted(0,2))
        self.assertTrue(accepted(.009,1.9))

    def test_time_reference(self):
        self.assertAlmostEqual(PREV,509.488)
        self.assertAlmostEqual(DELTA,8.027)
        self.assertAlmostEqual(1169.416+501,1670.416)

    def test_controls_unchanged(self):
        with open('refits.csv') as f:
            a={r['label']:r for r in csv.DictReader(f)}
        for key in ('sink1','sink2','hold','h','previous_h','previous_kt'):
            self.assertAlmostEqual(float(a['501'][key]),float(a['baseline'][key]),places=3)
        self.assertLess(float(a['fixed_xy']['original_xy_miss_m']),2)
        self.assertGreater(float(a['fixed_xy']['h']),10500)
