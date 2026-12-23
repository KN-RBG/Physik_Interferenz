import os,sys,pathlib,hashlib,math,itertools
import numpy as np
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve();html=root.parent/'simulation.html'
source=next(x for x in [root.parent/'kohaerenz.py',root.parent.parent/'07/kohaerenz.py'] if x.exists())
assert hashlib.sha256(source.read_bytes()).hexdigest()=="390319bbca9ef6c998c99d17b0b3d766f90b07d06ae163e81d570f0e1d40cbf7"
sys.path.insert(0,str(source.parent));import kohaerenz as ref
count=0;errors=[];requests=[]
def check(ok,t):
 global count
 assert ok,t
 count+=1;print("PASS",t,flush=True)
def near(a,b,tol=1e-10):return np.allclose(a,b,rtol=tol,atol=tol)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/workspace/scratch/e706dc0bfea3/release-tools/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 def page(w=1366,h=768,dpr=1):
  ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True)
  pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto(html.as_uri());pg.wait_for_timeout(100);return ctx,pg
 ctx,pg=page()
 def state():return pg.evaluate('({params,mode,speed,clock,scan,running})')
 def val(k,x):pg.locator('#'+k+'-field').fill(str(x));pg.locator('#'+k+'-field').press('Enter')
 def slid(k):pg.locator('#'+k+'-range').focus();pg.keyboard.press('ArrowRight')
 def snap(name,pg=pg):pg.screenshot(path=str(root/name),full_page=True)
 for lam,d,a,L in [(400,.1,.5,.5),(550,.3,1,1.5),(750,1,3,3),(400,1,.5,3)]:
  one=lam*.001*a/d
  for s in [0,.5*one,one,1.5*one,4*one,5.3*one]:
   q=np.linspace(-s/2,s/2,12001);x=np.linspace(-4,4,27)
   y=pg.evaluate('([x,l,d,a,s,L])=>[spatialGamma(l,d,a,s),x.map(v=>spatialMean(v,l,d,a,s,L))]',[x.tolist(),lam,d,a,s,L])
   check(near(y[0],ref.spatial_gamma(lam,d,a,s)) and near(y[1],ref.spatial_mean(x,lam,d,a,s,L)),"Python-Parität räumlich")
   mat=ref.patterns(x[None,:],q[:,None],lam,d,a,L);mean=np.trapezoid(mat,q,axis=0)/s if s else mat[0]
   check(near(y[1],mean,2e-7),"Unabhängige numerische Integration")
 for lc,delt in itertools.product([2,10,30],[0,.5,1,1.5,2,-.7]):
  delta=delt*lc;ph=np.linspace(-math.pi,math.pi,10001);y=pg.evaluate('([p,d,l])=>[temporalGamma(d,l),p.map(v=>temporalMean(v,d,l,550))]',[ph.tolist(),delta,lc])
  check(near(y[0],ref.temporal_gamma(delta,lc)) and near(y[1],ref.temporal_mean(ph,delta,lc,550)),"Python-Parität zeitlich")
  overlap=max(0,min(lc,delta+lc)-max(0,delta));a=np.array(y[1]);check(near(y[0],overlap/lc) and near((a.max()-a.min())/(a.max()+a.min()),overlap/lc,1e-7),"Intervallschnitt und gemessene Sichtbarkeit")
 for s,c in itertools.product([0,.55,6],np.arange(0,3,.25)):
  q=pg.evaluate('([s,c])=>activeSource(s,c)',[s,float(c)]);check(near(q,ref.active_source(s,c)) and near(pg.evaluate('q=>sourcePhase(550,.3,1,q)',q[1]),ref.source_phase(550,.3,1,q[1])),"Aktivphase und Quellpunkt")
 for lc,delta,t in itertools.product([2,10,30],[0,4,30,60],[0,.2,.4,.6,.8,.99]):
  x=pg.evaluate('a=>samplePacket(...a)',[lc,delta,t]);check(near(x,ref.sample_packet(lc,delta,t)),"Abtastung Wellenzüge")
 check(state()['params']['spatial']['s']==.55 and pg.locator('svg').count()==4,"Offline-Start")
 for k,v in [('lam','600'),('d','0,4'),('a','1,5'),('s','1,2'),('L','2')]:
  val(k,v);check(near(state()['params']['spatial'][k],float(v.replace(',','.'))),"Eingabe "+k)
 pg.click('#zero');check(state()['params']['spatial']['s']==0,"Punktquelle")
 pg.click('#one');check(near(state()['params']['spatial']['s'],2.25) and abs(float(pg.locator('[data-visibility]').get_attribute('data-visibility')))<1e-12,"Sichtbarkeitsnull")
 check(pg.locator('[data-mean]').count()==1 and near(pg.evaluate('spatialMean(0,600,.4,1.5,2.25,2)'),1),"Intensitätsbaseline bleibt 1");check(pg.locator("#screenGradient stop").count()==2 and len(set(pg.locator("#screenGradient stop").evaluate_all("(e)=>e.map(a=>a.getAttribute('stop-color'))")))==1,"Nullstelle: gleichmäßig grauer Schirmstreifen");snap('IF07_HTML_Sichtbarkeitsnull.png')
 pg.click('#wide');check(state()['params']['spatial']['s']==6,"Breit")
 val('s','nan');check(state()['params']['spatial']['s']==6,"Ungültige Eingabe")
 val('s','0,4');slid('s');check(state()['params']['spatial']['s']>.4,"Tastatur-Slider")
 pg.click('#rewind');check(state()['params']['spatial']['s']==0,"Anfang")
 pg.click('#play');pg.wait_for_timeout(600);pg.click('#play');q=state();check(q['params']['spatial']['s']>0 and not q['running'],"Scan Start/Pause")
 pg.wait_for_timeout(150);check(state()==q,"Pause stabil")
 pg.uncheck('#scan');val('s','1,2');pg.click('#play');pg.wait_for_timeout(2100);pg.click('#play');q=state();check(q['params']['spatial']['s']==1.2 and q['clock']>1,"Animation bei fester Breite")
 check(int(pg.locator('[data-active]').get_attribute('data-active'))==int(q['clock'])%3 and pg.locator('[data-path-marker]').count()==2,"Aktiver Pfad synchron");snap('IF07_HTML_aktiver_Pfad.png')
 pg.click('#rewind');check(state()['clock']==0 and state()['params']['spatial']['s']==1.2,"Anfang feste Breite")
 pg.check('#temporal');check(state()['mode']=='temporal' and not pg.locator('#d-row').is_visible(),"Moduswechsel")
 for k,v in [('lam','650'),('lc','12,5'),('delta','3,2')]:
  val(k,v);check(near(state()['params']['temporal'][k],float(v.replace(',','.'))),"Zeitliche Eingabe "+k)
 pg.click('#zero');check(state()['params']['temporal']['delta']==0,"Kein Versatz")
 pg.click('#one');check(state()['params']['temporal']['delta']==12.5 and near(float(pg.locator('[data-visibility]').get_attribute('data-visibility')),0),"Grenzfall")
 pg.click('#wide');check(state()['params']['temporal']['delta']==25,"Getrennt")
 val('delta','5');slid('delta');check(state()['params']['temporal']['delta']>5,"Zeitlicher Slider")
 pg.check('#scan');pg.click('#rewind');pg.click('#play');pg.wait_for_timeout(600);pg.click('#play');check(state()['params']['temporal']['delta']>0,"Zeitlicher Scan")
 pg.uncheck('#scan');val('delta','4');pg.click('#rewind');pg.click('#play');pg.wait_for_timeout(650);pg.click('#play');q=state();curs=pg.locator('[data-cursor]').evaluate_all('(es)=>es.map(e=>Number(e.dataset.cursor))');check(len(curs)==2 and near(curs[0],curs[1]) and near(curs[0],ref.sample_packet(12.5,4,q['clock'])[0]),"Synchroner Abtastcursor");snap('IF07_HTML_Abtastung.png')
 val('speed','2');check(state()['speed']==2,"Tempo")
 pg.click('#reset');check(state()=={'params':{'spatial':{'lam':550,'d':.3,'a':1,'s':.55,'L':1.5},'temporal':{'lam':550,'lc':10,'delta':4}},'mode':'spatial','speed':1,'clock':0,'scan':True,'running':False},"Vollständiger Reset")
 for w,h,dpr in [(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2)]:
  c,p=page(w,h,dpr)
  for m in ['spatial','temporal']:
   p.check('#'+m);p.wait_for_timeout(80)
   box=p.evaluate('''()=>[document.documentElement.scrollWidth,innerWidth,document.documentElement.scrollHeight,innerHeight,...[...document.querySelectorAll("svg")].map(s=>s.clientHeight)]''')
   check(box[0]<=box[1]+1 and box[2]<=box[3]+3 and min(box[4:])>150,"Layout "+str((m,w,h,dpr)))
   p.screenshot(path=str(root/f'IF07_HTML_{m}_{w}x{h}_DPR{dpr}.png'))
  c.close()
 check(not errors,"Keine Browserfehler")
 check(all(u.startswith('file:') for u in requests),"Keine Netzwerkanfragen")
 b.close()
print(count,"passed")
