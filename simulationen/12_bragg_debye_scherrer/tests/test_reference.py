"""Independent direct geometric phase sums and order/measurement checks."""
import sys,pathlib,math,itertools,cmath
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import bragg_debye_scherrer as m
mx=0;n=0
for d,w,N,t in itertools.product((80,200,400),(50,154,250),(1,2,3,8,17,40),np.linspace(0,90,241)):
    delta=2*d*math.sin(math.radians(t));ph=2*math.pi*delta/w
    sr=math.fsum(math.cos(j*ph) for j in range(N));si=math.fsum(math.sin(j*ph) for j in range(N))
    ref=(sr*sr+si*si)/(N*N)
    got=float(m.intensity(t,d,w,N));mx=max(mx,abs(got-ref));assert -1e-14<=got<=1+1e-12 and abs(got-ref)<1e-12
    n+=1
print('Independent complex wave sums:',n,'cases, max intensity error',mx)
n=0
for d,w,k in itertools.product((80,100,200,400),(50,100,154,200,250),range(1,17)):
    t=m.glancing_angle(k,d,w)
    if k*w>2*d:assert t is None
    else:
        assert t is not None
        assert abs(2*d*math.sin(math.radians(t))-k*w)<2e-12
        assert abs(m.inferred_w(t,d,k)-w)<2e-12
        assert abs(m.inferred_d(t,w,k)-d)<2e-12
    n+=1
print('Order and inverse-measurement cases:',n)
n=0
for d,w in itertools.product((80,140,200,300,400),(50,100,154,200,250)):
    for i,di,th in m.powder_families(d,w):
        ref=d/math.sqrt(i)
        assert abs(di-ref)<1e-12
        if w>2*ref:assert th is None
        else:
            assert abs(2*ref*math.sin(math.radians(th))-w)<1e-12
            a=m.screen_ratio(2*th)
            if 2*th>=90-1e-10:assert a is None
            else:assert abs(math.atan(a)-math.radians(2*th))<1e-12
        n+=1
print('Powder family/cone/projection cases:',n)
# first zero nearest each peak in normalized phase variable, N large narrows main max
for N in (2,3,8,17,40):
    for k in (0,1,3):
        q=k+1/N;t=math.degrees(math.asin(q/16))
        assert float(m.intensity(t,400,50,N))<1e-25
print('15 independent first-zero checks; N-dependent narrowing passed')
