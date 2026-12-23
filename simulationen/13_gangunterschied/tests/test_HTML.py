import os,math,itertools,hashlib,importlib.util,pathlib,json
from decimal import Decimal,localcontext
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent;html=here.parent/"simulation.html";src=here.parents[1]/"13/gangunterschied.py"
if not src.exists():src=here.parent/"gangunterschied.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="55e9641ce6865b796bdf8d27c4970bb99a5356cd87ee83b38a436dcc65e1b0cc"
spec=importlib.util.spec_from_file_location("approved",src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks=[];errors=[];external=[]
def check(k,ok):checks.append((k,bool(ok)));print("PASS" if ok else "FAIL",k,flush=True)
def enter(page,k,val):
 p=page.locator("#"+k+"-field");p.fill(str(val));p.press("Enter");page.wait_for_timeout(40)
def get(page):return page.evaluate("IF13.readState()")
def layout(page,name):
 v=page.evaluate("""()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,bad:[...document.querySelectorAll('input,button,select,.panel,h2,canvas')].filter(e=>e.getClientRects().length).filter(e=>{let b=e.getBoundingClientRect();return b.x< -1||b.right>innerWidth+1||b.bottom>innerHeight+1||b.y< -1}).map(e=>e.id||e.tagName)})""")
 check(name+" Layout",v["sw"]<=v["w"]+1 and v["sh"]<=v["h"]+1 and not v["bad"])
def shot(page,name):page.wait_for_timeout(100);page.screenshot(path=str(here/(name+".png")))
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM","/usr/bin/chromium"),headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"])
 for j,(w,h,dpr) in enumerate([(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,2)]):
  ctx=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,offline=True)
  page=ctx.new_page();page.on("pageerror",lambda e:errors.append(str(e)));page.on("request",lambda r:external.append(r.url) if r.url.startswith(("http:","https:")) else None)
  page.goto(html.as_uri());page.wait_for_timeout(250);check(str(w)+" direct file open",page.title().startswith("13") and page.evaluate("typeof IF13")=="object")
  if j==0:
   rows=list(itertools.product((0,.01,1,2.4,4),(-4,-2,-.01,0,.01,2,4),(-3,-.001,0,.001,3)))
   got=page.evaluate("rows=>rows.map(a=>[IF13.geometry(...a),IF13.equality(...a)])",rows);ok=True;ind=True
   for (d,x,y),(r,c) in zip(rows,got):
    ok&=np.allclose(r,m.geometry(d,x,y),atol=2e-13) and c==m.equality(d,x,y)
    with localcontext() as ctxd:
     ctxd.prec=45;D,X,Y=map(lambda a:Decimal(str(a)),(d,x,y));r1=((X+D/2)**2+Y**2).sqrt();r2=((X-D/2)**2+Y**2).sqrt()
     ind&=np.allclose(r,[float(r1),float(r2),float(r2-r1)],atol=2e-13) and abs(r[2])<=d+1e-14
   check(f"{len(rows)} exact Python geometry/equality cases",ok);check("independent Decimal roots and bound",ind)
   params=list(itertools.product((.1,1,2.8),range(-180,181,15)))
   got=page.evaluate("rows=>rows.map(a=>IF13.circlePoint(...a))",params);check(f"{len(params)} circle cases incl cardinal angles",all(np.allclose(x,m.circle_point(*p),atol=2e-13) for x,p in zip(got,params)))
   check("16 presets",page.evaluate("()=>[0,.1,2,4].flatMap(d=>['bisector','between','left','right'].map(k=>IF13.preset(d,k)))")==[list(m.preset(d,k)) for d in (0,.1,2,4) for k in ("bisector","between","left","right")])
  tag=f"{w}x{h}_DPR{dpr}";layout(page,tag);shot(page,"HTML13_Start_"+tag)
  for k,v in [("d","2,4"),("x","-1,2"),("y","0,9")]:
   enter(page,k,v);check(k+" input "+tag,abs(get(page)[k]-float(v.replace(",",".")))<1e-12)
  enter(page,"d","NaN");check("invalid",get(page)["d"]==2.4)
  enter(page,"d",99);check("clamp",get(page)["d"]==4 and page.locator("#d-field").input_value()=="4")
  page.locator("#d-range").evaluate("(e)=>{e.value=2;e.dispatchEvent(new Event('input'))}");page.wait_for_timeout(60);check("slider",get(page)["d"]==2)
  b=page.evaluate("IF13.getBox()");r=page.locator("#field").bounding_box();X=lambda x:r["x"]+b["L"]+(x+4.15)/8.3*b["W"];Y=lambda y:r["y"]+b["T"]+(3.15-y)/6.3*b["H"]
  page.mouse.move(X(.8),Y(1.2));page.mouse.down();page.mouse.move(X(2.4),Y(-.01),steps=5);page.mouse.up();page.wait_for_timeout(60);check("actual drag with snap",abs(get(page)["x"]-2.4)<.03 and get(page)["y"]==0)
  for k in ("bisector","between","left","right"):
   page.click("#"+k);s=get(page);check("preset "+k,(s["x"],s["y"])==m.preset(s["d"],k));check("preset equality "+k,page.evaluate("IF13.equality(...[IF13.readState().d,IF13.readState().x,IF13.readState().y])")==m.equality(s["d"],s["x"],s["y"]))
  shot(page,"HTML13_Rechts_"+tag)
  page.click("#play");page.wait_for_timeout(100);check("circle start",get(page)["running"] and get(page)["mode"]=="Kreisbahn");page.click("#play");check("pause",not get(page)["running"])
  enter(page,"r","2,4")
  for phi,xy in [(90,(0,2.4)),(180,(-2.4,0)),(0,(2.4,0))]:
   enter(page,"phi",phi);s=get(page);check("cardinal "+str(phi),(s["x"],s["y"])==xy)
  enter(page,"speed","0,25");page.click("#play");page.wait_for_timeout(250);check("animated angle",0<get(page)["phi"]<180 and get(page)["running"]);page.click("#play");p=get(page)["phi"];page.wait_for_timeout(100);check("pause stable",get(page)["phi"]==p and not get(page)["running"]);shot(page,"HTML13_Kreis_"+tag);layout(page,tag+" circle")
  page.mouse.click(X(.7),Y(.8));page.wait_for_timeout(60);check("drag exits circle",get(page)["mode"]=="Frei" and not get(page)["running"])
  enter(page,"d",0);check("coincident case","zusammen" in page.locator("#explanation").inner_text());shot(page,"HTML13_Null_"+tag)
  page.click("#reset");s=get(page);check("full reset",s["d"]==2 and s["x"]==1.4 and s["y"]==1.7 and s["mode"]=="Frei" and not s["running"]);ctx.close()
 browser.close()
check("no JS error",not errors);check("offline no external requests",not external)
print(f"{sum(v for k,v in checks)}/{len(checks)} PASS")
(here/"HTML_checks.json").write_text(json.dumps({"checks":checks,"errors":errors,"external":external},indent=2))
assert all(v for k,v in checks),[k for k,v in checks if not v]
