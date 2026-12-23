import os,sys,math,unittest
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from interferenz_im_raum import *
class Model(unittest.TestCase):
    def test_equal_source(self):
        for d in (0,.4,.8,1.2,2.4):
            for lam in (.3,.8,1.8):
                for ph in (-180,-90,0,45,180):
                    for x,y in ((0,1.2),(1.2,.7),(-1.3,-1),(2.4,0)):
                        r1=math.sqrt((x+d/2)**2+y*y);r2=math.sqrt((x-d/2)**2+y*y)
                        z1,z2=phasors(x,y,d,lam,ph)
                        self.assertAlmostEqual(abs(z1+z2)**2,2+2*math.cos(math.radians(ph)-2*math.pi*(r2-r1)/lam),places=11)
                        self.assertLessEqual(abs(r2-r1),d+1e-12)
    def test_single(self):
        a,b=phasors(np.arange(-3,4),2,1.2,.8,123,1)
        np.testing.assert_allclose(abs(a+b)**2,1)
    def test_spread(self):
        a,b=phasors(2,0,2,.8,180,2,True)
        self.assertAlmostEqual(abs(a),1/3);self.assertAlmostEqual(abs(b),1)
        self.assertTrue(np.isnan(phasors(-1,0,2,.8,0,2,True)[0]))
    def test_counts(self):
        for d,ma,mi in [(0,0,0),(.399,1,0),(.4,1,2),(.799,1,2),(.8,3,2),(1.2,3,4),(1.6,5,4)]:
            self.assertEqual(len(conditions(d,.8,0)),ma)
            self.assertEqual(len(conditions(d,.8,0,.5)),mi)
    def test_loci(self):
        for d in (.4,.8,1.2,2.4):
            for phase in (-180,-90,0,90,180):
                for h in (0,.5):
                    for _,delta in conditions(d,.8,phase,h):
                        x,y=locus(delta,d);r1,r2=distances(x,y,d)
                        np.testing.assert_allclose(r2-r1,delta,atol=2e-10)
                        self.assertAlmostEqual(math.cos(math.radians(phase)-2*math.pi*delta/.8),1 if h==0 else -1,places=10)
    def test_coincident(self):
        a,b=phasors(1,1,0,.8,180);self.assertAlmostEqual(abs(a+b),0)
        a,b=phasors(1,1,0,.8,0);self.assertAlmostEqual(abs(a+b),2)
    def test_signed_displacement_color(self):
        from matplotlib import colormaps
        from matplotlib.colors import Normalize
        color=colormaps["RdBu_r"];norm=Normalize(-2,2)
        neg,zero,pos=[color(norm(v)) for v in (-2,0,2)]
        self.assertGreater(neg[2],neg[0]);self.assertGreater(pos[0],pos[2]);self.assertTrue(min(zero[:3])>.95)
        z1,z2=phasors(0,0,0,.8,0);self.assertAlmostEqual((z1+z2).real,2)
        self.assertAlmostEqual(((z1+z2)*np.exp(1j*np.pi)).real,-2)
    def test_rotation(self):
        a,b=phasors(0,1,1,.8,0);z=a+b
        self.assertAlmostEqual((z*np.exp(1j*math.pi/2)/z).imag,1)
if __name__=="__main__":unittest.main(verbosity=2)
