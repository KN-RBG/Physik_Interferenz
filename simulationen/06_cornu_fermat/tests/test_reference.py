"""Independent optical path, Fermat and phasor reference tests."""
import sys,pathlib,random,math
from dataclasses import replace
import numpy as np
from scipy.optimize import brentq,minimize_scalar
from scipy.integrate import quad
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import cornu_fermat as m
rng=random.Random(606)
cases=[]
for mode in range(3):
 for a,b in ((2,2),(2,15),(15,2),(15,15),(6,8)):
  for yq,yz in ((-5,5),(5,-5),(0,0),(-2,3)):
   for n1,n2 in ((1,1),(1,1.5),(2,1)):
    cases.append(m.Params(a=a,b=b,yq=yq,yz=yz,n1=n1,n2=n2,mode=mode))
for i in range(200):
 cases.append(m.Params(a=rng.uniform(2,15),b=rng.uniform(2,15),yq=rng.uniform(-5,5),yz=rng.uniform(-5,5),center=rng.uniform(-6,6),width=rng.uniform(.2,12),N=rng.randint(81,1001),lam=rng.uniform(.05,1),n1=rng.uniform(1,2),n2=rng.uniform(1,2.5),mode=rng.randrange(3)))
mx_station=mx_opl=mx_sum=mx_gap=0.;passn=0
for p in cases:
 n1,n2=p.media
 # Independent direct scalar length and derivative using Pythagoras.
 opl=lambda y:n1*math.sqrt(p.a*p.a+(y-p.yq)**2)+n2*math.sqrt(p.b*p.b+(y-p.yz)**2)
 derivative=lambda y:n1*(y-p.yq)/math.sqrt(p.a*p.a+(y-p.yq)**2)+n2*(y-p.yz)/math.sqrt(p.b*p.b+(y-p.yz)**2)
 root=brentq(derivative,-20,20,xtol=1e-13)
 y0,y,dl,ph,z,c=m.paths(p)
 err=abs(y0-root);mx_station=max(mx_station,err)
 want=np.array([opl(x)-opl(root) for x in y]);mx_opl=max(mx_opl,float(np.max(abs(want-dl))))
 exp=(p.width/p.N/m.W_REF)*sum(complex(math.cos(2*math.pi*v/p.lam),math.sin(2*math.pi*v/p.lam)) for v in want)
 mx_sum=max(mx_sum,abs(exp-c[-1]))
 step=float(np.max(abs(np.diff(ph)))) if len(ph)>1 else 0
 mx_gap=max(mx_gap,step-m.gap_bound(p))
 assert err<1e-10 and np.max(abs(want-dl))<1e-12 and abs(exp-c[-1])<1e-11
 assert abs(derivative(y0))<1e-12 and step<=m.gap_bound(p)+1e-11
 assert np.all(dl>=0) and abs(c[-1])<=p.width/m.W_REF+1e-12
 passn+=1
# Midpoint convergence toward independently integrated complex field (high sampling).
qtests=0;worst=0.
for mode in range(3):
 for w in (.2,1,5,10):
  p=m.Params(mode=mode,width=w,N=1001,lam=.3)
  y0,y,dl,ph,z,c=m.paths(p)
  n1,n2=p.media
  optical=lambda u:n1*math.hypot(p.a,u-p.yq)+n2*math.hypot(p.b,u-p.yz)
  ref=lambda u:2*math.pi*(optical(u)-optical(y0))/p.lam
  exact=(quad(lambda u:math.cos(ref(u)),p.left,p.right,epsabs=1e-11)[0]+1j*quad(lambda u:math.sin(ref(u)),p.left,p.right,epsabs=1e-11)[0])/m.W_REF
  err=abs(c[-1]-exact);worst=max(worst,err);assert err<5e-5;qtests+=1
print(f'FINAL {passn}/{len(cases)} independent geometry/phase/sum; max station {mx_station:g} cm; max Δℓ {mx_opl:g} cm; max complex sum {mx_sum:g}')
print(f'FINAL {qtests}/{qtests} independent continuum quadrature; max absolute normed amplitude error {worst:g}')
