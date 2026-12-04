import random
import unittest
from fractions import Fraction as Q
from itertools import combinations

from calibration import SAMPLES, CANDIDATES, design, reading_bounds


class CalibrationTests(unittest.TestCase):
    def test_design_and_verdict(self):
        self.assertEqual(design(SAMPLES, CANDIDATES, 1, 1), (47, (1,)))
        self.assertEqual(design(SAMPLES, CANDIDATES, 2, 1), (23, (0, 2)))
        self.assertEqual(design(SAMPLES, CANDIDATES, 3, 1)[0], 22)
        self.assertEqual(reading_bounds(SAMPLES, [(0, 420, 2), (10, 420, 2)], 1),
                         (4177, 4223))

    def test_incompatible(self):
        with self.assertRaisesRegex(ValueError, "Incompatible"):
            reading_bounds([(0, 1)], [(0, 1, 0), (1, 3, 0)], 1)

    def test_asymmetric_readings(self):
        self.assertEqual(reading_bounds([(1, 2), (2, 1)], [(0, 10, 0), (3, 13, 0)], 1),
                         (34, 34))

    def test_zero_drift_and_duplicate_times(self):
        c = [(0, 10), (0, 1), (5, 2)]
        self.assertEqual(design([(1, 7), (1, 3)], c, 3, 0), (10, (1,)))
        self.assertEqual(design([], c, 1, 0), (0, ()))

    def test_invalid_and_exact_fraction(self):
        for f, args in [(design, ([(1,-1)], [(0,0)], 1,1)),
                        (design, ([(1,1)], [(0,0)], 0,1)),
                        (reading_bounds, ([(1,1)], [], 1))]:
            with self.assertRaises(ValueError):
                f(*args)
        self.assertEqual(design([("0.5","0.3")], [(0,"0.2")], 1,"0.4"),
                         (Q(3,25), (0,)))

    def test_brute_force_and_width_witness(self):
        rng = random.Random(349)
        for _ in range(400):
            s = [(rng.randrange(10), rng.randrange(5)) for _ in range(rng.randrange(1,8))]
            c = [(rng.randrange(10), rng.randrange(6)) for _ in range(rng.randrange(1,7))]
            K, k = rng.randrange(4), rng.randrange(1,len(c)+1)
            def cost(ids):
                return sum(w*min(c[j][1]+K*abs(t-c[j][0]) for j in ids) for t,w in s)
            half, ids = design(s,c,k,K)
            brute = min(cost(js) for js in combinations(range(len(c)), k))
            self.assertEqual((half,cost(ids)), (brute,brute))
            self.assertEqual(reading_bounds(s, [(c[j][0],0,c[j][1]) for j in ids], K),
                             (-half,half))
            self.assertLessEqual(len(ids), k)


if __name__ == "__main__":
    unittest.main()
