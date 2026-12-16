import unittest
from datetime import date
from parse_program import parse_date, parse_page
from program_adapter import convert_history

class FakePage:
    rect=type('Rect',(),{'width':842,'height':595})()
    def __init__(self, rows):self.rows=rows
    def get_text(self, mode):
        return {'blocks':[{'lines':[{'bbox':(x,y,x+1,y+1),'spans':[{'text':t}]} for x,y,t in self.rows]}]}

def fixture():
    return [(8,0,'Testbana lördag den 19 december 2026.'),(22,10,'5'),(64,22,'2140 m. Autostart. 2 startande.'),(2,58,'2140 m Auto'),(10,79,'Testhäst'),(138,79,'2140:1'),(366,79,'100.000'),(9,98,'1'),(32,125,'Testkusk (Testtränare)'),(167,98,'Test K'),(222,98,'Hd'),(241,98,'19/'),(249.5,98,'11-1'),(278,98,'2/2140'),(313,98,'2'),(319.5,98,'15,0 a'),(391,98,"35'")]

class Tests(unittest.TestCase):
    def test_date(self):
        self.assertEqual(parse_date('19/11-1m',date(2026,12,19)),('2026-11-19','m'))
        self.assertEqual(parse_date('11/25-9',date(2026,12,19)),(None,''))
        self.assertEqual(parse_date('20/12-2',date(2026,12,19)),(None,''))
    def test_page(self):
        r=parse_page(FakePage(fixture()));h=r['entrants'][0];self.assertEqual(h['name'],'Testhäst');self.assertEqual(h['history'][0]['raw_time'],'15,0 a');self.assertEqual(len(r['warnings']),1)
    def test_unassigned_history(self):
        with self.assertRaises(ValueError):parse_page(FakePage(fixture()+[(241,550,'1/')]))
    def test_adapter(self):
        h=parse_page(FakePage(fixture()))['entrants'][0]['history'][0]
        v=convert_history(h,date(2026,12,16),'synthetic');self.assertEqual(v['km_seconds'],75);self.assertEqual(v['first_prize_sek'],35000);self.assertEqual(v['comparable_track'],'')
        h['discipline']='monte';self.assertIsNone(convert_history(h,date(2026,12,16),'synthetic'))
    def test_missing_finish(self):
        rows=[r for r in fixture() if r[0]!=313]
        h=parse_page(FakePage(rows))['entrants'][0]['history'][0]
        self.assertIsNone(h['finish']);self.assertIsNone(convert_history(h,date(2026,12,16),'synthetic'))
    def test_discipline(self):
        self.assertEqual(parse_page(FakePage(fixture()+[(2,66,'Monté')]))['discipline'],'monte')
        self.assertEqual(parse_page(FakePage(fixture()+[(63,6,'Monté Kvallopp')]))['discipline'],'qualifier')
        self.assertEqual(parse_page(FakePage(fixture()+[(63,6,'Premielopp')]))['discipline'],'qualifier')
        self.assertEqual(parse_page(FakePage(fixture()))['discipline'],'sulky')
    def test_unknown(self):
        h=parse_page(FakePage(fixture()))['entrants'][0]['history'][0];h['raw_time']='uag';h['raw_first_prize']='-';v=convert_history(h,date(2026,12,16),'synthetic');self.assertEqual(v['km_seconds'],'');self.assertEqual(v['gallop'],'true');self.assertEqual(v['first_prize_sek'],'')
        h['raw_time']='it';self.assertIsNone(convert_history(h,date(2026,12,16),'synthetic'))
if __name__=='__main__':unittest.main()
