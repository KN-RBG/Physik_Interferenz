from pathlib import Path
from dataclasses import replace,asdict
import sys,hashlib,math,os,tempfile
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).parent;src=here.parent.parent/'03'/'mehrfachspalt.py';assert hashlib.sha256(src.read_bytes()).hexdigest()=="f76ee04824878cd26fad736f9911c6baa9835bc3b93d9ddbd66a361a350e0efd"
sys.path.insert(0,str(src.parent));import mehrfachspalt as m
browserexe=Path(os.environ.get("CHROMIUM_EXECUTABLE","/workspace/scratch/e706dc0bfea3/release-tools/chromium"))
checks=[];errors=[];external=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s,flush=True)
def near(a,b):return math.isclose(a,b,abs_tol=1e-10,rel_tol=1e-10)
rng=np.random.default_rng(42)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(browserexe),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 c=b.new_context(viewport={'width':1366,'height':768},offline=True,accept_downloads=True)
 p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None);p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) else None)
 p.goto((here.parent/'simulation.html').resolve().as_uri());p.wait_for_timeout(200)
 state=lambda:p.evaluate('IF03.snapshot()')
 def field(k,v):p.locator('#'+k+'-field').fill(str(v));p.locator('#'+k+'-field').press('Enter')
 def shot(name):p.wait_for_timeout(100);p.screenshot(path=str(here/name))
 check("Offline default",state()['p']==asdict(m.DEFAULT) and p.locator('#profile [data-curve]').count()==1)
 shot('IF03_HTML_Start_1366x768.png')
 tasks=[];ref=[];ind=[]
 for micro in [False,True]:
  for n in [1,2,3,4,5,10,20,100,200]:
   for i in range(10):
    pp=replace(m.MICROWAVE if micro else m.DEFAULT,n=n,g=rng.uniform(30,200) if micro else rng.uniform(.02,.5),b=rng.uniform(1,20) if micro else rng.uniform(.001,.02),wave=rng.uniform(10,100) if micro else rng.uniform(380,780),a=rng.uniform(.1,10),single=bool(i%2))
    xx=rng.uniform(-85,85,40) if micro else rng.uniform(-199,199,40)
    for x in xx:
     task=[asdict(pp),float(x),n];tasks.append(task)
     ref.append([float(m.intensity(pp,x,n)),*[float(y) for y in m.factors(pp,x,n)],float(m.phasors(pp,x,n)[-1].real),float(m.phasors(pp,x,n)[-1].imag)])
     si=math.sin(float(m.theta(pp,x)));w=m.wavelength_mm(pp);z=np.exp(2j*np.pi*si*np.arange(n)*pp.g/w).sum()/n;en=np.sinc(pp.b*si/w)**2;ind.append(abs(z)**2*(en if pp.single else 1))
 actual=p.evaluate('(a)=>a.map(([p,x,n])=>[IF03.model.intensity(p,x,n),...IF03.model.factors(p,x,n),...IF03.model.phasors(p,x,n).at(-1)])',tasks)
 print("parity positions",len(actual),"max Python delta",np.max(abs(np.array(actual)-ref)),"independent intensity",np.max(abs(np.array(actual)[:,0]-ind)),flush=True)
 check("Python and independent complex sum",np.allclose(actual,ref,rtol=1e-9,atol=1e-10) and np.allclose(np.array(actual)[:,0],ind,rtol=1e-9,atol=1e-10))
 pp=replace(m.DEFAULT,n=200);q=p.evaluate('(p)=>IF03.model.samples(p).map(x=>IF03.model.qvalue(p,x))',asdict(pp));check("Adaptive N=200 grid",np.max(np.diff(q))<1/(31*pp.n))
 pp=replace(m.DEFAULT,single=True,envelope=True,lo=1,hi=2);v=p.evaluate('(p)=>IF03.model.samples(p).map(x=>[IF03.model.intensity(p,x),IF03.model.factors(p,x)[1]])',asdict(pp));check("Asymmetric ROI below envelope",max(a-b for a,b in v)<1e-12 and max(a for a,b in v)<1)
 for key,value,target in [('n','1',1),('b','0,1',.1),('g','0,4',.4),('a','1,5',1.5),('wave','500',500),('lo','-40',-40),('hi','50',50),('x','2,5',2.5)]:
  field(key,value);check("Input "+key,near(state()['x'] if key=='x' else state()['p'][key],target) and near(float(p.locator('#'+key+'-range').input_value()),target))
 check("N=1 constant without diffraction",p.evaluate('IF03.model.samples(IF03.snapshot().p).every(x=>IF03.model.intensity(IF03.snapshot().p,x)===1)'))
 p.locator('#single').check();p.locator('#envelope').check();check("Single slit and envelope separate",state()['p']['single'] and p.locator('[data-envelope]').count()==1);shot('IF03_HTML_Einzelspalt_1366x768.png')
 field('b','0,8');check("b>g rejected",state()['p']['b']==.1 and 'größer' in p.locator('#status').inner_text())
 p.locator('#reset').click();p.locator('#n-range').evaluate("e=>{e.value=20;e.dispatchEvent(new Event('input',{bubbles:true}))}");check("N slider",state()['p']['n']==20 and p.locator('#n-field').input_value()=='20')
 p.locator('#compare').check();check("Compare selected 2/3/4",state()['selection']==[2,3,4] and p.locator('#profile [data-curve]').count()==3)
 p.locator('#comp20').check();check("Toggle compare N20",len(state()['selection'])==4 and p.locator('#profile [data-curve]').count()==4);shot('IF03_HTML_Vergleich_1366x768.png')
 p.locator('#reset').click();p.locator('#single').check();p.locator('#envelope').check();p.locator('#order').fill('4');p.locator('#choose').click();check("Missing fourth, no measurement",p.evaluate('IF03.model.intensity(IF03.snapshot().p,IF03.snapshot().x)===0') and '—' in p.locator('#info').inner_text());shot('IF03_HTML_Fehlende_Ordnung_1366x768.png')
 bb=p.locator('#profile').bounding_box();p.locator('#profile').click(position={'x':(50+bb['width']-13)/2,'y':60});check("Click selects center",abs(state()['x'])<.4)
 p.locator('#mode').select_option(index=1);check("Microwave preset / hidden inappropriate controls",state()['p']==asdict(m.MICROWAVE) and not p.locator('#n-row').is_visible() and not p.locator('#a-row').is_visible())
 p.locator('#choose').click();check("Microwave order 1",near(state()['x'],math.degrees(math.asin(30/80))) and "30 mm" in p.locator('#info').inner_text());shot('IF03_HTML_Mikrowellen_1366x768.png')
 p.locator('#reset').click();field('hi','350');check("Expanded screen slider",state()['p']['hi']==350 and float(p.locator('#hi-range').input_value())==350)
 for format,magic in [('SVG',b'<svg'),('PNG',b'\x89PNG'),('PDF',b'%PDF')]:
  p.locator('#format').select_option(format)
  with p.expect_download(timeout=20000) as di:p.locator('#export').click()
  d=di.value
  with tempfile.TemporaryDirectory() as td:
   fp=Path(td)/d.suggested_filename;d.save_as(fp);check("Export "+format,fp.read_bytes().startswith(magic) and fp.stat().st_size>1000)
 p.locator('#reset').click();check("Full reset",state()['p']==asdict(m.DEFAULT) and state()['x']==0 and not state()['compare'])
 for w,h in [(1024,768),(1366,768),(1920,1080)]:
  for dpr in [1,1.25,1.5,2]:
   cx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=cx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto((here.parent/'simulation.html').resolve().as_uri());pg.wait_for_timeout(100)
   layout=pg.evaluate('''()=>({sw:document.documentElement.scrollWidth,w:innerWidth,bad:[...document.querySelectorAll('svg')].some(s=>{let r=s.getBoundingClientRect();return r.width<70||r.height<60||r.right>innerWidth+1||r.bottom>innerHeight+1}),aligned:Math.abs(document.querySelector('#profile').getBoundingClientRect().left-document.querySelector('#screen').getBoundingClientRect().left)<.1&&Math.abs(document.querySelector('#profile').getBoundingClientRect().width-document.querySelector('#screen').getBoundingClientRect().width)<.1})''')
   check(f"Layout {w}x{h} DPR{dpr}",layout['sw']==w and not layout['bad'] and layout['aligned'])
   if dpr in (1,2):pg.screenshot(path=str(here/f"IF03_HTML_{w}x{h}_DPR{dpr}.png"))
   cx.close()
 check("No JS errors or HTTP requests",not errors and not external)
 c.close();b.close()
print(len(checks),"Prüfgruppen bestanden")
