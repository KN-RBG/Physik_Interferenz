"""IF05 actual local/offline Chromium, reference and Python parity."""
import argparse,sys,pathlib,math,itertools,os,time
from decimal import Decimal as D, localcontext
import numpy as np
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser()
here=pathlib.Path(__file__).resolve().parent
parser.add_argument("--html",type=pathlib.Path,default=here.parent/"simulation.html")
parser.add_argument("--python",type=pathlib.Path,default=here.parents[1]/"05/michelson_interferometer.py")
parser.add_argument("--output",type=pathlib.Path,default=here)
args=parser.parse_args();args.output.mkdir(exist_ok=True,parents=True)
import importlib.util
spec=importlib.util.spec_from_file_location("michelson",args.python);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks=[]
def check(name,v):
    checks.append(bool(v));print("OK" if v else "FAIL",name,flush=True)
def browse(executable):
    return {"executable_path":str(executable),"headless":True,"args":["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--no-proxy-server"]}
exe=os.getenv("CHROMIUM_EXECUTABLE") or str(here.parents[2]/"release-tools/chromium")
with sync_playwright() as pw:
    browser=pw.chromium.launch(**browse(exe));errors=[];remote=[]
    context=browser.new_context(viewport={"width":1366,"height":768},device_scale_factor=1,offline=True)
    def observe(page):
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" else None)
        page.on("request",lambda req:remote.append(req.url) if req.url.startswith(("http:","https:")) else None)
    page=context.new_page();observe(page);page.goto(args.html.resolve().as_uri());page.wait_for_function("window.if05 !== undefined",timeout=10000);page.wait_for_timeout(200)
    print("BROWSER",browser.version, flush=True)
    def state(pg=page):return pg.evaluate("if05.snapshot()")
    def entry(k,v,pg=page):
        loc=pg.locator("#"+k+"-field");loc.fill(str(v));loc.press("Enter");pg.wait_for_timeout(75)
    def choose(i,pg=page):pg.locator("#mode").select_option(str(i));pg.wait_for_timeout(100)
    def shot(name,pg=page):pg.screenshot(path=str(args.output/name),full_page=True,animations="disabled")
    def close(a,b,tol=1e-10):return abs(a-b)<=tol
    # High-precision independent geometry and phase on same exact parameter set.
    rows=list(itertools.product((.2,.35,.8),(-120e-6,-25e-6,-1e-12,0,1e-12,25e-6,120e-6),(0,.003,.05,.12,.15),(380e-9,633e-9,780e-9),(-180,-30,0,90,180)))
    values=page.evaluate("rows=>rows.map(([a,d,r,w,p])=>[if05.pathDifference(r,a,d),if05.ringCurve(r,a,d,w,p)])",rows)
    mx=mi=px=pi=0
    with localcontext() as ctx:
        ctx.prec=60
        for (a,d,r,w,p),(z,I) in zip(rows,values):
            A,DD,R,W,P=map(lambda x:D(str(x)),(a,d,r,w,p));ref=((A+DD)**2+R*R).sqrt()-((A-DD)**2+R*R).sqrt()
            independent=(1+math.cos(2*math.pi*float((ref/W+P/360)%1)))/2
            mx=max(mx,abs(z-float(ref)));mi=max(mi,abs(I-independent));px=max(px,abs(z-float(m.path_difference(r,a,d))));pi=max(pi,abs(I-float(m.ring_curve(r,a,d,w,p))))
    check(f"{len(rows)} exact geometry and intensity cases vs Python + independent 60-digit decimal; max δ {mx:.3g} m / I {mi:.3g}, parity {px:.3g}/{pi:.3g}",mx<5e-19 and mi<2e-12 and px<5e-19 and pi<2e-12)
    cases=[]
    for l,d0,k,frac in itertools.product((4e-3,8.575e-3,15e-3,380e-9,633e-9,780e-9),(-.003,0,.0012),range(-12,13),(0,.18,.85)):
        d=d0+math.copysign((abs(k)+frac)*l/2,k);cases.append([d,d0,l,k])
    out=page.evaluate("r=>r.map(([d,d0,l,k])=>if05.lastEqualPhase(d,d0,l))",cases)
    check(f"{len(cases)} signed measurement cycles vs independent counts + Python",all(n==k==m.last_equal_phase(d,d0,l)[0] and abs(e-m.last_equal_phase(d,d0,l)[1])<2e-17 and (not n or abs(2*abs(e-d0)/abs(n)-l)<2e-17) for (d,d0,l,k),(n,e) in zip(cases,out)))
    check("Zero displacement uniform bright/dark, central 2Δs, invalid lengths",page.evaluate("""()=>[0,.01,.15].every(r=>if05.ringCurve(r,.35,0,633e-9)===1&&if05.ringCurve(r,.35,0,633e-9,180)<1e-20)&&Math.abs(if05.pathDifference(0,.35,-25e-6)+50e-6)<1e-18&&(()=>{try{if05.pathDifference(0,.1,.2);return false}catch{return true}})()"""))
    check("Initial ultrasound and parameters",state()["p"]==m.defaults(0) and state()["mode"]==0 and state()["marker"]==0)
    check("Local offline document and title",page.title().startswith("05 – Michelson") and page.url.startswith("file:") and page.evaluate("navigator.onLine") is False)
    entry("d","42,875");s=state();check("Decimal comma, ten cycles, correct λ",s["p"]["d"]==42.875 and page.locator("#measure").get_attribute("data-n")=="10" and close(float(page.locator("#measure").get_attribute("data-measurement")),8.575e-3,1e-14))
    check("Progressive curve and center value",int(page.locator("#chartC").get_attribute("data-points"))>1000 and close(float(page.locator("#chartC").get_attribute("data-value")),1))
    shot("IF05_HTML_Ultraschall_1366x768.png")
    page.locator("#mark").click();check("Messnullpunkt",state()["marker"]==42.875)
    entry("d","38,5875");check("Backwards one cycle",page.locator("#measure").get_attribute("data-n")=="1")
    entry("p","180");check("Phase resets marker",state()["marker"]==state()["p"]["d"])
    entry("d","0");check("Dark at p=180",float(page.locator("#chartC").get_attribute("data-value"))<1e-20)
    entry("d","NaN");check("Invalid value retained",state()["p"]["d"]==0 and "Ungültige" in page.locator("#info").inner_text())
    entry("d","999");check("Clamped direct field",state()["p"]["d"]==60)
    # Actual keyboard and mouse controls on native range
    page.locator("#w-range").focus();page.keyboard.press("Home");page.keyboard.press("ArrowRight");check("Keyboard steps",close(state()["p"]["w"],4.025) and page.locator("#w-field").input_value()=="4,025")
    r=page.locator("#w-range").bounding_box();page.mouse.click(r["x"]+r["width"]*.65,r["y"]+r["height"]/2);check("Mouse slider sync",state()["p"]["w"]>4.1 and close(float(page.locator("#w-range").input_value()),state()["p"]["w"]))
    page.locator("#rewind").click();check("Anfang",state()["p"]["d"]==state()["marker"]==0)
    entry("speed","2");page.locator("#play").click();page.wait_for_timeout(900);v=state();check("Actual timer",v["running"] and v["p"]["d"]>0)
    page.locator("#play").click();v=state();page.wait_for_timeout(400);check("Pause",not state()["running"] and close(v["p"]["d"],state()["p"]["d"]))
    page.locator("#reset").click();check("Ultrasound all start values",state()["p"]==m.defaults(0) and state()["speed"]==1 and state()["marker"]==0)
    entry("d","59,9");page.locator("#play").click();page.wait_for_timeout(500);check("Automatic end",state()["p"]["d"]==60 and not state()["running"])
    choose(1);check("Laser defaults, mode panels visible",state()["p"]==m.defaults(1) and page.locator("#ring").is_visible() and not page.locator("#measure").is_visible())
    check("Raster real image + synchronized radial curve",page.locator("#ringCanvas").is_visible() and page.locator("#ring image").count()==0 and int(page.locator("#chartD").get_attribute("data-points"))==1401 and close(float(page.locator("#ring").get_attribute("data-center")),float(page.locator("#chartD").get_attribute("data-center"))))
    shot("IF05_HTML_Laser_1366x768.png")
    entry("d","0");check("Uniform bright center and edge",page.evaluate("()=>{let n=ringCanvas.width,m=Math.floor(n/2);return if05.rasterPixel(m,m).join(',')===if05.rasterPixel(Math.floor(n*.7),m).join(',')}") and close(float(page.locator("#ring").get_attribute("data-center")),1))
    entry("p","180");check("Uniform dark canvas",page.evaluate("()=>{let m=Math.floor(ringCanvas.width/2);return if05.rasterPixel(m,m).join(',')==='16,20,28,255'}"))
    entry("p","0");entry("d","-35");check("Source ordering reverses",float(page.locator("#chartC").get_attribute("data-source1"))>float(page.locator("#chartC").get_attribute("data-source2")))
    entry("a","20");entry("r","15");entry("w","380");check("Laser controls",state()["p"]=={"w":380,"d":-35,"a":20,"r":15,"p":0})
    shot("IF05_HTML_Laser_Grenzwerte_1366x768.png")
    page.locator("#reset").click();check("Laser reset",state()["p"]==m.defaults(1) and state()["marker"]==25 and state()["speed"]==1)
    page.locator("#play").click();page.wait_for_timeout(1150);check("Laser timer",state()["running"] and state()["p"]["d"]>25)
    page.locator("#play").click();v=state()["p"]["d"];page.wait_for_timeout(300);check("Laser pause",not state()["running"] and close(state()["p"]["d"],v))
    page.locator("#rewind").click();check("Laser Anfang",state()["p"]["d"]==state()["marker"]==0)
    context.close()
    def layout(pg,ww,hh,expect_scroll=False):
        result=pg.evaluate("""({ww,hh})=>{
          let out=[]; for (let node of document.querySelectorAll('svg:not([hidden])')){let vb=node.getBoundingClientRect();if(vb.width<=0||vb.height<=0)continue;for(let t of node.querySelectorAll('text')){let b=t.getBoundingClientRect();if(b.left<vb.left-2||b.top<vb.top-2||b.right>vb.right+2||b.bottom>vb.bottom+2){out.push([node.id,t.textContent,Math.round(b.x-vb.x),Math.round(b.y-vb.y),Math.round(b.width),Math.round(b.height),vb.width,vb.height])}}}
          return {width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,overflow:out,controls:[...document.querySelectorAll('button,input,select')].every(e=>{let b=e.getBoundingClientRect();return b.width>0&&b.height>0&&b.left>=-1&&b.right<=ww+1}),panels:[...document.querySelectorAll('.panel')].every(e=>e.scrollWidth<=e.clientWidth+2&&e.scrollHeight<=e.clientHeight+2)}
        }""",{"ww":ww,"hh":hh})
        print("LAYOUT",ww,hh,result,flush=True)
        return result["width"]<=ww+1 and (expect_scroll or result["height"]<=hh+1) and result["controls"] and result["panels"] and not result["overflow"]
    for ww,hh,dpr in ((1024,768,1),(1366,768,1.25),(1920,1080,1),(1280,720,1.5),(1024,768,2),(390,844,2)):
        cx=browser.new_context(viewport={"width":ww,"height":hh},device_scale_factor=dpr,offline=True);pg=cx.new_page();observe(pg);pg.goto(args.html.resolve().as_uri());pg.wait_for_function("window.if05 !== undefined")
        for i,name in ((0,"Ultraschall"),(1,"Laser")):
            choose(i,pg)
            check(f"Mode reset after focused field {name} {ww}×{hh} DPR {dpr}",pg.evaluate("if05.snapshot().p")==m.defaults(i))
            if i==0:entry("d","42,875",pg)
            pg.wait_for_timeout(100);check(f"Layout {name} {ww}×{hh} DPR {dpr}",layout(pg,ww,hh,ww<861))
            shot(f"IF05_HTML_{name}_{ww}x{hh}_DPR{str(dpr).replace('.','_')}.png",pg)
        cx.close()
    check("No JS runtime or external network errors",not errors and not remote)
    print("ERRORS",errors,"REMOTE",remote,flush=True);browser.close()
print(f"RESULT {sum(checks)}/{len(checks)}",flush=True)
assert all(checks)
