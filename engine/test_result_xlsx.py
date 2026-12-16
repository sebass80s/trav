import unittest
from result_xlsx import parse_rows, audit_against_program, HEADER

def fixture():
    return [HEADER,["Lopp 1. Starttid 18:20:26","","",None,None,"","",None,None,"",""],
            ["","1","1 TEST","Driver A","Trainer A","1/2140","14,1a","Skor runt om","S","",""],
            ["","d","2 OTHER","Driver B","Trainer B","2/2140","kubag","Skor runt om","A","",""],
            ["","","3 THIRD (feber)",None,None,"","",None,None,"",""],
            [" Kvallopp.  Starttid 17:40:00","","",None,None,"","",None,None,"",""],
            ["","gdk","QUALIFIER","Driver C","Trainer C","1/2140","18,0",None,None,"",""]]

class Tests(unittest.TestCase):
    def test_extract(self):
        d=parse_rows(fixture(),"Testbana","2026-12-01")
        r=d["races"][0];self.assertEqual(r["actual_starters"],2)
        self.assertEqual(r["entries"][0]["km_seconds"],74.1)
        self.assertTrue(r["entries"][1]["gallop"])
        self.assertIsNone(r["entries"][1]["km_seconds"])
        self.assertTrue(r["entries"][2]["scratched"])
        self.assertEqual(d["excluded_sections"][0]["rows"],1)
        self.assertFalse(d["registry_ids_verified"])

    def test_empty_shared_string_is_not_zero_placement(self):
        rows=fixture()
        rows[3][1]="0"
        d=parse_rows(rows,"Testbana","2026-12-01")
        self.assertEqual(d["races"][0]["entries"][1]["place"],0)
        self.assertFalse(d["races"][0]["entries"][1]["scratched"])
        self.assertIsNone(d["races"][0]["entries"][0]["odds_raw"])
        self.assertTrue(d["races"][0]["entries"][2]["scratched"])

    def test_unknown_and_duplicate(self):
        for row,col,value in [(1,0,"unknown"),(3,2,"1 OTHER"),(3,1,"1"),(3,5,"0")]:
            a=fixture();a[row][col]=value
            with self.assertRaises(ValueError):parse_rows(a,"Testbana","2026-12-01")

    def test_program(self):
        d=parse_rows(fixture(),"Testbana","2026-12-01")
        p={"races":[dict(number=1,track="Testbana",date="2026-12-01",discipline="sulky",
                    entrants=[dict(number=n,name=name,spot=n,distance=2140)
                    for n,name in enumerate(["TEST","OTHER","THIRD"],1)])]}
        a=audit_against_program(d,p,[1])
        self.assertTrue(a["all_labels_match"])
        self.assertFalse(a["identity_verified"])
        self.assertEqual(a["races"][0]["scratches"],1)
        p["races"][0]["entrants"][0]["name"]="TEST*"
        self.assertTrue(audit_against_program(d,p,[1])["all_labels_match"])
        p["races"][0]["entrants"][0]["name"]="TE*ST"
        self.assertFalse(audit_against_program(d,p,[1])["all_labels_match"])
        p["races"][0]["entrants"].pop()
        with self.assertRaises(ValueError):audit_against_program(d,p,[1])

if __name__=="__main__":unittest.main()
