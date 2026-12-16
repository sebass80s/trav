import copy
import unittest
from atg_history_counts import counts,walk_forward_audit
from atg_result_archive import combine
from test_atg_result_archive import doc

def example():
    latest=doc()
    earlier=copy.deepcopy(latest)
    earlier["event_date"]="2026-11-30"
    earlier["races"][0]["date"]="2026-11-30"
    earlier["races"][0]["source_race_id"]="atg:older"
    return combine([earlier,latest],"2026-12-01")

class Tests(unittest.TestCase):
    def test_strict_cutoff(self):
        a=example()
        c=counts(a,"2026-12-01")
        self.assertEqual(c["rows"]["horse"]["rows"]["atg:1"]["observed_starts"],1)
        self.assertEqual(c["rows"]["horse"]["rows"]["atg:1"]["observed_wins"],1)
        self.assertFalse(c["eligible_for_engine"])
        self.assertFalse(c["rows"]["driver"]["complete"])
        self.assertEqual(counts(a,"2026-11-30")["rows"]["horse"]["rows"],{})
    def test_walk_forward(self):
        r=walk_forward_audit(example())["dates"]
        self.assertEqual(r[0]["coverage"]["driver"]["with_prior_observation"],0)
        self.assertEqual(r[1]["coverage"]["horse"]["with_prior_observation"],2)
        self.assertEqual(r[1]["coverage"]["trainer"]["max_prior_observations"],2)
    def test_windows(self):
        c=counts(example(),"2027-02-01")["rows"]
        self.assertEqual(c["trainer"]["rows"],{})
        self.assertEqual(c["driver"]["rows"]["atg:21"]["observed_starts"],2)
    def test_duplicate_rejected(self):
        a=example();a["races"].append(a["races"][0])
        with self.assertRaises(ValueError):counts(a,"2026-12-01")
