import unittest
import numpy as np
from camaro_gait2y import mix,enrich,binary


class GaitTests(unittest.TestCase):
    def test_mix(self):
        p=mix(np.array([0.,1.]),np.array([.4,.7]),np.array([.1,.2]))
        np.testing.assert_allclose(p,[2/3,1/3])

    def test_fraction(self):
        x=np.zeros((4,1))
        np.testing.assert_allclose(binary(x,np.array([1.,.5,0.,0.]),x),.375,atol=1e-6)

    def test_day(self):
        records=[]
        games=[]
        for day,race,name,status in [('01',1,'a',True),('01',2,'b',None),('02',1,'a',False)]:
            k=dict(date='2026-01-'+day,race=race,track='x')
            for i,h in enumerate([name,name+'2']):
                records.append(dict(**k,horse_name_raw=h,number=i+1,driver='D' if not i else 'E',
                                    place=i+1,scratched=False,gallop=status))
            games.append(dict(**k,y=np.array([1.,0.]),status=np.array([status,status],float)))
        enrich(records,games)
        np.testing.assert_array_equal(games[0]['extra'],games[1]['extra'])
        np.testing.assert_allclose(games[2]['extra'][0],[11/51,1/51,3/11,1/11,0,0,0])
