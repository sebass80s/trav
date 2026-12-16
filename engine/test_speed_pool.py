import unittest
from speed_pool import audit
from test_speed_audit import history


def horse(n, t, track="S", d=2140, prefix="H"):
    return dict(number=n, name=prefix+str(n), history=[
        history(t, track, d, day="2026-11-10"),
        history(t, track, d, day="2026-11-11")])


def race(n, horses, method="auto", distance=2140):
    return dict(number=n, date="2026-12-01", distance=distance,
                method=method, discipline="sulky", entrants=horses)


class Tests(unittest.TestCase):
    def test_pool_across_races(self):
        a = race(1, [horse(1,"12,0a"), horse(2,"13,0a"), horse(3,"14,0a")])
        b = race(2, [horse(1,"15,0a",prefix="B"), horse(2,"16,0a",prefix="B"),
                     horse(3,"17,0a",prefix="B")])
        out = audit({"races":[a,b]}, "2026-11-30", [1,2])
        self.assertEqual(out["scored"],6)
        self.assertEqual(out["matched_times"],12)
        self.assertEqual([x["experimental_speed"] for x in out["entries"]],[100,50,0,100,50,0])
        self.assertEqual(out["entries"][0]["reference_speed"],100)

    def test_exclude_self(self):
        r = race(1, [horse(i,"12,0a") for i in range(1,6)])
        self.assertEqual(audit({"races":[r]}, "2026-11-30",[1])["scored"],0)

    def test_track_distance_method(self):
        a = race(1,[horse(i,"12,0a") for i in range(1,4)])
        for track,d,t,method in [("E",2140,"12,0a","auto"),
                                 ("S",2160,"12,0a","auto"),
                                 ("S",2140,"12,0","volt")]:
            b = race(2,[horse(i,t,track,d,prefix="B") for i in range(1,4)],method=method)
            self.assertEqual(audit({"races":[a,b]},"2026-11-30",[1,2])["scored"],0)

    def test_identity_conflict(self):
        a = race(1,[horse(1,"12,0a")])
        b = race(2,[horse(1,"12,0a")])
        with self.assertRaisesRegex(ValueError,"ambiguous"):
            audit({"races":[a,b]},"2026-11-30",[1,2])

    def test_future_cutoff_and_monte(self):
        a = race(1,[horse(1,"12,0a")])
        with self.assertRaises(ValueError):
            audit({"races":[a]},"2026-12-01",[1])
        a["discipline"]="monte"
        with self.assertRaises(ValueError):
            audit({"races":[a]},"2026-11-30",[1])


if __name__=="__main__":
    unittest.main()
