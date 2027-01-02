import unittest
import numpy as np
from camaro_interplay import WIDTH, extend, gaps, calibrate, softmax


class InterplayTests(unittest.TestCase):
    def test_people(self):
        x=np.zeros((5,WIDTH))
        x[:,47]=[1,2,3,4,5]
        x[:,49]=[5,4,3,2,1]
        z=extend(dict(x=x,method='auto'))['x']
        np.testing.assert_array_equal(z[:,:WIDTH],x)
        np.testing.assert_array_equal(z[:,WIDTH+2],[0,0,1,0,0])
        self.assertFalse(z[:,WIDTH+3:].any())

    def test_distances(self):
        x=np.zeros((5,WIDTH))
        x[:,25]=[2,0,1,1,0]
        x[:,40]=[1,2,3,4,5]
        z=extend(dict(x=x,method='volt'))['x']
        np.testing.assert_allclose(z[:,-2],[.4,0,.2,.2,0])
        np.testing.assert_allclose(z[:,-1],[-2,0,0,1,0])
        with self.assertRaises(ValueError):
            extend(dict(x=x,method='auto'))

    def test_order_and_ties(self):
        p=np.array([.1,.2,.4,.05,.05,.2])
        x=gaps(p)
        np.testing.assert_allclose(softmax(x@np.ones(3)),p)
        q=softmax(x@np.array([.25,4,2]))
        np.testing.assert_array_equal(q[:,None]>q,p[:,None]>p)
        np.testing.assert_allclose(q.sum(),1)

    def test_calibration(self):
        p=np.array([.6,.25,.15])
        np.testing.assert_allclose(calibrate([(p,p)]*5),1)
        b=calibrate([(p,np.array([0.,1.,0.]))]*20)
        self.assertLess(b[0],1)
        self.assertEqual(b[2],1)
