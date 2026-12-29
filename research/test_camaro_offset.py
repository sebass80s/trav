import unittest
import numpy as np
from camaro_offset import adjust, mask20, calibrate, top_two, pairs


class TestOffset(unittest.TestCase):
    def test_control_fields(self):
        for method, d in [('auto',[1640,1660]), ('volt',[2140,2140]),
                          ('volt',[2140,2160,2180]), ('volt',[2140,2180]),
                          (None,[2140,2160])]:
            p = np.ones(len(d))/len(d)
            self.assertIs(adjust(p, mask20(method, d), -.4), p)

    def test_direction(self):
        p = np.array([.30,.35,.35])
        back = mask20('volt', [2160,2140,2140])
        q = adjust(p, back, -.5)
        self.assertLess(q[0], p[0])
        self.assertEqual(q[1], q[2])
        self.assertAlmostEqual(q.sum(), 1.)
        self.assertIsNone(top_two(q))

    def test_time(self):
        rows = [(dict(month=m, back=np.array([True,False]), y=np.array([0.,1.])),
                 np.array([.7,.3])) for m in (7,8,9,10)]
        a = calibrate(rows,9)
        self.assertLess(a['offset'],0.)
        rows[2][0]['y'] = np.array([1.,0.])
        self.assertEqual(a, calibrate(rows[:3],9))
        with self.assertRaises(ValueError):
            calibrate(rows[1:],9)

    def test_temperature_and_ties(self):
        p = np.array([.2,.3,.5])
        np.testing.assert_array_equal(top_two(p), top_two(adjust(p, np.zeros(3), power=2)))
        self.assertIsNone(top_two(np.array([.5,.25,.25])))

    def test_unplaced(self):
        g = dict(places=[0,1], y=np.array([0.,1.]), status=np.array([0.,0.]),
                 back=np.array([True,False]))
        report = pairs([(g,dict(base=np.array([.53,.47])))])
        row = report['groups']['back_front']
        self.assertEqual(row['second_wins'], 1)
        self.assertEqual(row['both_placed_distinct'], 0)
