import pathlib,sys,importlib.util,math,random,json,hashlib,os
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad
from playwright.sync_api import sync_playwright
base=pathlib.Path(__file__).resolve().parents[1];source=base.parent/'06/cornu_fermat.py'
if not source.exists():source=base/'cornu_fermat.py'
spec=importlib.util.spec_from_file_location('reference06',source);ref=importlib.util.module_from_spec(spec);sys.modules['reference06']=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[]
def check(n,v,d=''):results.append({'name':n,'passed':bool(v),'detail':str(d)});print('OK' if v else 'FAIL',n,d,flush=True)
def near(a,b,rtol=1e-10,atol=1e-12):return np.allclose(a,b,rtol=rtol,atol=atol)
def new(b,w,h,dpr):
 c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=c.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto((base/'simulation.html').as_uri());pg.wait_for_timeout(100);return c,pg
def state(pg):return pg.evaluate('({p,progress,running,count:current.count})')
def field(pg,k,v):pg.locator('#'+k+'-field').fill(str(v));pg.locator('#'+k+'-field').press('Enter')
def slider(pg,k,v):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',v)
def shot(pg,n):pg.wait_for_timeout(100);pg.screenshot(path=str(base/'tests'/n),full_page=True,scale='css')
def sync(pg):return pg.evaluate('''()=>{let k=current.count,g=document.querySelector('#G [data-role=current-path]'),a=document.querySelector('#P [data-role=current-marker]'),c=document.querySelector('#C [data-role=current-vector]');if(!k)return !g&&!a&&!c;return g&&a&&c&&Number(g.dataset.y)===current.y[k-1]&&Number(a.dataset.y)===current.y[k-1]&&Number(c.dataset.index)===k-1&&Math.abs(Number(a.dataset.phase)-current.dl[k-1]/p.lam)<1e-12}''')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 c,pg=new(b,1366,768,1);default=state(pg)
 check('Freigegebener Python-SHA',hashlib.sha256(source.read_bytes()).hexdigest()=='49b347ac7c7c917ab37fc1e5f961aee5e5dbacb33800abc255033d4df8fbcda3')
 check('Offline-Start, drei SVGs, vollständige Kette',pg.locator('svg').count()==3 and default['count']==501 and sync(pg))
 shot(pg,'IF06_HTML_Direkt_1366x768.png')
 for k,v,w in [('a','7,5',7.5),('b','9',9),('yq','−3',-3),('yz','4',4),('center','1,2',1.2),('width','9,5',9.5),('lam','0,2',.2),('N','621',621)]:
  field(pg,k,v);check('Zahleingabe '+k,near(state(pg)['p'][k],w) and sync(pg))
 prev=state(pg)
 for k,v in [('N','81,5'),('lam','0'),('width','NaN')]:
  field(pg,k,v);check('Ungültiger Wert abgelehnt '+k,state(pg)==prev)
 for k,v in [('a',8),('b',10),('width',7),('lam',.25),('N',401)]:
  slider(pg,k,v);check('Slider '+k,near(state(pg)['p'][k],v) and sync(pg))
 for mode in range(3):
  pg.locator('#mode').select_option(str(mode));slider(pg,'progress',50)
  check(f'Modus {mode}: tatsächlicher aktueller Weg/Phase/Zeiger synchron, Bankers rounding',state(pg)['count']==round(state(pg)['p']['N']*.5) and sync(pg))
  shot(pg,f'IF06_HTML_Modus{mode}_Aufbau_1366x768.png')
  slider(pg,'progress',0);check(f'Modus {mode}: Nullaufbau ohne aktuelle Marker',state(pg)['count']==0 and sync(pg))
  pg.locator('#full').click();check(f'Modus {mode}: vollständiger Aufbau',state(pg)['count']==state(pg)['p']['N'] and sync(pg))
 field(pg,'n1','1,2');field(pg,'n2','1,8');check('Brechzahlen frei einstellbar',state(pg)['p']['n1']==1.2 and state(pg)['p']['n2']==1.8)
 slider(pg,'n2',1.5);check('Brechzahl-Slider',state(pg)['p']['n2']==1.5)
 field(pg,'width','0,5');field(pg,'center','−5');check('Fermat-Weg gesperrt', 'gesperrt' in pg.locator('#note').inner_text() and sync(pg));shot(pg,'IF06_HTML_Gesperrt_1366x768.png')
 pg.locator('#align').click();check('Zentrier-Preset',near(state(pg)['p']['center'],pg.evaluate('stationary(p)')))
 pos=pg.evaluate('()=>{let a=document.querySelector("#G")._coord;return {x:a.left+(0-a.x0)/(a.x1-a.x0)*(a.right-a.left),y:a.top+(a.y1-.3)/(a.y1-a.y0)*(a.bottom-a.top)}}')
 pg.locator('#G').click(position=pos);check('Echter Maus-Klick auf Fläche',near(state(pg)['p']['center'],.3,atol=.1))
 field(pg,'progress','75');check('Prozentdirekteingabe',state(pg)['progress']==.75 and sync(pg))
 field(pg,'progress','120');check('Ungültiger Prozentwert verworfen',state(pg)['progress']==.75)
 pg.locator('#full').click();pg.locator('#play').click();pg.wait_for_timeout(550);pg.locator('#play').click();v=state(pg);check('Echte Animation und Pause, synchron',0<v['progress']<1 and not v['running'] and sync(pg))
 pg.wait_for_timeout(150);check('Pause hält Zustand',state(pg)==v)
 pg.locator('#reset').click();check('Reset alle Parameter und aktueller letzter Weg',state(pg)==default and sync(pg))
 field(pg,'a','2');field(pg,'b','2');field(pg,'center','6');field(pg,'width','12');field(pg,'lam','0,05');field(pg,'N','81');check('Warnung Unterabtastung', 'zu grob' in pg.locator('#status').inner_text())
 rng=random.Random(606)
 cases=[ref.Params(a=a,b=b,yq=yq,yz=yz,n1=n1,n2=n2,mode=mode) for mode in range(3) for a,b in ((2,2),(2,15),(15,2),(15,15),(6,8)) for yq,yz in ((-5,5),(5,-5),(0,0),(-2,3)) for n1,n2 in ((1,1),(1,1.5),(2,1))]
 cases.extend(ref.Params(a=rng.uniform(2,15),b=rng.uniform(2,15),yq=rng.uniform(-5,5),yz=rng.uniform(-5,5),center=rng.uniform(-6,6),width=rng.uniform(.2,12),N=rng.randint(81,1001),lam=rng.uniform(.05,1),n1=rng.uniform(1,2),n2=rng.uniform(1,2.5),mode=rng.randrange(3)) for _ in range(200))
 inp=[vars(q) for q in cases];par=ind=0;mx=0
 for j in range(0,len(inp),20):
  batch=pg.evaluate('arr=>arr.map(q=>({...paths(q),gap:gapBound(q),opl:opticalLength(q,stationary(q))}))',inp[j:j+20])
  for q,v in zip(cases[j:j+20],batch):
   y0,y,dl,ph,z,cum=ref.paths(q);act=np.array(v['cum']);cx=act[:,0]+1j*act[:,1];mx=max(mx,float(np.max(abs(cx-cum)))
   );par+=int(near(v['y0'],y0) and near(v['y'],y) and near(v['dl'],dl) and near(v['ph'],ph) and near(cx,cum) and near(v['gap'],ref.gap_bound(q)))
   n1,n2=q.media;opl=lambda y:n1*math.hypot(q.a,y-q.yq)+n2*math.hypot(q.b,y-q.yz);der=lambda y:n1*(y-q.yq)/math.hypot(q.a,y-q.yq)+n2*(y-q.yz)/math.hypot(q.b,y-q.yz);r=brentq(der,-20,20);want=np.array([opl(x)-opl(r) for x in y]);expect=q.width/q.N/12*np.exp(2j*np.pi*want/q.lam);ind+=int(near(v['y0'],r) and near(cx,np.r_[0,np.cumsum(expect)]) and max(abs(np.diff(v['ph'])))<=v['gap']+1e-11)
 check(f'Python-Parität {par}/{len(cases)}',par==len(cases),f'max complex sum {mx:g}')
 check(f'Unabhängige Fermat-/Snell-/Phasenfälle {ind}/{len(cases)}',ind==len(cases))
 qcases=[ref.Params(mode=m,width=w,N=1001,lam=.3) for m in range(3) for w in (.2,1,5,10)];aa=pg.evaluate('a=>a.map(q=>paths(q).cum.at(-1))',[vars(q) for q in qcases]);nq=0;worst=0
 for q,v in zip(qcases,aa):
  n1,n2=q.media;fn=lambda t:n1*math.hypot(q.a,t-q.yq)+n2*math.hypot(q.b,t-q.yz);phase=lambda t:2*math.pi*(fn(t)-fn(ref.stationary(q)))/q.lam;ex=(quad(lambda t:math.cos(phase(t)),q.left,q.right)[0]+1j*quad(lambda t:math.sin(phase(t)),q.left,q.right)[0])/12;err=abs(complex(*v)-ex);worst=max(worst,err);nq+=int(err<5e-5)
 check(f'Unabhängige Kontinuumsintegration {nq}/{len(qcases)}',nq==len(qcases),worst)
 for w,h,dpr in [(1024,768,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1920,1080,1),(390,844,2)]:
  cc,q=new(b,w,h,dpr);q.locator('#mode').select_option('2');slider(q,'progress',65)
  dim=q.evaluate('()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,ss:[...document.querySelectorAll("svg")].map(x=>{let r=x.getBoundingClientRect();return [r.width,r.height,x.viewBox.baseVal.width,x.viewBox.baseVal.height]})})')
  check(f'Layout {w}x{h} DPR{dpr}',dim['sw']<=w+1 and all(r[0]>100 and r[1]>80 and abs(r[0]-r[2])<1.5 and abs(r[1]-r[3])<1.5 for r in dim['ss']),dim)
  if w>860:check(f'PC vollständige Höhe {w}x{h}',dim['sh']<=h+1,dim['sh'])
  check(f'Synchronisation DPR {dpr}',sync(q));shot(q,f'IF06_HTML_{w}x{h}_DPR{str(dpr).replace(".","")}.png');cc.close()
 pg.locator('#reset').click();pg.set_viewport_size({'width':1024,'height':768});pg.wait_for_timeout(100);check('Live-Resize ohne Zustandsverlust',state(pg)==default and sync(pg))
 check('Keine JS-Fehler',not errors,errors);check('Keine externen Ressourcen offline',all(x.startswith('file:') for x in requests),requests);c.close();b.close()
(base/'tests/results_HTML.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(r['passed'] for r in results),'/',len(results),flush=True);sys.exit(0 if all(r['passed'] for r in results) else 1)
