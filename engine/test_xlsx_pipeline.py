"""Exercise the actual shared-string reader, PDF field audit and SQLite import."""
import io
import zipfile
import unittest
from xml.sax.saxutils import escape

from historical_sources import decode
import test_historical_pipeline as helpers
import test_result_xlsx
from result_xlsx import NS


def workbook(name):
    rows = test_result_xlsx.fixture()
    rows[1][0] = "Lopp 4. Starttid 18:20:26"
    rows[2][2], rows[3][2], rows[4][2] = "1 " + name, "2 H2", "3 H3 (feber)"
    strings, data = [], []
    for i, row in enumerate(rows, 1):
        cells = []
        for j, value in enumerate(row):
            if value is not None:
                cells.append(f'<c r="{chr(65+j)}{i}" t="s"><v>{len(strings)}</v></c>')
                strings.append(f"<si><t>{escape(value)}</t></si>")
        data.append(f'<row r="{i}">{"".join(cells)}</row>')
    raw = io.BytesIO()
    ns = NS[1:-1]
    with zipfile.ZipFile(raw, "w") as archive:
        archive.writestr("xl/workbook.xml",
                         f'<workbook xmlns="{ns}"><sheets><sheet name="Sheet1"/></sheets></workbook>')
        archive.writestr("xl/sharedStrings.xml", f'<sst xmlns="{ns}">{"".join(strings)}</sst>')
        archive.writestr("xl/worksheets/sheet1.xml",
                         f'<worksheet xmlns="{ns}"><sheetData>{"".join(data)}</sheetData></worksheet>')
    return raw.getvalue()


class Tests(unittest.TestCase):
    def setUp(self):
        case = self.case = helpers.Tests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.event = case.events[0]
        self.event["xlsx"] = dict(self.event.pop("atg"), **helpers.write(
            case.root, "results.xlsx", workbook("H1")))

    def test_roundtrip(self):
        self.assertEqual(self.case.execute()["matched_result_races"], 1)
        self.assertEqual(self.case.execute()["resumed_events"], 1)
        program = decode(self.case.query("SELECT payload FROM programs")[0][0])
        self.assertNotIn("winner", str(program))
        self.assertEqual(len(program["model_input"]["races"][0]["entrants"]), 3)
        outcome = decode(self.case.query("SELECT payload FROM results")[0][0])["outcomes"]
        r = outcome["races"][0]
        self.assertEqual(r["actual_starters"], 2)
        self.assertEqual(r["scratches"], [3])
        self.assertEqual([e["number"] for e in r["entries"] if e["winner"]], [1])
        self.assertFalse(outcome["market_timestamp_verified"])

    def test_label_mismatch(self):
        self.event["xlsx"].update(helpers.write(self.case.root, "results.xlsx", workbook("H4")))
        self.assertEqual(self.case.execute()["failed_events"], 1)
        self.assertEqual(self.case.query("SELECT stage,error FROM failures"), [("xlsx", "field mismatch")])
        self.assertFalse(self.case.query("SELECT id FROM programs"))

    def test_no_implicit_source_priority(self):
        self.event["atg"] = {}
        with self.assertRaisesRegex(ValueError, "one result source"):
            self.case.execute()
