import os,sys,math,unittest,itertools
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from duenne_schichten import *
def characteristic(d,n0,n1,n2,lam,theta):
    # Independent characteristic-matrix solution with transmission power flux.
    u=n0*math.sin(math.radians(theta))
    q0=math.sqrt(n0*n0-u*u);q1=math.sqrt(n1*n1-u*u);q2=math.sqrt(n2*n2-u*u)
    beta=2*math.pi*d*q1/(lam*.001)
    m=np.array([[math.cos(beta),-1j*math.sin(beta)/q1],[-1j*q1*math.sin(beta),math.cos(beta)]],complex)
    bv=m@np.array([1,q2],complex);den=q0*bv[0]+bv[1]
    reflect=(q0*bv[0]-bv[1])/den;transmit=2*q0/den
    return abs(reflect)**2,q2/q0*abs(transmit)**2
class Test(unittest.TestCase):
    def test_matrix(self):
        for d,n0,n1,n2,lam,theta in itertools.product((0,.0916666667,.32,10),(1,1.5),(1,1.46,2.5),(1,1.8,2.5),(380,550,780),(0,20,40)):
            r,t,opd,v=response(d,n0,n1,n2,lam,theta);rr,tt=characteristic(d,n0,n1,n2,lam,theta)
            self.assertAlmostEqual(r,rr,places=11);self.assertAlmostEqual(t,tt,places=11)
            self.assertAlmostEqual(r+t,1,places=14);self.assertGreaterEqual(r,0);self.assertLessEqual(r,1)
    def test_zero_thickness(self):
        for n1 in (1,1.33,1.5,2.5):
            for mode in COHERENCE:
                r,t,*_=response(0,1,n1,1.5,550,0,50,mode);self.assertAlmostEqual(r,.04,places=12)
    def test_matched(self):
        for n in (1,1.33,1.5):
            for mode in COHERENCE:
                r,t,*_=response(2,n,n,n,550,40,50,mode);self.assertAlmostEqual(r,0);self.assertAlmostEqual(t,1)
    def test_quarter_wave(self):
        lam=550
        # sqrt(n0*n2) = 1.5, quarter wavelength optical thickness.
        r,t,*_=response(.55/(4*1.5),1,1.5,2.25,lam,0);self.assertLess(r,1e-14)
        # free-standing n=1.5: opposite reflection phase signs, quarter optical λ maximizes R.
        r,t,*_=response(.55/(4*1.5),1,1.5,1,lam,0);self.assertAlmostEqual(r,4*.04/(1+.04)**2)
        r,t,*_=response(.55/(2*1.5),1,1.5,1,lam,0);self.assertLess(r,1e-14)
    def test_phase_jumps(self):
        self.assertLess(optical(1,1.5,2,0)[2],0);self.assertLess(optical(1,1.5,2,0)[3],0)
        self.assertGreater(optical(1,1.5,1,0)[3],0)
        self.assertEqual(optical(1,1,1.5,0)[2],0)
    def test_coherence(self):
        # independent intensity series (first reflection + 100 successive internal bounces)
        a,b=.04,((1.5-2.25)/(1.5+2.25))**2
        expected=a+sum((1-a)**2*b*(a*b)**m for m in range(100))
        ri,ti,*_=response(10,1,1.5,2.25,550,0,.05,COHERENCE[2]);self.assertAlmostEqual(ri,expected)
        rf,tf,opd,v=response(10,1,1.5,2.25,550,0,.05,COHERENCE[1]);self.assertAlmostEqual(rf,ri);self.assertEqual(v,0)
        r,t,opd,v=response(.5,1,1.5,2.25,550,0,1.5,COHERENCE[1]);self.assertAlmostEqual(v,math.exp(-1))
        rc,*_=response(.5,1,1.5,2.25,550,0,1.5,COHERENCE[0]);self.assertAlmostEqual(r,rc*v+expected*(1-v))
    def test_opd(self):
        r,t,opd,v=response(.5,1,1.5,1,550,30)
        self.assertAlmostEqual(opd,1.5*math.sqrt(1-(1/3)**2))
    def test_no_tir(self):
        with self.assertRaises(ValueError):optical(1.5,1,1,60)
        # all supported angle/index extremes propagate
        optical(1.5,1,1,40)
    def test_colors(self):
        np.testing.assert_allclose(rgb_from_spectrum(np.ones_like(WL)),np.ones(3))
        np.testing.assert_allclose(rgb_from_spectrum(np.zeros_like(WL)),np.zeros(3))
        self.assertTrue(np.all((mono_rgb(550,np.array([0,.5,1]))>=0)&(mono_rgb(550,np.array([0,.5,1]))<=1)))
    def test_spectral_convergence(self):
        w=np.linspace(380,780,3201);c=cmf(w)
        for d in (1,5,10,15):
            for theta in (0,40):
                low,*_=response(d,1,2.5,1.8,WL,theta);hi,*_=response(d,1,2.5,1.8,w,theta)
                expect=gamma((hi@c)@M.T/(c.sum(axis=0)@M.T))
                np.testing.assert_allclose(rgb_from_spectrum(low),expect,atol=.003)
    def test_pattern(self):
        for p in PATTERNS:
            D,A=pattern_field(.5,40,2,p,11)
            self.assertTrue(np.all(D>=.5));self.assertTrue(np.all(A<=40))
            if p==PATTERNS[3]:self.assertEqual(A[5,5],0);self.assertAlmostEqual(A[0,5],40)
            elif p==PATTERNS[2]:self.assertEqual(D[5,5],.5);self.assertAlmostEqual(D[0,5],2.5)
            elif p==PATTERNS[1]:self.assertEqual(D[5,0],.5);self.assertAlmostEqual(D[5,-1],2.5)
if __name__=="__main__":unittest.main(verbosity=2)
