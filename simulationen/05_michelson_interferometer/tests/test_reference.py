"""Independent 50-digit geometric and phase reference checks."""
import sys,pathlib,math,itertools
from decimal import Decimal as D, localcontext
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import michelson_interferometer as m
with localcontext() as ctx:
    ctx.prec=60
    mx=0;mi=0;n=0
    for a,d,r,l,p in itertools.product((.2,.35,.8),(-120e-6,-25e-6,-1e-12,0,1e-12,25e-6,120e-6),(0,.003,.05,.12,.15),(380e-9,633e-9,780e-9),(-180,-30,0,90,180)):
        A,Dd,R,L,P=map(lambda x:D(str(x)),(a,d,r,l,p))
        ref=((A+Dd)**2+R*R).sqrt()-((A-Dd)**2+R*R).sqrt()
        calc=float(m.path_difference(r,a,d));err=abs(calc-float(ref));mx=max(mx,err)
        assert err<=max(1e-29,abs(float(ref))*8e-16)
        phase=float((ref/L+P/360)%1)
        ref_i=(1+math.cos(2*math.pi*phase))/2
        got=float(m.ring_curve(r,a,d,l,p));mi=max(mi,abs(got-ref_i))
        assert abs(got-ref_i)<2e-12 and -1e-15<=got<=1+1e-15
        n+=1
    print('Geometrie/Intensität',n,'Punkte; maximaler Wegfehler',mx,'m; Intensitätsfehler',mi)
    n=0
    for l,d0,k,frac in itertools.product((4e-3,8.575e-3,15e-3,380e-9,633e-9,780e-9),(-.003,0,.0012),range(-12,13),(0,.18,.85)):
        displacement=d0+math.copysign((abs(k)+frac)*l/2,k)
        N,e=m.last_equal_phase(displacement,d0,l)
        expected=0 if k==0 else k
        assert N==expected,(l,d0,k,frac,N)
        assert abs(e-(d0+k*l/2))<2e-17
        if N:assert abs(2*abs(e-d0)/abs(N)-l)<2e-17
        n+=1
    print('Messzyklen',n,'Fälle; Wellenlängenrekonstruktion exakt innerhalb 2e-17 m')
    rad=np.linspace(0,.15,201)
    for d in (1e-9,1e-6,120e-6):
        assert np.all(np.diff(m.path_difference(rad,.35,d))<0)
        np.testing.assert_allclose(m.path_difference(rad,.35,d),-m.path_difference(rad,.35,-d),rtol=1e-15)
    print('Monotonie, Umpolung und Grenzen bestanden')
