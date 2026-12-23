import os,math,itertools,hashlib,importlib.util,pathlib,json
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent;html=here.parent/"simulation.html";src=here.parents[1]/"08/duenne_schichten.py"
if not src.exists():src=here.parent/"duenne_schichten.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="cb26b98dfdc277fc6ff06824cfc08a17d2ab036ce1cba0a7adc1797c19a5feea"
spec=importlib.util.spec_from_file_location("approved",src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks=[];errors=[];external=[]
def check(k,ok):checks.append((k,bool(ok)));print("PASS" if ok else "FAIL",k,flush=True)
def enter(page,k,val):
 p=page.locator("#"+k+"-field");p.fill(str(val));p.press("Enter");page.wait_for_timeout(70)
def get(page):return page.evaluate("IF08.readState()")
def layout(page,name):
 v=page.evaluate("""()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,bad:[...document.querySelectorAll('input,button,select,.panel,h2,canvas')].filter(e=>e.getClientRects().length).filter(e=>{let b=e.getBoundingClientRect();return b.x< -1||b.right>innerWidth+1||b.bottom>innerHeight+1||b.y< -1}).map(e=>e.id||e.tagName)})""")
 check(name+" Layout",v["sw"]<=v["w"]+1 and v["sh"]<=v["h"]+1 and not v["bad"])
def shot(page,name):page.wait_for_timeout(120);page.screenshot(path=str(here/(name+".png")))
def ref(d,n0,n1,n2,lam,theta):
 u=n0*math.sin(math.radians(theta));q0=math.sqrt(n0*n0-u*u);q1=math.sqrt(n1*n1-u*u);q2=math.sqrt(n2*n2-u*u);beta=2*math.pi*d*q1/(lam*.001)
 A=np.array([[math.cos(beta),-1j*math.sin(beta)/q1],[-1j*q1*math.sin(beta),math.cos(beta)]],complex)@np.array([1,q2],complex);den=q0*A[0]+A[1]
 return abs((q0*A[0]-A[1])/den)**2,q2/q0*abs(2*q0/den)**2
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM","/usr/bin/chromium"),headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"])
 for j,(w,h,dpr) in enumerate([(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,2)]):
  ctx=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,offline=True)
  page=ctx.new_page();page.on("pageerror",lambda e:errors.append(str(e)));page.on("request",lambda r:external.append(r.url) if r.url.startswith(("http:","https:")) else None)
  page.goto(html.as_uri());page.wait_for_timeout(300);check(str(w)+" direct file open",page.title().startswith("08") and page.evaluate("typeof IF08")=="object")
  if j==0:
   rows=list(itertools.product((0,.0916666667,.32,10),(1,1.5),(1,1.46,2.5),(1,1.8,2.5),(380,550,780),(0,20,40),(.05,50),m.COHERENCE))
   got=page.evaluate("rows=>rows.map(a=>IF08.response(...a))",rows);ok=True;ind=True
   for p,z in zip(rows,got):
    ok&=np.allclose(z,m.response(*p),atol=2e-12,rtol=2e-12)
    if p[-1]=="Kohärent":ind&=np.allclose(z[:2],ref(*p[:6]),atol=2e-12) and abs(z[0]+z[1]-1)<2e-15
   check(f"{len(rows)} exact Python Airy/coherence cases",ok);check("1296 independent characteristic matrices and R+T",ind)
   params=list(itertools.product((0,.32,1,5,10,15),(1,1.46,2.5),(0,40)))
   rgb=page.evaluate("rows=>rows.map(([d,n,theta])=>IF08.rgbFromSpectrum(IF08.WL.map(w=>IF08.response(d,1,n,1.8,w,theta)[0])))",params)
   check(f"{len(params)} exact spectral color cases",all(np.allclose(x,m.rgb_from_spectrum(m.response(d,1,n,1.8,m.WL,t)[0]),atol=2e-12) for x,(d,n,t) in zip(rgb,params)))
   check("quarter-wave AR",page.evaluate("IF08.response(.55/(4*1.5),1,1.5,2.25,550,0)[0]")<1e-14)
   check("zero thickness all coherence modes",all(abs(x[0]-.04)<1e-12 for x in page.evaluate("['Kohärent','Endliche Kohärenz','Inkohärent'].map(m=>IF08.response(0,1,2.5,1.5,550,0,.05,m))")))
   check("TIR guard",page.evaluate("()=>{try{IF08.optical(1.5,1,1,60);return false}catch(e){return true}}"))
   check("coherence far limit",abs(page.evaluate("IF08.response(10,1,1.5,2.25,550,0,.05,'Endliche Kohärenz')[0]")-page.evaluate("IF08.response(10,1,1.5,2.25,550,0,.05,'Inkohärent')[0]"))<1e-12)
  tag=f"{w}x{h}_DPR{dpr}";layout(page,tag);shot(page,"HTML08_Start_"+tag)
  check("wavelength display","550" in page.locator("#thick-title").inner_text())
  for k,v in [("d","0,125"),("n0","1,4"),("n1","1,25"),("n2","2"),("lam","633"),("theta","40")]:
   enter(page,k,v);check(k+" input "+tag,abs(get(page)[k]-float(v.replace(",",".")))<1e-12)
  enter(page,"d","NaN");check("invalid",get(page)["d"]==.125)
  enter(page,"theta",99);check("clamp",get(page)["theta"]==40 and page.locator("#theta-field").input_value()=="40")
  page.locator("#d-range").evaluate("(e)=>{e.value=.4;e.dispatchEvent(new Event('input'))}");page.wait_for_timeout(100);check("slider",abs(get(page)["d"]-.4)<1e-12)
  page.select_option("#pattern",m.PATTERNS[1]);check("wedge",get(page)["pattern"]==m.PATTERNS[1] and page.locator("#span-field").is_enabled())
  enter(page,"span","2,2");check("span",get(page)["span"]==2.2)
  page.select_option("#light",m.LIGHTS[1]);check("mono",get(page)["light"]==m.LIGHTS[1]);shot(page,"HTML08_Keil_"+tag)
  page.select_option("#coherence",m.COHERENCE[1]);check("finite",get(page)["coherence"]==m.COHERENCE[1] and page.locator("#lc-field").is_enabled() and page.locator("#v-legend").is_visible());enter(page,"lc","0,15");check("Lc",get(page)["lc"]==.15);shot(page,"HTML08_Kohaerenz_"+tag)
  page.select_option("#pattern",m.PATTERNS[2]);page.select_option("#light",m.LIGHTS[0]);page.select_option("#coherence",m.COHERENCE[0]);check("rings",get(page)["pattern"]==m.PATTERNS[2]);shot(page,"HTML08_Ringe_"+tag);layout(page,tag+" rings")
  page.select_option("#pattern",m.PATTERNS[3]);check("angle rings",get(page)["pattern"]==m.PATTERNS[3] and page.locator("#span-field").is_disabled());shot(page,"HTML08_Neigung_"+tag)
  enter(page,"n0","1,5");enter(page,"n1",1);enter(page,"n2",1);shot(page,"HTML08_Steil_"+tag);check("extreme angle","74,6" in page.locator("#readout").inner_text())
  page.select_option("#coherence",m.COHERENCE[2]);check("incoherent",page.locator("#lc-field").is_disabled())
  page.click("#reset");s=get(page);check("full reset",all(abs(s[k]-v)<1e-12 for k,v in m.DEFAULT.items()) and s["pattern"]==m.PATTERNS[0] and s["coherence"]==m.COHERENCE[0] and s["light"]==m.LIGHTS[0])
  enter(page,"d",0);check("zero direct interface","Grenzfläche" in page.locator("#sketch-title").inner_text() and "R = 0 %" in page.locator("#spec-title").inner_text());shot(page,"HTML08_Null_"+tag);ctx.close()
 browser.close()
check("no JS error",not errors);check("offline no external requests",not external)
print(f"{sum(v for k,v in checks)}/{len(checks)} PASS")
(here/"HTML_checks.json").write_text(json.dumps({"checks":checks,"errors":errors,"external":external},indent=2))
assert all(v for k,v in checks),[k for k,v in checks if not v]
