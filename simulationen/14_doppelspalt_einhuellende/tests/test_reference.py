from pathlib import Path
from dataclasses import replace
import sys,math
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent))
import doppelspalt_einhuellende as m
rng=np.random.default_rng(42);n=0;worst=0.;worstfield=0.
z,w=np.polynomial.legendre.leggauss(120)
for i in range(240):
    b=rng.uniform(5,80);g=rng.uniform(max(20,b),240);p=m.Parameters(b,g,rng.uniform(.2,5),rng.uniform(380,780),rng.uniform(1,20))
    x=rng.uniform(-p.xmax,p.xmax,41);s=x/np.hypot(x,p.a*100);wave=p.wave*.001
    # Independent integration over displaced apertures; Gaussian quadrature.
    beta=np.pi*b*s/wave
    qa=np.sum(np.exp(1j*beta[:,None]*z[None,:])*w[None,:],axis=1)/2
    ex1=.5*qa*np.exp(1j*np.pi*g*s/wave);ex2=.5*qa*np.exp(-1j*np.pi*g*s/wave)
    got1,got2=m.fields(p,x);ok=np.abs(beta)<80
    worstfield=max(worstfield,float(np.max(abs(ex1[ok]-got1[ok]),initial=0)),float(np.max(abs(ex2[ok]-got2[ok]),initial=0)))
    ref=np.array([abs(ex1)**2,abs(ex2)**2,abs(ex1)**2+abs(ex2)**2,(abs(ex1)+abs(ex2))**2,abs(ex1+ex2)**2])
    got=np.array(m.intensities(p,x))
    err=np.max(abs(got[:,ok]-ref[:,ok]),initial=0);worst=max(worst,float(err));n+=int(np.sum(ok));assert err<1e-10
    assert np.all(got>=0) and np.all(got[-1]<=got[-2]+1e-12)
assert worstfield<1e-10
print(n,"independent complex/quadrature positions; max I error",worst,"field",worstfield)
checks=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s)
check("Central normalization exact 1/4 + 1/4, incoherent 1/2, coherent 1",m.intensities(m.DEFAULT,0)==(.25,.25,.5,1.,1.))
for b,g in [(10,100),(20,100),(40,100),(20,130),(20,40),(20,20),(31,101),(17,80)]:
    p=replace(m.DEFAULT,b=b,g=g,xmax=20)
    smax=float(m.sine(p,p.xmax));expected=sum(abs(k)<g/b-1e-10 and abs(k*m.lam(p)/g)<=smax for k in range(-1000,1001))
    check(f"Strict main-lobe count {b}/{g}",m.principal_count(p)==expected)
    k,x,exact,weak=m.orders(p);z=k*b/g
    check("Missing/weak classification",np.allclose(m.intensities(p,x)[-1][exact],0,atol=1e-20) and not np.any(exact&weak))
p=replace(m.DEFAULT,b=20,g=100)
k,x,ex,we=m.orders(p);check("Missing order 5 exactly",5 in k[ex] and np.all(m.intensities(p,x[ex])[-1]==0))
p=replace(m.DEFAULT,b=20.1,g=100)
k,x,ex,we=m.orders(p);check("Near suppression not marked exact",5 in k[we] and 5 not in k[ex])
p=replace(m.DEFAULT,b=80,g=240,a=.2,wave=380,xmax=20)
x=m.samples(p);q=m.sine(p,x)*p.g/m.lam(p);check("Adaptive sampling < 1/47 order",np.max(np.diff(q))<1/47)
for mode,p in zip(m.MODES,(m.DEFAULT,m.DISTANCE)):
    lo,hi=m.sweep_range(p,mode);key='b' if mode==m.MODES[0] else 'g'
    check(mode+" smooth endpoints",abs(getattr(m.sweep_value(p,mode,0),key)-lo)<1e-12 and abs(getattr(m.sweep_value(p,mode,.5),key)-hi)<1e-12 and abs(getattr(m.sweep_value(p,mode,1),key)-lo)<1e-12)
    check(mode+" valid across cycle",all(m.validate(m.sweep_value(p,mode,phase)) for phase in np.linspace(0,1,71)))
check("Exact sin inverse",np.allclose(m.position(m.DEFAULT,m.sine(m.DEFAULT,[-6,0,6])),[-6,0,6]))
try:m.validate(replace(m.DEFAULT,b=80,g=20));raise AssertionError
except ValueError:pass
check("Invalid geometry rejected",True)
print(len(checks),"edge-case groups passed")
