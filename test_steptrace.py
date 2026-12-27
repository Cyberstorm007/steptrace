# Cyberstorm007 | github.com/Cyberstorm007
import unittest
from steptrace import measure


class Response(unittest.TestCase):
    def test_linear(self):
        self.assertAlmostEqual(measure([(0, 0), (10, 1)], 0, 1)["rise_seconds"], 8)

    def test_falling(self):
        r = measure([(0, 10), (1, 0), (2, -2), (3, 0)], 10, 0)
        self.assertAlmostEqual(r["overshoot_percent"], 20)
        self.assertEqual(r["settling_seconds"], 3)

    def test_never_reached(self):
        r = measure([(0, 0), (1, 0.5)], 0, 1)
        self.assertIsNone(r["rise_seconds"])
        self.assertIsNone(r["settling_seconds"])

    def test_boundary(self):
        self.assertEqual(measure([(0, 0), (1, 1.02)], 0, 1)["settling_seconds"], 1)

    def test_irregular(self):
        r = measure([(0, 0), (1, 0.5), (4, 1)], 0, 1)
        self.assertAlmostEqual(r["rise_seconds"], 3.2)

    def test_invalid(self):
        for pts in [[], [(0, 0)], [(0, 0), (0, 1)], [(0, 0), (1, float("nan"))], [(0, 0.5), (1, 1)]]:
            with self.assertRaises(ValueError):
                measure(pts, 0, 1)


class AdditionalCoverage(unittest.TestCase):
    def test_dwell(self):
        points = [(0,0),(1,1),(3,1)]
        self.assertEqual(measure(points,0,1,dwell=2)["settling_seconds"], 1)
        self.assertIsNone(measure(points,0,1,dwell=3)["settling_seconds"])

    def test_last_sample(self):
        self.assertIsNone(measure([(0,0),(2,1)],0,1,dwell=0.1)["settling_seconds"])
