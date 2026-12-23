import os,sys,math,unittest,itertools
from decimal import Decimal,localcontext
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from gangunterschied import *
class Test(unittest.TestCase):
    def test_reference(self):
        for d,x,y in itertools.product((0,.01,1,2.4,4),(-4,-2,-.01,0,.01,2,4),(-3,-.001,0,.001,3)):
            with localcontext() as ctx:
                ctx.prec=45
                D,X,Y=map(lambda a:Decimal(str(a)),(d,x,y));r1=((X+D/2)**2+Y**2).sqrt();r2=((X-D/2)**2+Y**2).sqrt()
            s1,s2,delta=geometry(d,x,y)
            self.assertAlmostEqual(s1,float(r1),places=12);self.assertAlmostEqual(s2,float(r2),places=12)
            self.assertAlmostEqual(delta,float(r2-r1),places=12);self.assertLessEqual(abs(delta),d+1e-14)
    def test_axis(self):
        for d in (.1,1,2,4):
            for x in (-4,-d/2,d/2,4):
                _,_,delta=geometry(d,x,0)
                self.assertAlmostEqual(delta,d if x<0 else -d,places=13)
                self.assertEqual(equality(d,x,0),"left" if x<0 else "right")
            for x in (-d/4,0,d/4):
                _,_,delta=geometry(d,x,0);self.assertAlmostEqual(delta,-2*x)
                self.assertLess(abs(delta),d)
    def test_bisector(self):
        for d,y in itertools.product((.1,1,4),(-3,0,3)):
            a,b,delta=geometry(d,0,y);self.assertEqual(a,b);self.assertEqual(delta,0)
            self.assertEqual(equality(d,0,y),"bisector")
    def test_coincident(self):
        for x,y in itertools.product((-4,0,4),(-3,0,3)):
            a,b,delta=geometry(0,x,y);self.assertEqual(a,b);self.assertEqual(delta,0);self.assertEqual(equality(0,x,y),"coincident")
    def test_off_axis(self):
        for y in (.001,.02,.1,1,3):
            _,_,delta=geometry(2,3,y)
            self.assertLess(abs(delta),2);self.assertEqual(equality(2,3,y),"interior")
    def test_symmetry(self):
        for d,x,y in itertools.product((.1,2,4),(-4,-1,0,1,4),(-3,0,3)):
            a,b,delta=geometry(d,x,y);c,e,other=geometry(d,-x,y)
            self.assertAlmostEqual(a,e);self.assertAlmostEqual(b,c);self.assertAlmostEqual(delta,-other)
    def test_circle(self):
        for r in (.1,1,2.8):
            for phi in range(-180,181,15):
                x,y=circle_point(r,phi);self.assertAlmostEqual(math.hypot(x,y),r,places=13)
            for phi,x,y in [(0,r,0),(90,0,r),(-90,0,-r),(180,-r,0)]:
                self.assertEqual(circle_point(r,phi),(x,y))
    def test_presets(self):
        for d in (0,.1,2,4):
            for k in ("bisector","between","left","right"):
                x,y=preset(d,k);self.assertLessEqual(abs(x),4);self.assertLessEqual(abs(y),3)
                actual=equality(d,x,y)
                self.assertEqual(actual,"coincident" if d==0 else "interior" if k=="between" else k)
if __name__=="__main__":unittest.main(verbosity=2)
