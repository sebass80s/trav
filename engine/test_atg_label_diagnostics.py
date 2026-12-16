import unittest
from atg_label_diagnostics import inspect_pair

class Tests(unittest.TestCase):
    def test_patterns(self):
        self.assertIn("country_suffix",inspect_pair("TEST (US)",{"name":"Test"}))
        self.assertIn("space_around_period_apostrophe",inspect_pair("A. B",{"name":"A.B"}))
        self.assertIn("typographic_punctuation",inspect_pair("O’TEST",{"name":"O'Test"}))
        self.assertEqual(inspect_pair("TEST*",{"name":"Test"}),[])
    def test_distinct(self):
        self.assertFalse(any(x in inspect_pair("ALEX",{"name":"ALIX"}) for x in ("country_suffix","whitespace","typographic_punctuation","periods_or_spaces")))
