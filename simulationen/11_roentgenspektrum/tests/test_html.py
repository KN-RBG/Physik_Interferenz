from pathlib import Path
import sys,hashlib,math,json,os
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).parent;src=here.parent.parent/'11'/'roentgenspektrum.py';assert hashlib.sha256(src.read_bytes()).hexdigest()=="16fc8b509613abde0cbbe904a5de2e35b50cff597768ff3502bee76c717d1e4d"
sys.path.insert(0,str(src.parent));import roentgenspektrum as m
browserexe=Path(os.environ.get("CHROMIUM_EXECUTABLE",str(here.parents[3]/'release-tools'/'chromium')))
# workspace fallback
if not browserexe.exists():browserexe=Path('/workspace/scratch/e706dc0bfea3/release-tools/chromium')
checks=[];errors=[];external=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s,flush=True)
def near(a,b):return math.isclose(a,b,abs_tol=1e-12,rel_tol=1e-10)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(browserexe),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 c=b.new_context(viewport={'width':1366,'height':768},offline=True)
 p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None);p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) else None)
 p.goto((here.parent/'simulation.html').resolve().as_uri());p.wait_for_timeout(200)
 state=lambda:p.evaluate('IF11.snapshot()')
 def field(v):p.locator('#energy-field').fill(str(v));p.locator('#energy-field').press('Enter')
 def shot(name):p.wait_for_timeout(100);p.screenshot(path=str(here/name))
 check("Offline start: Wellenlängenachse and initial model",state()==dict(E=25,material=m.DEFAULT_MATERIAL,axis=m.DEFAULT_AXIS,saved=None,cont=True,lines=True,cut=True))
 check("Actual wavelength cut and two lines",near(float(p.locator('#continuum [data-cut]').get_attribute('data-cut')),m.HC/25) and p.locator('#ruler [data-line]').count()==2)
 shot('IF11_HTML_Start_1366x768.png')
 # independent exact-SI values and Python parity
 tasks=[];ref=[];ind=[]
 for E in np.linspace(5,45,41):
  J=E*1000*m.Q
  for q in np.linspace(.001,1.3,101):
   Ej=q*J;pJ=2*max(J-Ej,0)/J**2
   xs=[Ej/(1000*m.Q),m.H*m.C/Ej*1e12,Ej/m.H/1e18]
   independent=[pJ*1000*m.Q,pJ*m.H*m.C/(xs[1]*1e-12)**2*1e-12,pJ*m.H*1e18]
   for axis,x,val in zip(m.AXES,xs,independent):tasks.append([float(x),float(E),axis]);ref.append(float(m.density(x,E,axis)));ind.append(val)
 actual=p.evaluate('(a)=>a.map(v=>IF11.model.density(...v))',tasks)
 print("parity values",len(actual),"max Python error",max(abs(np.array(actual)-ref)),"independent",max(abs(np.array(actual)-ind)),flush=True)
 check("12423 exact SI/Python comparisons",np.allclose(actual,ref,rtol=1e-11,atol=1e-13) and np.allclose(actual,ind,rtol=1e-11,atol=1e-13))
 for mat,(edge,aa,bb) in m.MATERIALS.items():
  js=p.evaluate('(v)=>[IF11.model.linePositions(v[0],v[1]-1e-8),IF11.model.linePositions(v[0],v[1]),IF11.model.linePositions(v[0],v[1]+1e-8)]',[mat,edge]);check("Threshold "+mat,js==[[],[],[aa,bb]])
 field('30,5');check("Decimal direct synchronized",state()['E']==30.5 and near(float(p.locator('#energy-range').input_value()),30.5))
 p.locator('#energy-range').evaluate("e=>{e.value=18;e.dispatchEvent(new Event('input',{bubbles:true}))}");check("Slider/threshold",state()['E']==18 and p.locator('#energy-field').input_value()=='18' and p.locator('#ruler [data-line]').count()==0);shot('IF11_HTML_UnterSchwelle_1366x768.png')
 p.locator('#material').select_option('Kupfer (Cu)');check("Cu at same energy line exists",p.locator('#ruler [data-line]').count()==2)
 p.locator('#pin').click();field(35);check("Pin comparison",state()['saved']==18 and p.locator('#continuum [data-curve=comparison]').count()==1)
 for axis,n in zip(m.AXES,['Energie','Wellenlaenge','Frequenz']):
  p.locator('#axis').select_option(axis);check("Actual line positions "+axis,np.allclose([float(t) for t in p.locator('#ruler [data-line]').evaluate_all('(es)=>es.map(e=>e.dataset.position)')],m.from_energy(np.array(m.MATERIALS['Kupfer (Cu)'][1:]),axis)));shot('IF11_HTML_'+n+'_1366x768.png')
 for k in ['cont','lines','cut']:p.locator('#'+k).uncheck();check("Toggle "+k,not state()[k])
 p.locator('#clear').click();check("Remove comparison",state()['saved'] is None)
 field(999);check("Invalid value rejected",state()['E']==35 and p.locator('#status').inner_text()!='')
 p.locator('#reset').click();check("Reset wavelength + full default",state()['axis']==m.DEFAULT_AXIS and state()['E']==25 and state()['saved'] is None and all(state()[k] for k in ['cont','lines','cut']))
 for w,h in [(1024,768),(1366,768),(1920,1080)]:
  for dpr in [1,1.25,1.5,2]:
   cx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=cx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto((here.parent/'simulation.html').resolve().as_uri());pg.wait_for_timeout(100)
   layout=pg.evaluate('''()=>({sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,w:innerWidth,h:innerHeight,bad:[...document.querySelectorAll('svg')].some(s=>{let r=s.getBoundingClientRect();return r.width<70||r.height<60||r.right>innerWidth+1||r.bottom>innerHeight+1})})''')
   check(f"Layout {w}x{h} DPR{dpr}",layout['sw']==w and not layout['bad'])
   if dpr in (1,2):pg.screenshot(path=str(here/f"IF11_HTML_{w}x{h}_DPR{dpr}.png"))
   cx.close()
 check("No JS errors or HTTP requests",not errors and not external)
 c.close();b.close()
print(len(checks),"Prüfgruppen bestanden")
