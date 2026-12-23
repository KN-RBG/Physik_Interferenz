import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lichtpolarisation import *
n=0
def check(v,name):
 global n
 assert v,name
 n+=1;print("PASS",name)
for p in [0,1,45,90,127,180]:
 check(chain(1,p,0,0)[1][-1]==.5,"Einzelfolie winkelunabhängig")
for p in [0,30,90,179]:
 for m in [0,30,45,90,170]:
  for a in [0,45,90,175]:
   # Unabhängiges Jones-Matrix-Modell für inkohärente orthogonale Eingangskomponenten.
   M=np.eye(2)/2
   for angle in [p,m,a]:
    q=math.radians(angle);P=np.array([[math.cos(q)**2,math.cos(q)*math.sin(q)],[math.cos(q)*math.sin(q),math.sin(q)**2]])
    M=P@M@P
   power=np.trace(M);angles,vals=chain(3,p,m,a)
   check(abs(power-vals[-1])<1e-14,"Jones-Kohärenzmatrix 3 Folien")
   check(all(v>=-1e-14 and v<=u+1e-14 for u,v in zip(vals,vals[1:])),"Absorption: Monotonie")
check(abs(chain(2,0,0,90)[1][-1])<1e-30,"gekreuzt dunkel")
check(abs(chain(3,0,45,90)[1][-1]-.125)<1e-14,"45 Grad zwischen gekreuzten")
check(abs(chain(2,0,0,0)[1][-1]-.5)<1e-14,"parallel")
for l in [.1,1,2]:
 for c in [0,.2,.5]:
  r=66.5*l*c
  check(abs(rotation(l,c)-r)<1e-14,"Drehwinkel")
  for a in [0,90,90+r,180]:
   e=np.array([math.cos(math.radians(r)),math.sin(math.radians(r))]);v=np.array([math.cos(math.radians(a)),math.sin(math.radians(a))])
   check(abs(sugar_chain(0,a,l,c)[1][-1]-.5*float(e@v)**2)<1e-14,"Zucker: Vektorprojektion")
for b in range(0,180,10):
 v=vec(b);x,y=project(0,*v)
 check(abs(((angle_at(x,y)-b+90)%180)-90)<1e-9,"Mauswinkel Inversion")
for angles in [[0,135,90],[170,5,45],[20,110,15],[0,45,90]]:
 amps=signed_fields(angles)
 P=np.array(vec(angles[0]))/math.sqrt(2)
 for j,a in enumerate(angles):
  if j:P=vec(a)*float(P@vec(a))
  check(np.allclose(amps[j]*vec(a),P,atol=1e-14),"signierte Vektorprojektion")
for a in [0,90,170]:
 angles,p=sugar_chain(20,a,1,.2);amps=signed_fields(angles,True)
 check(np.allclose(np.array(amps)**2,p[1:],atol=1e-14),"Feldamplituden Zucker")
print(n,"passed")
