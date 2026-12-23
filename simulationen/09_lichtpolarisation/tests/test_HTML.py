import os,sys,pathlib,hashlib,math,itertools
import numpy as np
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve();html=root.parent/'simulation.html'
source=next(x for x in [root.parent/'lichtpolarisation.py',root.parent.parent/'09/lichtpolarisation.py'] if x.exists())
assert hashlib.sha256(source.read_bytes()).hexdigest()=="619b5487ed23c7486312636d793dd1ceba4f935cad36b33fba4a349813427fbd"
sys.path.insert(0,str(source.parent));import lichtpolarisation as ref
n=0;errors=[];requests=[]
def check(ok,t):
 global n
 assert ok,t
 n+=1;print("PASS",t,flush=True)
def near(a,b,tol=1e-10):return np.allclose(a,b,rtol=tol,atol=tol)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/workspace/scratch/e706dc0bfea3/release-tools/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 def page(w=1366,h=768,dpr=1):
  ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True)
  pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto(html.as_uri());pg.wait_for_timeout(100);return ctx,pg
 ctx,pg=page()
 def state():return pg.evaluate('({params,mode,count,tau,speed,running})')
 def val(k,x):pg.locator('#'+k+'-field').fill(str(x));pg.locator('#'+k+'-field').press('Enter')
 def slid(k):pg.locator('#'+k+'-range').focus();pg.keyboard.press('ArrowRight')
 def power():return float(pg.locator('[data-screen-power]').get_attribute('data-screen-power'))
 def snap(name,pg=pg):pg.screenshot(path=str(root/name),full_page=True)
 for count,p,m,a in itertools.product([1,2,3],[0,30,90,179],[0,30,45,90,170],[0,45,90,175]):
  aa,pp=pg.evaluate('args=>chain(...args)',[count,p,m,a]);angles,powers=ref.chain(count,p,m,a)
  check(near(aa,angles) and near(pp,powers),"Python-Parität Folien")
  M=np.eye(2)/2
  for angle in aa:
   q=math.radians(angle);P=np.array([[math.cos(q)**2,math.cos(q)*math.sin(q)],[math.cos(q)*math.sin(q),math.sin(q)**2]])
   M=P@M@P
  check(near(np.trace(M),pp[-1]) and all(v<=u+1e-12 for u,v in zip(pp,pp[1:])),"Unabhängige Jones-Kohärenzmatrix und Absorption")
  amps=pg.evaluate('a=>signedFields(a)',aa);check(near(amps,ref.signed_fields(aa)) and near(np.array(amps)**2,pp[1:]),"Signierte Feldprojektion")
 for l,c,a in itertools.product([.1,1,2],[0,.2,.5],[0,90,170]):
  aa,pp=pg.evaluate('args=>sugarChain(...args)',[0,a,l,c]);angles,powers=ref.sugar_chain(0,a,l,c);amps=pg.evaluate('a=>signedFields(a,true)',aa)
  check(near(aa,angles) and near(pp,powers) and near(amps,ref.signed_fields(aa,True)),"Python-Parität Zuckerlösung")
  r=66.5*l*c;e=np.array([math.cos(math.radians(r)),math.sin(math.radians(r))]);v=np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]);check(near(pp[-1],.5*float(e@v)**2),"Unabhängige Vektorprojektion")
 for deg in range(0,180,10):
  x,y=pg.evaluate('a=>project(0,...vec(a))',deg);angle=pg.evaluate('p=>angleAt(...p)',[x,y]);check(near((angle-deg+90)%180-90,0),"Projektionsinversion")
 check(power()<1e-30,"Default: gekreuzt dunkel")
 snap('IF09_HTML_gekreuzt.png')
 pg.check('#count1');check(near(power(),.5) and not pg.locator('#a-row').is_visible(),"Eine Folie")
 val('p','37');check(state()['params']['film']['p']==37 and near(power(),.5),"Unpolarisiert winkelunabhängig")
 snap('IF09_HTML_Eine_Folie.png')
 pg.check('#count2');pg.click('#preset1');check(near(power(),.5),"Parallel")
 pg.click('#preset2');check(power()<1e-30,"Gekreuzt")
 pg.click('#preset3');check(state()['count']==3 and near(power(),.125),"45° Zwischenfolie")
 snap('IF09_HTML_Drei_Folien.png')
 def drag(k,deg):
  start,end=pg.evaluate('''([k,b])=>{let s=document.getElementById("scene"),r=s.getBoundingClientRect(),x=geom.positions[k],v=vec(p()[k]),w=vec(b);return [v,w].map(t=>{let q=geom.P(x,.8*t[0],.8*t[1]);return [r.left+q[0],r.top+q[1]]})}''',[k,deg])
  pg.mouse.move(*start);pg.mouse.down();pg.mouse.move(*end,steps=6);pg.mouse.up()
  v=state()['params'][state()['mode']][k];check(abs((v-deg+90)%180-90)<=2,"Realer Pointerdrag "+k);check(near(float(pg.locator("#"+k+"-field").input_value().replace(",",".")),v) and near(float(pg.locator("#"+k+"-range").input_value()),v),"Drag synchronisiert Slider/Eingabe "+k)
 for k,beta in [('p',22),('m',71),('a',143)]:drag(k,beta)
 val('a','nan');check(abs(state()['params']['film']['a']-143)<=2,"Ungültige Eingabe")
 val('a','90');slid('a');check(state()['params']['film']['a']>90,"Slider")
 pts=pg.locator("[data-wave]").first.get_attribute("points");pg.click('#play');pg.wait_for_timeout(450);pg.click('#play');q=state();check(q['tau']>0 and not q['running'] and pts!=pg.locator("[data-wave]").first.get_attribute("points"),"Start/Pause und sichtbare Feldanimation")
 pg.wait_for_timeout(150);check(state()==q,"Pause stabil")
 pg.click('#rewind');check(state()['tau']==0,"Anfang")
 val('speed','2');check(state()['speed']==2,"Tempo")
 pg.check('#sugar');check(state()['mode']=='sugar' and pg.locator('#count3').is_disabled(),"Zuckermodus")
 for k,v in [('l','1,5'),('c','0,25'),('p','25'),('a','100')]:
  val(k,v);check(near(state()['params']['sugar'][k],float(v.replace(',','.'))),"Zucker Eingabe "+k)
 drag('p',35);drag('a',88)
 pg.click('#preset2');check(power()<1e-30 and 'Bestimmt: 0,25 g/mL' in pg.locator('#readout').inner_text(),"Dunkelstellung und Konzentration")
 snap('IF09_HTML_Zucker_Dunkel.png')
 pg.click('#preset3');check(state()['params']['sugar']['c']==0,"Keine Lösung")
 pg.click('#preset1');check(power()<1e-30,"Gekreuzt ohne Lösung")
 pg.click('#reset');check(state()=={'params':{'film':{'p':0,'m':45,'a':90},'sugar':{'p':0,'a':90,'l':1,'c':.2}},'mode':'film','count':2,'tau':0,'speed':1,'running':False},"Vollständiger Reset")
 for w,h,dpr in [(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2)]:
  c,p=page(w,h,dpr);p.click('#preset3')
  for m in ['film','sugar']:
   p.check('#'+m);p.wait_for_timeout(80)
   box=p.evaluate('''()=>[document.documentElement.scrollWidth,innerWidth,document.documentElement.scrollHeight,innerHeight,...[...document.querySelectorAll("svg")].map(s=>s.clientHeight)]''')
   check(box[0]<=box[1]+1 and box[2]<=box[3]+3 and min(box[4:])>150,"Layout "+str((m,w,h,dpr)))
   p.screenshot(path=str(root/f'IF09_HTML_{m}_{w}x{h}_DPR{dpr}.png'))
  c.close()
 check(not errors,"Keine Browserfehler")
 check(all(u.startswith('file:') for u in requests),"Keine Netzwerkanfragen")
 b.close()
print(n,"passed")
