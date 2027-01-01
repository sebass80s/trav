import unittest
import numpy as np
from camaro_misses import scores
from camaro_program_audit import audit, extract
from camaro_shadow import digest


class Audit(unittest.TestCase):
    def setUp(self):
        self.text='Yht: 20 2026: 10 2-1-0\nTEST A* (DK) 11'
        self.doc=dict(card=dict(date='2026-12-31'),history_through='2026-12-27',
                      races=[dict(field=[dict(name='Test A (DK)',starts=4)])])
        self.doc['lock_sha256']=digest(self.doc)

    def test_gap(self):
        self.assertEqual(audit(self.doc,self.text)[0]['gap'],6)

    def test_ambiguous(self):
        with self.assertRaises(ValueError):
            extract(self.text+'\n'+self.text.replace('DK','SE'),2026)

    def test_missing(self):
        with self.assertRaises(ValueError):
            audit(self.doc,'')

    def test_tied_ninth(self):
        p=np.array([.12]*7+[.08]*2)
        self.assertAlmostEqual(scores(p,np.eye(9)[8])[2],.5)
