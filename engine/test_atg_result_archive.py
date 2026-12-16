import copy
import unittest
from atg_result_archive import combine
from atg_result_adapter import normalize
from test_atg_result_adapter import sample

def doc():
    return normalize(sample(),[4],"2026-12-01","Test")

class Tests(unittest.TestCase):
    def test_duplicates(self):
        a=doc(); b=copy.deepcopy(a); b["pool_type"]="V85"; b["source_game_id"]="atg:other"
        c=combine([a,a,b],"2026-12-01")
        self.assertEqual(c["summary"]["unique_races"],1)
        self.assertEqual(c["duplicates"],2)
        self.assertEqual(len(c["races"][0]["sources"]),2)
        self.assertEqual(c["summary"]["later_races"],1)
        self.assertFalse(c["eligible_for_calibration"])
    def test_conflict(self):
        a=doc(); b=copy.deepcopy(a); b["races"][0]["entries"][0]["driver_id"]="atg:conflict"
        with self.assertRaises(ValueError):combine([a,b],"2026-12-01")
    def test_event_conflict(self):
        a=doc(); b=copy.deepcopy(a); b["races"][0]["source_race_id"]="atg:other"
        with self.assertRaises(ValueError):combine([a,b],"2026-12-01")
    def test_partition(self):
        a=doc();b=copy.deepcopy(a);b["event_date"]="2026-11-30"
        b["races"][0]["date"]="2026-11-30";b["races"][0]["source_race_id"]="atg:older"
        c=combine([a,b],"2026-12-01")
        self.assertEqual(c["summary"]["earlier_races"],1)
        self.assertEqual(c["summary"]["later_races"],1)
    def test_provenance(self):
        a=doc();a["source_digest"]=""
        with self.assertRaises(ValueError):combine([a],"2026-12-01")
