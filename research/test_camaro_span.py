import unittest
from camaro_history_span import check
from camaro_span_refit import compare
import numpy as np


class Span(unittest.TestCase):
    def setUp(self):
        self.row=dict(date='2025-12-30',track='TEST',race=1,number=1,y=np.array([1.,0.]))

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            check(2025,[self.row,self.row])

    def test_year(self):
        check(2025,[self.row])
        with self.assertRaises(ValueError):
            check(2026,[self.row])

    def test_refit_guards(self):
        with self.assertRaises(ValueError):
            compare([self.row],[self.row])
        with self.assertRaises(ValueError):
            compare([dict(self.row,date='2026-01-01')],[dict(self.row,date='2026-01-02')])
