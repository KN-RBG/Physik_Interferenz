"""Independent adaptive complex quadrature and limiting cases."""
from pathlib import Path
import sys,importlib.util,math
import numpy as np
from scipy.integrate import quad
from scipy.special import hankel1
src=Path(__file__).resolve().parents[1]/'huygens_beugung.py'
spec=importlib.util.spec_from_file_location('if02',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
err=0.;cases=0
for lam in (.8,1.5,2.5):
 for ratio in (.25,1,3,6):
  b=lam*ratio;k=2*math.pi/lam
  for x in (.18*lam,.5*lam,2*lam,10*lam):
   for y in (0,b/2,b/2+.11*lam,2.3*lam):
    def kernel(eta):
     r=math.hypot(x,y-eta)
     return 1j*k*x/(2*r)*hankel1(1,k*r)
    exact=complex(quad(lambda q:kernel(q).real,-b/2,b/2,epsabs=1e-10,limit=300)[0],quad(lambda q:kernel(q).imag,-b/2,b/2,epsabs=1e-10,limit=300)[0]);actual=m.field(x,y,lam,b)
    err=max(err,abs(exact-actual));cases+=1
assert err<5e-5,err
print(f'OK {cases} independent adaptive quadrature cases, max absolute error {err:.5g}')
# Narrow slit: point-source kernel; far-field: weighted Fraunhofer sinc approximation.
errors=[]
for theta in (0,.2,.4,.7,1):
 x=250*math.cos(theta);y=250*math.sin(theta);b=.03;k=2*math.pi;R=250
 reference=b*1j*k/2*math.cos(theta)*hankel1(1,k*R);errors.append(abs(m.field(x,y,1,b)-reference)/abs(reference))
assert max(errors)<.002,max(errors)
print(f'OK narrow slit/point source, max relative deviation {max(errors):.5g}')
errors=[]
for theta in (0,.05,.1,.2,.3,.45,.6):
 r=2000;x=r*math.cos(theta);y=r*math.sin(theta);b=6
 reference=b*math.cos(theta)/math.sqrt(r)*np.exp(1j*(2*np.pi*r-np.pi/4))*np.sinc(b*math.sin(theta))
 errors.append(abs(m.field(x,y,1,b)-reference)/(b/math.sqrt(r)))
assert max(errors)<.015,max(errors)
print(f'OK weighted Fraunhofer envelope, max deviation relative central amplitude {max(errors):.5g}')
for lam in (.8,2.5):
 for ratio in (.25,6):
  x=np.linspace(.18*lam,20,45);y=np.linspace(-10,10,40);u=m.field(x[None,:],y[:,None],lam,lam*ratio);assert np.all(np.isfinite(u));assert np.max(abs(u))<2
print('OK finite stable grid, four parameter corners')
print('FINAL 4/4 bestanden')
