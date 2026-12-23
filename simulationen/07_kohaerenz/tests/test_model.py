import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from kohaerenz import *
n=0
def check(v,name):
 global n
 assert v,name
 n+=1;print("PASS",name)
for lam,d,a,L in [(400,.1,.5,.5),(550,.3,1,1.5),(750,1,3,3),(400,1,.5,3)]:
 one=lam*1e-3*a/d
 check(spatial_gamma(lam,d,a,0)==1,"Punktquelle")
 check(abs(spatial_gamma(lam,d,a,one))<1e-14,"erste Nullstelle")
 check(spatial_gamma(lam,d,a,1.5*one)<0,"sinc negativ: Phasenumkehr")
 check(abs(spatial_gamma(lam,d,a,4*one))<1e-14,"breite Quelle")
 x=np.linspace(-4,4,27)
 for s in [0,.5*one,1.0*one,1.5*one,5.3*one]:
  q=np.linspace(-s/2,s/2,12001)
  y=patterns(x[None,:],q[:,None],lam,d,a,L)
  m=np.trapezoid(y,q,axis=0)/s if s else y[0]
  check(np.allclose(m,spatial_mean(x,lam,d,a,s,L),atol=2e-7),"numerische Intensitätsintegration")
  check(np.all((m>=-1e-12)&(m<=2+1e-12)),"Intensität physikalisch begrenzt")
for lc in [2,10,30]:
 for d in [0,.25*lc,.5*lc,lc,2*lc,-.7*lc]:
  # Geometrischer unabhängiger Intervallschnitt
  overlap=max(0,min(lc,d+lc)-max(0,d))
  check(abs(temporal_gamma(d,lc)-overlap/lc)<1e-14,"Wellenzug-Intervallschnitt")
  ph=np.linspace(-math.pi,math.pi,10001);y=temporal_mean(ph,d,lc,550)
  check(abs((y.max()-y.min())/(y.max()+y.min())-overlap/lc)<1e-7,"Kontrast aus Extrema")
check(active_source(0,0)[0:2]==(1,0.),"Punktquelle: nur Mittelpunkt aktiv")
for k in range(9):
 i,q,f=active_source(2.4,k+.25)
 check(i==k%3 and q==(-1.2,0,1.2)[k%3] and abs(f-.25)<1e-14,"aktive Quellpunktfolge")
 check(abs(patterns(0,q,550,.3,1,1.5)-(1+math.cos(source_phase(550,.3,1,q))))<1e-14,"Phase am markierten Punkt P")
for lc,d in [(10,4),(10,0),(10,10),(10,20)]:
 for f in [0,.2,.4,.6,.8,.99]:
  pos,b1,b2=sample_packet(lc,d,f)
  check(b1==(0<=pos<=lc) and b2==(0<=pos-d<=lc),"Abtastung Wellenzug-Intervall")
print(n,"passed")
