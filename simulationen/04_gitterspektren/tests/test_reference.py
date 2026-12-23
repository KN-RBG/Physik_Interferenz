"""Independent direct phasor sum, Fourier primitive, exact geometry and Rayleigh."""
import pathlib,sys,importlib.util,math
import numpy as np
from scipy.integrate import quad
p=pathlib.Path(__file__).resolve().parents[1]/'gitterspektren.py'
spec=importlib.util.spec_from_file_location('if04',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
err=0;cnt=0
for N in (2,3,7,33,300,2000):
 for q in np.concatenate((np.linspace(-2,3,91),1+np.linspace(-2,2,101)/N)):
  ref=abs(np.mean(np.exp(2j*np.pi*q*np.arange(N))))**2
  err=max(err,abs(m.grating(q,N)-ref));cnt+=1
assert err<2e-11
print(f'OK {cnt} direct phasor cases; max {err:.5g}')
err=0;cnt=0
for N in (2,3,20,300,2000):
 j=np.arange(1,N,dtype=float)
 def F(q):return q/N+np.sum((N-j)/(np.pi*j*N*N)*np.sin(2*np.pi*j*q))
 for q in (-2.03,-.00015,0,.001,.025,.5,1.00001,2.1,7.99):
  for d in (.001,.02,.1):
   exact=(F(q+d)-F(q))/d;v=m.bin_average(q,q+d,N);err=max(err,abs(exact-v));cnt+=1
assert err<.001,err
print(f'OK {cnt} analytic Fourier bin-average cases; max {err:.5g}')
cnt=0
for density in (100,450,600,1200):
 for w in (380,577,780):
  for k in range(-25,26):
   for a in (.25,2):
    g=1e6/density;s=k*w/g;q=m.position(g,w,k,a)
    if abs(s)>=1:assert q is None
    else:
     alpha,x=q;assert abs(math.sin(math.radians(alpha))-s)<1e-12;assert abs(x-a*s/math.sqrt(1-s*s))<1e-11
    cnt+=1
print(f'OK {cnt} exact screen-coordinate cases incl. forbidden orders')
cnt=0
for N in (2,33,300,2000):
 for k in (1,2,5):
  p=m.Params(density=100,N=N,order=k,lam=500,delta=500/(k*N) if 500/(k*N)<=50 else 50)
  if p.delta==500/(k*N):
   q=k*(p.lam+p.delta)/p.lam
   assert abs(m.grating(q,N))<1e-18
  v,i,j,t=m.resolution(p);assert np.nanmax(i)>.999999 and np.nanmax(j)>.999999;assert len(v)>1000;cnt+=1
print(f'OK {cnt} adaptive two-peak/Rayleigh cases')
for mode in ('white','hg','pair'):
 for N in (2,2000):
  p=m.Params(mode=mode,N=N,density=100);x,I,rgb=m.screen(p,401)
  assert np.all(np.isfinite(I)) and np.all(I>=-1e-12);assert np.allclose(I,I[::-1],atol=2e-12);assert np.allclose(rgb,rgb[::-1],atol=2e-12);assert I[200]>0
print('OK 6 stable additive spectra, symmetry incl. high N')
print('FINAL 5/5 bestanden')
