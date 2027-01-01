import unittest
from camaro_register import connect,attest,resolve,ingest,candidates,parse_program
from camaro_heat_days import reviewed_heat


def row(n='A',race=2):
    return dict(horse_name_raw=n,trainer='T',date='2026-07-08',track='ÅBY',
                number=1,actual_start_local='12:42:00' if race==2 else '14:46:00',
                race=race,source_sha256='src',scratched=False)


class Registry(unittest.TestCase):
    def setUp(self):
        self.db=connect(':memory:')
        with self.db:
            ingest(self.db,[row(),row('B',3)])
        self.uid=resolve(self.db,'A','2026-07-08')

    def tearDown(self):
        self.db.close()

    def test_links(self):
        attest(self.db,self.uid,'ST:1','verified','2026-07-10',['A*'])
        self.assertIsNone(resolve(self.db,'A*','2026-07-09'))
        self.assertEqual(self.uid,resolve(self.db,'A*','2026-07-10'))
        self.assertIsNone(resolve(self.db,'a','2026-07-10'))

    def test_conflict(self):
        attest(self.db,self.uid,'ST:1','verified','2026-07-10')
        with self.assertRaises(ValueError):
            attest(self.db,self.uid,'ST:2','other','2026-07-10')

    def test_repeat(self):
        ingest(self.db,[row()])
        self.assertEqual(self.db.execute('SELECT count(*) FROM start').fetchone()[0],2)
        with self.assertRaises(ValueError):
            ingest(self.db,[row('B')])

    def test_heats(self):
        a,b=row(),row(race=8)
        self.assertTrue(reviewed_heat([a,b],'A'))
        for change in [dict(track='B'),dict(trainer='X'),dict(race=9),dict(actual_start_local='11:00')]:
            self.assertFalse(reviewed_heat([a,dict(b,**change)],'A'))

    def test_pdf(self):
        doc=dict(dt='Halmstad fredag den 25 juli 2025.',id=1,
                 pages=[['1','ca kl 19:40','1','A','4, br. v e Sire','Dam e Other']])
        self.assertEqual(list(parse_program(doc))[0][5:9],(2021,'v','Sire','Dam'))
        doc['pages'][0].pop()
        with self.assertRaises(ValueError):
            list(parse_program(doc))
