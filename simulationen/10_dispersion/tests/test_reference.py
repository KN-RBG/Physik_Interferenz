"""Independent vector refraction and scalar grating references, including total reflection."""
import sys,pathlib,random,math
from dataclasses import replace
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import dispersion as m
rng=random.Random(1010)
cases=[]
for A in (20,50,65):
 for inc in (0,25,40,75):
  for nref in (1.3,1.52,1.8):
   for B in (0,.012,.02):
    for lam in (380,550,750):
     for g,order in ((.5,1),(.75,1),(1.8,-2),(4,0)):cases.append(m.Params(A=A,inc=inc,nref=nref,B=B,lam=lam,g=g,m=order))
for _ in range(250):
 cases.append(m.Params(A=rng.uniform(20,65),inc=rng.uniform(0,75),nref=rng.uniform(1.3,1.8),B=rng.uniform(0,.02),lam=rng.uniform(380,750),g=rng.uniform(.5,4),m=rng.randint(-3,3),disperse=bool(rng.randrange(2))))
# Tangential wavevector is continuous. Vector reference avoids scalar prism-angle formulas.
def refract(v,normal,n1,n2):
 tangent=v-np.dot(v,normal)*normal; tang=(n1/n2)*tangent; q=np.dot(tang,tang)
 return None if q>1+1e-12 else tang+math.sqrt(max(0,1-q))*normal
passn=tir=valid=invalid=0;max_vec=max_snell=max_geom=0.
for p in cases:
 w=p.lam;n=p.nref+(p.B if p.disperse else 0)*((1000/w)**2-(1000/550)**2)
 nn,c,wl,f=m.medium(p,w);assert abs(nn-n)<1e-12 and abs(c*n-m.C0)<1e-6 and abs(wl*n-w)<1e-10 and abs(f*w*1e-9-m.C0)<1e-6
 i=math.radians(p.inc);A=math.radians(p.A);v=np.array([math.cos(i),math.sin(i)]);norm=np.array([math.cos(A),math.sin(A)])
 vin=refract(v,np.array([1.,0.]),1,n);vout=refract(vin,norm,n,1)
 tr=m.geometry(p,w);r,r2,e,delta,ok=m.prism_angles(p,w)
 assert bool(ok)==(vout is not None)==tr['transmitted']
 max_vec=max(max_vec,float(np.linalg.norm(vin-tr['dir_in'])))
 # independent plane residual and correct next boundary.
 err=abs(np.dot(norm,tr['exit']-np.array([0,m.H])));max_geom=max(max_geom,err);assert err<1e-12
 assert np.linalg.norm(np.cross(np.r_[tr['exit'],0],np.r_[vin,0]))<1e-12
 assert abs(np.linalg.norm(tr['dir_out'])-1)<1e-12
 if vout is None:
  tir+=1;target=vin-2*np.dot(vin,norm)*norm;assert math.isnan(e) and math.isnan(delta)
  end=tr['end'];assert abs(end[0])<1e-10 or abs(end[1]+m.H)<1e-10
  assert -1e-10<=end[0]<=tr['vertices'][2,0]+1e-10 and -m.H-1e-10<=end[1]<=m.H+1e-10
 else:
  target=vout
  d=i-math.atan2(vout[1],vout[0]);assert abs(d-delta)<1e-9
  max_snell=max(max_snell,abs(n*math.sin(r2)-math.sin(e)))
 max_vec=max(max_vec,float(np.linalg.norm(target-tr['dir_out'])));assert max_vec<1e-9
 s=p.m*w/(p.g*1000);theta,good=m.grating_angle(p,w)
 if abs(s)<=1+1e-12:valid+=1;assert good and abs(math.sin(theta)-s)<1e-12
 else:invalid+=1;assert not good and math.isnan(theta)
 passn+=1
# Exact transitions, minimum-deviation, ordering and wavelength independence.
edges=0
for n in (1.3,1.52,1.8):
 for A in (20,40,50):
  a=math.radians(A);inc=math.asin(n*math.sin(a/2))
  p=m.Params(nref=n,A=A,inc=math.degrees(inc),disperse=False)
  r,r2,e,delta,ok=m.prism_angles(p,550);assert ok and abs(r-a/2)<1e-12 and abs(r2-a/2)<1e-12 and abs(e-inc)<1e-12;edges+=1
for order in (-2,-1,1,2):
 p=m.Params(g=abs(order)*.55,m=order);th,edge_ok=m.grating_angle(p,550);assert edge_ok and abs(abs(th)-math.pi/2)<1e-8;assert not m.grating_angle(p,550.01)[1];assert m.grating_angle(p,549.99)[1];edges+=1
for mode in (False,True):
 p=m.Params(disperse=mode);v=m.prism_angles(p,[400,550,700])[3]
 assert (v[0]>v[1]>v[2]) if mode else abs(v[0]-v[2])<1e-12;edges+=1
print(f'FINAL {passn}/{len(cases)} independent cases, {tir} TIR, {valid} grating valid, {invalid} invalid; max direction {max_vec:g}, plane residual {max_geom:g}, Snell residual {max_snell:g}')
print(f'FINAL {edges}/{edges} special transition and minimum-angle cases')
