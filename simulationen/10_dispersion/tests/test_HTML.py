import pathlib,sys,importlib.util,math,random,json,hashlib,os
import numpy as np
from playwright.sync_api import sync_playwright
base=pathlib.Path(__file__).resolve().parents[1];source=base.parent/'10/dispersion.py'
if not source.exists():source=base/'dispersion.py'
spec=importlib.util.spec_from_file_location('reference10',source);ref=importlib.util.module_from_spec(spec);sys.modules['reference10']=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[]
def check(n,v,d=''):results.append({'name':n,'passed':bool(v),'detail':str(d)});print('OK' if v else 'FAIL',n,d,flush=True)
def near(a,b,rtol=1e-10,atol=1e-12):return np.allclose(a,b,rtol=rtol,atol=atol)
def new(b,w,h,dpr):
 c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=c.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto((base/'simulation.html').as_uri());pg.wait_for_timeout(100);return c,pg
def state(pg):return pg.evaluate('({p,current})')
def field(pg,k,v):pg.locator('#'+k+'-field').fill(str(v));pg.locator('#'+k+'-field').press('Enter')
def slider(pg,k,v):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',v)
def shot(pg,n):pg.wait_for_timeout(100);pg.screenshot(path=str(base/'tests'/n),full_page=True,scale='css')
def refraction(v,normal,n1,n2):
 tangent=(v-np.dot(v,normal)*normal)*n1/n2;q=np.dot(tangent,tangent);return None if q>1+1e-12 else tangent+math.sqrt(max(0,1-q))*normal
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 c,pg=new(b,1366,768,1);default=state(pg)
 check('Freigegebener Python-SHA',hashlib.sha256(source.read_bytes()).hexdigest()=='6b39544d41796fe11d6a332c271a5b5f01ae2dfe2b4fd925ff24f4f86baabf8c')
 check('Offline-Start, vier Diagramme',pg.locator('svg').count()==4 and default['current']['pa']['ok'] and default['current']['ga']['ok'])
 check('Prisma blau, Gitter rot stärker',pg.evaluate('prism(p,380).delta>prism(p,750).delta && grating(p,380).theta<grating(p,750).theta'))
 shot(pg,'IF10_HTML_Start_1366x768.png')
 for k,v,w in [('lam','430',430),('nref','1,55',1.55),('B','0,015',.015),('A','45',45),('inc','42',42),('g','2,25',2.25),('m','−2',-2)]:
  field(pg,k,v);check('Zahleingabe '+k,near(state(pg)['p'][k],w))
 prev=state(pg)
 for k,v in [('m','1,5'),('lam','0'),('B','NaN')]:
  field(pg,k,v);check('Ungültiger Wert abgelehnt '+k,state(pg)==prev)
 for k,v in [('lam',650),('nref',1.52),('B',.012),('A',50),('inc',40),('g',1.8),('m',1)]:
  slider(pg,k,v);check('Slider '+k,near(state(pg)['p'][k],v))
 cur=state(pg);check('Ausgewählte Medienwerte exakt',near(cur['current']['md'],ref.medium(ref.Params(**cur['p']),cur['p']['lam'])))
 shot(pg,'IF10_HTML_Rot_1366x768.png')
 pg.locator('#disperse').uncheck();check('Dispersion aus und B gesperrt: Prismaweiß, Gitterfarben',not state(pg)['p']['disperse'] and pg.locator('#B-field').is_disabled() and pg.locator('[data-role=prism-white]').count()==1 and pg.locator('[data-role=grating-band]').count()>0);shot(pg,'IF10_HTML_Konstant_1366x768.png')
 pg.locator('#disperse').check();check('Dispersion wieder an und B erhalten',state(pg)['p']['B']==.012 and not pg.locator('#B-field').is_disabled())
 field(pg,'m','0');check('Gitterordnung null: weiß und Winkel null',state(pg)['current']['ga']['theta']==0 and pg.locator('[data-role=grating-white]').count()==1);shot(pg,'IF10_HTML_Nullordnung_1366x768.png')
 field(pg,'m','3');field(pg,'g','0,5');check('Keine vorhandene Ordnung, kein erfundener Strahl',not state(pg)['current']['ga']['ok'] and pg.locator('[data-role=selected-order]').count()==0)
 field(pg,'A','65');field(pg,'inc','0');check('Totalreflexion: tatsächlicher reflektierter Weg, kein Austritt',not state(pg)['current']['pa']['ok'] and pg.locator('[data-role=selected-reflected]').count()==1 and pg.locator('[data-role=selected-transmitted]').count()==0);shot(pg,'IF10_HTML_Totalreflexion_1366x768.png')
 pg.locator('#reset').click();check('Vollständiger Reset',state(pg)==default)
 pg.locator('#minDev').click();a=state(pg)['current']['pa'];check('Minimum-Preset 550 nm',near(a['r'],a['r2']) and near(a['e'],math.radians(state(pg)['p']['inc'])))
 pos=pg.evaluate('()=>{let a=document.querySelector("#A")._coord;return {x:a.left+(420-a.x0)/(a.x1-a.x0)*(a.right-a.left),y:(a.top+a.bottom)/2}}')
 pg.locator('#A').click(position=pos);check('Echter Maus-Klick auf Winkelplot',near(state(pg)['p']['lam'],420,atol=2))
 pg.locator('#reset').click()
 rng=random.Random(1010);cases=[ref.Params(A=A,inc=i,nref=n,B=B,lam=l,g=g,m=o) for A in (20,50,65) for i in (0,25,40,75) for n in (1.3,1.52,1.8) for B in (0,.012,.02) for l in (380,550,750) for g,o in ((.5,1),(.75,1),(1.8,-2),(4,0))]
 cases.extend(ref.Params(A=rng.uniform(20,65),inc=rng.uniform(0,75),nref=rng.uniform(1.3,1.8),B=rng.uniform(0,.02),lam=rng.uniform(380,750),g=rng.uniform(.5,4),m=rng.randint(-3,3),disperse=bool(rng.randrange(2))) for _ in range(250))
 inp=[vars(q) for q in cases];actual=pg.evaluate('a=>a.map(q=>({md:medium(q,q.lam),pa:prism(q,q.lam),ga:grating(q,q.lam),tr:geometry(q,q.lam)}))',inp)
 par=ind=tir=valid=invalid=0;mx=0
 for q,a in zip(cases,actual):
  r,r2,e,d,ok=ref.prism_angles(q,q.lam);theta,gok=ref.grating_angle(q,q.lam);tr=ref.geometry(q,q.lam)
  pp=a['pa'];gg=a['ga'];tt=a['tr']
  par+=int(near(a['md'],ref.medium(q,q.lam)) and near([pp['r'],pp['r2']],[r,r2]) and pp['ok']==bool(ok) and (near([pp['e'],pp['delta']],[e,d]) if ok else pp['e'] is None and pp['delta'] is None) and gg['ok']==bool(gok) and (near(gg['theta'],theta) if gok else gg['theta'] is None) and all(near(tt[k],tr[k]) for k in ('vertices','entry','start','exit','end','dir_in','dir_out','normal')) and tt['transmitted']==bool(tr['transmitted']))
  n=q.nref+(q.B if q.disperse else 0)*((1000/q.lam)**2-(1000/550)**2);i=math.radians(q.inc);A=math.radians(q.A);v=np.array([math.cos(i),math.sin(i)]);norm=np.array([math.cos(A),math.sin(A)]);vin=refraction(v,np.array([1.,0.]),1,n);vout=refraction(vin,norm,n,1)
  if vout is None:tir+=1;target=vin-2*np.dot(vin,norm)*norm
  else:target=vout
  err=np.linalg.norm(target-tt['dir_out']);mx=max(mx,float(err));s=q.m*q.lam/(q.g*1000)
  if abs(s)<=1+1e-12:valid+=1;gv=gg['ok'] and abs(math.sin(gg['theta'])-s)<1e-12
  else:invalid+=1;gv=not gg['ok'] and gg['theta'] is None
  independent=near(a['md'][0],n) and near(a['md'][1]*n,ref.C0) and near(a['md'][2]*n,q.lam) and err<1e-9 and pp['ok']==(vout is not None) and abs(np.dot(norm,np.array(tt['exit'])-np.array([0,ref.H])))<1e-12 and gv
  if vout is None:independent=independent and (abs(tt['end'][0])<1e-10 or abs(tt['end'][1]+ref.H)<1e-10)
  ind+=int(independent)
 check(f'Python-Parität {par}/{len(cases)}',par==len(cases))
 check(f'Unabhängige Vektor-Snell-/Gitterfälle {ind}/{len(cases)}',ind==len(cases),f'{tir} TIR, {valid} gültig/{invalid} ungültig, max Richtung {mx:g}')
 edges=[]
 for n in (1.3,1.52,1.8):
  for A in (20,40,50):
   a=math.radians(A);inc=math.asin(n*math.sin(a/2));q=ref.Params(nref=n,A=A,inc=math.degrees(inc),disperse=False);edges.append(('min',vars(q),inc,a))
 for order in (-2,-1,1,2):edges.append(('edge',vars(ref.Params(g=abs(order)*.55,m=order)),0,0))
 for mode in (False,True):edges.append(('disp',vars(ref.Params(disperse=mode)),0,0))
 e=pg.evaluate('a=>a.map(([mode,q,i,A])=>mode==="min"?(()=>{let v=prism(q,550);return v.ok&&Math.abs(v.r-A/2)<1e-12&&Math.abs(v.r2-A/2)<1e-12&&Math.abs(v.e-i)<1e-12})():mode==="edge"?(()=>{let v=grating(q,550);return v.ok&&Math.abs(Math.abs(v.theta)-Math.PI/2)<1e-8&&!grating(q,550.01).ok&&grating(q,549.99).ok})():q.disperse?prism(q,400).delta>prism(q,550).delta&&prism(q,550).delta>prism(q,700).delta:Math.abs(prism(q,400).delta-prism(q,700).delta)<1e-12)',edges)
 check(f'Grenz-/Minimumfälle {sum(e)}/{len(e)}',all(e))
 for w,h,dpr in [(1024,768,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1920,1080,1),(390,844,2)]:
  cc,q=new(b,w,h,dpr);field(q,'lam','450')
  dim=q.evaluate('()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,ss:[...document.querySelectorAll("svg")].map(x=>{let r=x.getBoundingClientRect();return [r.width,r.height,x.viewBox.baseVal.width,x.viewBox.baseVal.height]})})')
  check(f'Layout {w}x{h} DPR{dpr}',dim['sw']<=w+1 and all(r[0]>100 and r[1]>80 and abs(r[0]-r[2])<1.5 and abs(r[1]-r[3])<1.5 for r in dim['ss']),dim)
  if w>860:check(f'PC vollständige Höhe {w}x{h}',dim['sh']<=h+1,dim['sh'])
  check(f'Farbwahl und beide gültige Strahlen DPR {dpr}',state(q)['p']['lam']==450 and q.locator('[data-role=selected-transmitted]').count()==1 and q.locator('[data-role=selected-order]').count()==1)
  shot(q,f'IF10_HTML_{w}x{h}_DPR{str(dpr).replace(".","")}.png');cc.close()
 pg.set_viewport_size({'width':1024,'height':768});pg.wait_for_timeout(100);check('Live-Resize ohne Zustandsverlust',state(pg)==default)
 check('Keine JS-Fehler',not errors,errors);check('Keine externen Ressourcen offline',all(x.startswith('file:') for x in requests),requests);c.close();b.close()
(base/'tests/results_HTML.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(r['passed'] for r in results),'/',len(results),flush=True);sys.exit(0 if all(r['passed'] for r in results) else 1)
