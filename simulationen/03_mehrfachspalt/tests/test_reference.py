"""Independent complex-vector and quadrature reference; no GUI."""
import sys,math
from pathlib import Path
from dataclasses import replace
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent))
import mehrfachspalt as m
rng=np.random.default_rng(1807);refcount=0;worst=0.;worst_phase=0.;worst_en=0.
for micro in (False,True):
 for n in (1,2,3,4,5,10,20,100,200):
  for i in range(20):
   if micro:
    p=replace(m.MICROWAVE,n=n,g=rng.uniform(30,200),wave=rng.uniform(10,100),b=rng.uniform(1,20),single=bool(i%2))
    x=rng.uniform(-85,85,40);u=np.sin(np.deg2rad(x));wave=p.wave
   else:
    p=replace(m.DEFAULT,n=n,g=rng.uniform(.02,.5),wave=rng.uniform(380,780),a=rng.uniform(.1,10),b=rng.uniform(.001,.02),single=bool(i%2))
    x=rng.uniform(-199,199,40);u=x/np.hypot(x,p.a*1000);wave=p.wave*1e-6
   # Direct summation of equally spaced current aperture centres using
   # complex exponentials, plus Gauss-Legendre integral across one slit.
   arr=np.exp(2j*np.pi*u[:,None]*np.arange(n)[None,:]*p.g/wave).sum(axis=1)/n
   z,w=np.polynomial.legendre.leggauss(120)
   # For high |beta| optical cases use exact antiderivative (stable near zero).
   beta=np.pi*p.b*u/wave
   ae=np.where(abs(beta)>1e-10,np.sin(beta)/np.where(beta==0,1,beta),1)
   ok=np.abs(beta)<80
   integ=np.exp(1j*beta[ok,None]*z[None,:])@w/2
   worst_en=max(worst_en,float(np.max(abs(integ-ae[ok]),initial=0)))
   exact=abs(arr)**2*(ae**2 if p.single else 1)
   got=m.intensity(p,x)
   worst=max(worst,float(np.max(abs(exact-got))))
   for j,xx in enumerate(x):
    phase=m.phasors(p,xx)[-1];worst_phase=max(worst_phase,abs(phase-arr[j]))
   assert np.all(got>=0) and np.all(got<=1+1e-12)
   refcount+=len(x)
print('Independent complex aperture sum:',refcount,'points; max intensity error',worst,'phase',worst_phase,'quadrature',worst_en)
assert worst<1e-10 and worst_phase<2e-9 and worst_en<1e-11
checks=[]
def check(s,b):assert b,s;checks.append(s);print('OK',s)
check('N=1 without envelope constant',np.all(m.intensity(replace(m.DEFAULT,n=1),[-60,0,60])==1))
check('Central maximum exact',all(m.intensity(replace(m.DEFAULT,n=n,single=True),0)==1 for n in (1,2,5,20,100,200)))
p=replace(m.DEFAULT,single=True,envelope=True,lo=1,hi=2)
x=m.samples(p);check('ROI normalization no above envelope',np.max(m.intensity(p,x)-m.factors(p,x)[1])<1e-12 and max(m.intensity(p,x))<1)
p=replace(m.DEFAULT,n=200);x=m.samples(p);ks,xk=m.orders(p)
check('N=200 principal maxima present, sample spacing resolves zeros',np.max(np.diff(m.qvalue(p,x)))<1/(31*p.n) and all(np.min(abs(x-y))<1e-8 for y in xk))
check('N=200 all main peaks unity',np.allclose(m.intensity(p,xk),1,atol=1e-12))
p=replace(m.DEFAULT,n=4,single=True);q=np.array([.25,.5,.75,1,4]);xx=m.coordinate(p,np.arcsin(q*m.wavelength_mm(p)/p.g))
check('N−1 minima, next peak, lost order 4',np.all(m.intensity(p,xx[[0,1,2,4]])<1e-25) and m.intensity(p,xx[3])>.8)
check('Missing orders formula',np.array_equal(m.missing(p,np.arange(-8,9)),np.isin(np.arange(-8,9),[-8,-4,4,8])))
p=m.MICROWAVE;k,xk=m.orders(p)
check('Exact angle relation',np.allclose(np.sin(np.deg2rad(xk)),k*p.wave/p.g))
check('Measure wavelength exact at nonzero maxima',all(abs(m.measured_lambda(p,x,k)-p.wave)<1e-12 for k,x in zip(k,xk) if k))
p=replace(m.DEFAULT,b=.2,g=.2,single=True)
check('Contiguous apertures equivalence to one aperture width N*g',np.allclose(m.intensity(p,np.linspace(-60,60,101)),np.sinc(p.n*m.qvalue(p,np.linspace(-60,60,101)))**2,atol=1e-12))
for p in (replace(m.DEFAULT,b=.3),replace(m.DEFAULT,n=0),replace(m.DEFAULT,wave=float('nan')),replace(m.DEFAULT,lo=80),replace(m.MICROWAVE,hi=90)):
 try:m.validate(p);raise AssertionError('invalid passed')
 except ValueError:pass
check('Invalid parameters rejected',True)
print(len(checks),'edge-case checks passed')
