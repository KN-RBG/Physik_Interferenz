import sys,math
from pathlib import Path
import numpy as np
from scipy.integrate import quad
sys.path.insert(0,str(Path(__file__).parent.parent))
import roentgenspektrum as m
checks=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s,flush=True)
# independent exact SI definitions; use SI Joule, Hz, metre then convert
h=6.62607015e-34;c=299792458;e=1.602176634e-19
max_err=0.;n=0
for ub in np.linspace(5,45,41):
  J=ub*1000*e
  l=h*c/J*1e12;f=J/h/1e18
  check("Grenzen "+str(int(ub)),np.allclose(m.limits(ub),(l,f),rtol=1e-14))
  for q in np.linspace(.001,1.3,101):
    Ej=q*J
    # shape energy fraction density transformed from Joule
    pJ=2*max(J-Ej,0)/J**2
    xs=[Ej/(1000*e),h*c/Ej*1e12,Ej/h/1e18]
    refs=[pJ*1000*e,pJ*h*c/(xs[1]*1e-12)**2*1e-12,pJ*h*1e18]
    for axis,x,r in zip(m.AXES,xs,refs):
        v=float(m.density(x,ub,axis));max_err=max(max_err,abs(v-r));n+=1
        assert math.isclose(v,r,rel_tol=1e-11,abs_tol=1e-13)
  for axis,bounds in zip(m.AXES,((0,ub),(l,math.inf),(0,f))):
    area=quad(lambda x:float(m.density(x,ub,axis)),*bounds,epsabs=2e-10)[0]
    assert abs(area-1)<1e-9,(axis,ub,area)
  hi=m.sample_grid(m.AXES[1],ub)[-1]
  area_visible=quad(lambda x:float(m.density(x,ub,m.AXES[1])),l,hi,epsabs=1e-10)[0]
  assert abs(area_visible-m.displayed_fraction(ub,m.AXES[1],hi))<1e-10
check("Independent SI densities / all three area integrals",max_err<1e-12)
print(n,"SI density values; max absolute error",max_err)
for mat,(edge,a,b) in m.MATERIALS.items():
    check(mat+" threshold below/at/above",m.line_positions(mat,edge-1e-8)==() and m.line_positions(mat,edge)==() and m.line_positions(mat,edge+1e-8)==(a,b))
    check(mat+" fixed positions independent of virtual energy",m.line_positions(mat,25)==m.line_positions(mat,45))
    K,L,M=m.shell_levels(mat);check(mat+" transition orientation and differences",K<L<M<0 and abs(L-K-a)<1e-12 and abs(M-K-b)<1e-12)
    for axis in m.AXES:
       check(mat+" axis round trip "+axis,np.allclose(m.to_energy(m.from_energy([a,b],axis),axis),[a,b]))
check("Energy above limit zero and wavelength below cutoff zero",m.density(46,45,m.AXES[0])==0 and m.density(10,45,m.AXES[1])==0)
check("Zero wavelength defined as zero density",m.density(0,25,m.AXES[1])==0)
print(len(checks),"Prüfgruppen bestanden")
