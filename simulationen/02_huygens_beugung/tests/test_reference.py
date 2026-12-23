"""Independent adaptive complex quadrature and limiting cases."""
from pathlib import Path
import sys,importlib.util,math
import numpy as np
from scipy.integrate import quad
from scipy.special import hankel1, roots_legendre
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
args=np.unique(np.r_[np.geomspace(.01,500,5000),np.linspace(11.9,12.1,1001),np.linspace(1.13,250,2000)])
ref=hankel1(1,args);actual=m.hankel1_order1(args);absolute=np.max(np.abs(actual-ref));relative=np.max(np.abs(actual-ref)/np.abs(ref))
assert absolute<2e-8 and relative<2e-8,(absolute,relative)
print(f'OK {len(args)} independent Hankel values; max absolute {absolute:.5g}, relative {relative:.5g}')
ne=0;we=0
for n in (48,144,360,2400):
 x,w=m.nodes(n);refx,refw=roots_legendre(n);ne=max(ne,np.max(abs(x-refx)));we=max(we,np.max(abs(w-refw)));assert abs(w.sum()-2)<1e-12
assert ne<1e-12 and we<1e-10
print(f'OK Gaussian quadrature nodes and weights, max {ne:.5g}, {we:.5g}')
err=0.;cases=0
for lam in (.8,2.5):
 for ratio,g in ((.25,.25),(.25,2.5),(1,3),(3,3),(2,5)):
  p=m.Params(mode="double",lam=lam,ratio=ratio,distance=g)
  for x in (.18*lam,.8*lam,10*lam):
   for y in (0,.4*lam,p.g/2,4.0):
    k=2*np.pi/lam
    def integrand(eta):
     r=math.hypot(x,y-eta)
     return 1j*k*x/(2*r)*hankel1(1,k*r)
    exact=0j
    # Deliberately use both requested intervals even if touching.
    for center in (-p.g/2,p.g/2):
     lo,hi=center-p.b/2,center+p.b/2
     exact+=complex(quad(lambda q:integrand(q).real,lo,hi,epsabs=1e-10,limit=300)[0],quad(lambda q:integrand(q).imag,lo,hi,epsabs=1e-10,limit=300)[0])
    err=max(err,abs(exact-m.field_apertures(x,y,p)));cases+=1
assert err<5e-5,err
print(f'OK {cases} independent coherent double-aperture integrals incl. touching, max {err:.5g}')
# At large x, narrow coherent double slit yields cos interference in far field.
p=m.Params(mode="double",lam=1,ratio=.25,distance=4)
R=500
theta=math.asin(p.lam/(2*p.g));x=R*math.cos(theta);y=R*math.sin(theta)
assert abs(m.field_apertures(x,y,p))<.025*abs(m.field_apertures(R,0,p))
print('OK narrow double slit far-field minimum at g sin θ=λ/2')
print('FINAL 8/8 bestanden')
