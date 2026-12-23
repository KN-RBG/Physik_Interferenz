"""IF12 actual Chromium local/offline, independent reference and Python parity."""
import argparse,sys,pathlib,math,itertools,os
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("--html",type=pathlib.Path,default=here.parent/"simulation.html")
parser.add_argument("--python",type=pathlib.Path,default=here.parents[1]/"12/bragg_debye_scherrer.py")
parser.add_argument("--output",type=pathlib.Path,default=here)
args=parser.parse_args();args.output.mkdir(exist_ok=True,parents=True)
import importlib.util
spec=importlib.util.spec_from_file_location("bragg",args.python);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks=[]
def check(name,v):
    checks.append(bool(v));print("OK" if v else "FAIL",name,flush=True)
exe=os.getenv("CHROMIUM_EXECUTABLE") or "/tmp/if-chromium"
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=exe,headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--no-proxy-server"]);errors=[];remote=[]
    context=browser.new_context(viewport={"width":1366,"height":768},device_scale_factor=1,offline=True)
    def observe(page):
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" else None)
        page.on("request",lambda req:remote.append(req.url) if req.url.startswith(("http:","https:")) else None)
    page=context.new_page();observe(page);page.goto(args.html.resolve().as_uri());page.wait_for_function("window.if12 !== undefined",timeout=10000);page.wait_for_timeout(150)
    print("BROWSER",browser.version, flush=True)
    def state(pg=page):return pg.evaluate("if12.snapshot()")
    def entry(k,v,pg=page):
        loc=pg.locator("#"+k+"-field");loc.fill(str(v));loc.press("Enter");pg.wait_for_timeout(70)
    def choose(i,pg=page):pg.locator("#mode").select_option(str(i));pg.wait_for_timeout(100)
    def shot(name,pg=page):pg.screenshot(path=str(args.output/name),full_page=True,animations="disabled")
    def close(a,b,tol=1e-10):return abs(a-b)<=tol
    # Compare independently summed complex phasors and exact Python response.
    rows=list(itertools.product((80,200,400),(50,154,250),(1,2,3,8,17,40),np.linspace(0,90,241).tolist()))
    values=page.evaluate("rows=>rows.map(([d,w,N,t])=>[if12.intensity(t,d,w,N),...if12.amplitude(t,d,w,N)])",rows)
    mx=px=ph=0
    for (d,w,N,t),(I,re,im) in zip(rows,values):
        delta=2*d*math.sin(math.radians(t));phs=2*math.pi*delta/w
        sr=math.fsum(math.cos(j*phs) for j in range(N))/N;si=math.fsum(math.sin(j*phs) for j in range(N))/N
        ref=sr*sr+si*si;mx=max(mx,abs(I-ref));px=max(px,abs(I-float(m.intensity(t,d,w,N))));ph=max(ph,abs(re-sr),abs(im-si))
    check(f"{len(rows)} direct complex sums + Python parity: I {mx:.3g}, parity {px:.3g}, phasor {ph:.3g}",mx<1e-12 and px<1e-12 and ph<1e-12)
    cases=list(itertools.product((80,100,200,400),(50,100,154,200,250),range(1,17)))
    out=page.evaluate("r=>r.map(([d,w,k])=>{let t=if12.glancingAngle(k,d,w);return [t,t===null?null:if12.inferredW(t,d,k),t===null?null:if12.inferredD(t,w,k)]})",cases)
    check(f"{len(cases)} orders and inverse measurement incl. boundary/none",all((t is None and k*w>2*d and m.glancing_angle(k,d,w) is None) or (t is not None and abs(2*d*math.sin(math.radians(t))-k*w)<2e-12 and abs(t-m.glancing_angle(k,d,w))<1e-10 and abs(l-w)<2e-12 and abs(di-d)<2e-12) for (d,w,k),(t,l,di) in zip(cases,out)))
    fam=list(itertools.product((80,140,200,300,400),(50,100,154,200,250)))
    fv=page.evaluate("r=>r.map(([d,w])=>if12.powderFamilies(d,w).map(([i,di,t])=>[i,di,t,t===null?null:if12.screenRatio(2*t)]))",fam)
    count=0;ok=True
    for (d,w),ff in zip(fam,fv):
        for i,di,t,a in ff:
            ref=d/math.sqrt(i);ok&=abs(di-ref)<1e-12
            if w>2*ref:ok&=t is None
            else:
                ok&=t is not None and abs(2*ref*math.sin(math.radians(t))-w)<1e-12 and abs(t-m.glancing_angle(1,ref,w))<1e-10
                ok&=(a is None) if 2*t>=90-1e-10 else abs(math.atan(a)-math.radians(2*t))<1e-12
            count+=1
    check(f"{count} powder family, angle and projection independent/Python cases",ok)
    prow=[(t,d,w) for d,w in fam for t in np.linspace(0,180,181).tolist()]
    pv=page.evaluate("r=>r.map(([t,d,w])=>if12.powderProfile(t,d,w))",prow)
    mx=max(abs(x-float(m.powder_profile(t,d,w))) for (t,d,w),x in zip(prow,pv))
    check(f"{len(prow)} powder line-profile parity points, max {mx:.3g}",mx<2e-12)
    z=[(math.degrees(math.asin((k+1/N)/16)),400,50,N) for N in (2,3,8,17,40) for k in (0,1,3)]
    zz=page.evaluate("r=>r.map(([t,d,w,N])=>if12.intensity(t,d,w,N))",z)
    check("15 independent first zeros; N=1 constant and screen projection limits",max(zz)<1e-25 and page.evaluate("()=>[0,30,90].every(t=>if12.intensity(t,400,50,1)===1)&&if12.screenRatio(90)===null&&if12.screenRatio(135)===null&&Math.abs(if12.screenRatio(45)-1)<1e-12"))
    def lattice(pg=page):
        return pg.evaluate("""()=>{let s=document.querySelector('#lattice'),a=s.querySelector('.d-arrow'),ys=[...s.querySelectorAll('.lattice-plane')].map(e=>+e.dataset.y);return {d:+s.dataset.d,gap:+s.dataset.gap,ys,atoms:s.querySelectorAll('.lattice-atom').length,x1:+a.dataset.x1,x2:+a.dataset.x2,y1:+a.dataset.y1,y2:+a.dataset.y2,polygons:a.querySelectorAll('polygon').length,text:s.querySelector('.d-value').textContent}}""")
    def check_lattice(d,pg=page):
        l=lattice(pg);return l["d"]==d and l["atoms"]==24 and len(l["ys"])==3 and close(l["ys"][1]-l["ys"][0],l["ys"][2]-l["ys"][1]) and close(l["x1"],l["x2"]) and close(l["y1"],l["ys"][0]) and close(l["y2"],l["ys"][1]) and l["polygons"]==2 and l["text"]==f"{d} pm"
    check("Offline document title and initial Bragg mode",page.url.startswith("file:") and page.title().startswith("12 – Bragg") and page.evaluate("navigator.onLine") is False and state()["p"]==m.defaults(0))
    check("Initial lattice 3 planes, 24 atoms, perpendicular double arrow",check_lattice(200))
    entry("d","80");check("Minimum 80 pm lattice direct input",check_lattice(80));gap80=lattice()["gap"]
    check("Bragg beam plane gap synchronized at d=80 pm",close(float(page.locator("#setup").get_attribute("data-gap")),.0045*80))
    shot("IF12_HTML_Netzebenenabstand_80pm_1366x768.png")
    page.locator("#d-range").focus();page.keyboard.press("End");check("Maximum 400 pm via range",check_lattice(400))
    check("Exact 5:1 lattice gap proportional to d",close(lattice()["gap"]/gap80,5))
    check("Bragg beam plane gap synchronized at d=400 pm",close(float(page.locator("#setup").get_attribute("data-gap")),.0045*400))
    shot("IF12_HTML_Netzebenenabstand_400pm_1366x768.png")
    page.locator("#reset").click();check("Lattice and full initial model reset",check_lattice(200) and state()["p"]==m.defaults(0) and state()["scan"]==0)
    page.locator("#maximum").click();check("First theoretical maximum",close(state()["p"]["theta"],m.glancing_angle(1,200,154)) and close(float(page.locator("#chartC").get_attribute("data-value")),1))
    shot("IF12_HTML_Bragg_1366x768.png")
    t=math.degrees(math.asin((1+1/8)*154/(2*200)));entry("theta",str(t))
    check("Destructive polygon closes",math.hypot(float(page.locator("#graphicB").get_attribute("data-x")),float(page.locator("#graphicB").get_attribute("data-y")))<1e-12 and float(page.locator("#chartC").get_attribute("data-value"))<1e-20)
    shot("IF12_HTML_Bragg_Minimum_1366x768.png")
    entry("theta","25,5");check("Decimal comma entry and scan",state()["p"]["theta"]==state()["scan"]==25.5)
    entry("w","100");entry("d","200");entry("m","2");page.locator("#maximum").click();check("Second-order maximum θ=30",close(state()["p"]["theta"],30))
    check("Inverse measured λ,d",close(float(page.locator("#readout").get_attribute("data-measured-w")),100) and close(float(page.locator("#readout").get_attribute("data-measured-d")),200))
    entry("m","4");page.locator("#maximum").click();check("90° border, 180° detector",state()["p"]["theta"]==90 and "180°" in page.locator("#readout").inner_text())
    check("Bragg 90° axis endpoint explicitly shown",page.locator("#chartC text").filter(has_text="90").count()>=1)
    shot("IF12_HTML_Bragg_90Grad_1366x768.png")
    entry("m","5");page.locator("#maximum").click();check("Impossible order",state()["p"]["theta"]==90 and "kein Winkel" in page.locator("#info").inner_text())
    entry("N","1");check("N=1 no interference",int(page.locator("#chartC").get_attribute("data-orders"))==0 and close(float(page.locator("#chartC").get_attribute("data-value")),1) and "keine Interferenz" in page.locator("#readout").inner_text())
    page.locator("#maximum").click();check("N=1 no max selected","kein interferenzmaximum" in page.locator("#info").inner_text().lower())
    entry("N","40");entry("w","50");entry("d","400");entry("m","16");page.locator("#maximum").click()
    check("16 orders and fine sampled curve",state()["p"]["theta"]==90 and page.locator("#chartC .order").count()==16 and int(page.locator("#chartC").get_attribute("data-preview"))>=12001 and close(float(page.locator("#chartC").get_attribute("data-value")),1))
    shot("IF12_HTML_Bragg_VieleEbenen_1366x768.png")
    entry("theta","0");check("θ=0 no distance measurement",page.locator("#readout").get_attribute("data-measured-d")=="" and "undefiniert" in page.locator("#readout").inner_text())
    entry("theta","NaN");check("Invalid value retained",state()["p"]["theta"]==0 and "Ungültige" in page.locator("#info").inner_text())
    entry("theta","999");check("Clamped direct value",state()["p"]["theta"]==90)
    entry("N","9,8");check("Integer N via input",state()["p"]["N"]==10)
    r=page.locator("#N-range").bounding_box();page.mouse.click(r["x"]+r["width"]*.6,r["y"]+r["height"]/2);check("Mouse N range integer and synced",state()["p"]["N"]!=10 and isinstance(state()["p"]["N"],int) and close(float(page.locator("#N-range").input_value()),state()["p"]["N"]))
    page.locator("#rewind").click();check("Anfang",state()["p"]["theta"]==0 and state()["scan"]==0)
    entry("speed","2");page.locator("#play").click();page.wait_for_timeout(900);v=state();check("Real progressive scan",v["running"] and v["p"]["theta"]>0 and v["p"]["theta"]==v["scan"])
    page.locator("#play").click();v=state();page.wait_for_timeout(300);check("Pause",not state()["running"] and close(v["p"]["theta"],state()["p"]["theta"]))
    page.locator("#reset").click();check("Full Bragg reset",state()["p"]==m.defaults(0) and state()["speed"]==1 and state()["scan"]==0)
    entry("theta","89,9");page.locator("#play").click();page.wait_for_timeout(500);check("Automatic end",state()["p"]["theta"]==90 and not state()["running"])
    choose(1);check("Powder initial and base lattice",state()["p"]==m.defaults(1) and check_lattice(200))
    entry("d","140");check("Powder lattice synchronization",check_lattice(140));page.locator("#reset").click();check("Powder lattice reset",check_lattice(200))
    page.locator("#maximum").click();check("Powder rings and actual cones",page.locator("#graphicB .powder-ring").count()==3 and page.locator("#setup .cone").count()==6 and close(state()["p"]["det"],2*m.glancing_angle(1,200,154)))
    check("Powder 180° axis endpoint explicitly shown",page.locator("#chartC text").filter(has_text="180").count()>=1)
    shot("IF12_HTML_Pulver_1366x768.png")
    entry("family","3");page.locator("#maximum").click();check("Family 3 selected",close(state()["p"]["det"],2*m.powder_families(200,154)[2][2]))
    entry("det","135");check("Backward no flat projection",page.locator("#readout").get_attribute("data-screen")=="" and "Keine Vorwärtsprojektion" in page.locator("#readout").inner_text())
    entry("d","80");entry("w","250");page.locator("#maximum").click();check("Impossible powder/no rings or peaks",page.locator("#graphicB .powder-ring").count()==0 and int(page.locator("#chartC").get_attribute("data-peaks"))==0 and "kein Winkel" in page.locator("#info").inner_text())
    shot("IF12_HTML_Pulver_KeinMaximum_1366x768.png")
    page.locator("#reset").click();check("Powder full reset",state()["p"]==m.defaults(1) and state()["speed"]==1)
    page.locator("#play").click();page.wait_for_timeout(900);check("Powder actual scan",state()["running"] and state()["p"]["det"]>m.defaults(1)["det"])
    page.locator("#play").click();v=state()["p"]["det"];page.wait_for_timeout(300);check("Powder pause",not state()["running"] and close(state()["p"]["det"],v))
    page.locator("#rewind").click();check("Powder Anfang",state()["p"]["det"]==state()["scan"]==0)
    context.close()
    def layout(pg,ww,hh,expect_scroll=False):
        result=pg.evaluate("""({ww,hh})=>{
          let out=[]; for (let node of document.querySelectorAll('svg:not([hidden])')){let vb=node.getBoundingClientRect();for(let t of node.querySelectorAll('text')){let b=t.getBoundingClientRect();if(b.left<vb.left-2||b.top<vb.top-2||b.right>vb.right+2||b.bottom>vb.bottom+2){out.push([node.id,t.textContent,Math.round(b.x-vb.x),Math.round(b.y-vb.y),Math.round(b.width),Math.round(b.height),vb.width,vb.height])}}}
          return {width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,overflow:out,controls:[...document.querySelectorAll('button,input,select')].every(e=>{let b=e.getBoundingClientRect();return b.width>0&&b.height>0&&b.left>=-1&&b.right<=ww+1}),panels:[...document.querySelectorAll('.panel')].every(e=>e.scrollWidth<=e.clientWidth+2&&e.scrollHeight<=e.clientHeight+2)}
        }""",{"ww":ww,"hh":hh})
        print("LAYOUT",ww,hh,result,flush=True)
        return result["width"]<=ww+1 and (expect_scroll or result["height"]<=hh+1) and result["controls"] and result["panels"] and not result["overflow"]
    for ww,hh,dpr in ((1024,768,1),(1366,768,1.25),(1920,1080,1),(1280,720,1.5),(1024,768,2),(390,844,2)):
        cx=browser.new_context(viewport={"width":ww,"height":hh},device_scale_factor=dpr,offline=True);pg=cx.new_page();observe(pg);pg.goto(args.html.resolve().as_uri());pg.wait_for_function("window.if12 !== undefined")
        for i,name in ((0,"Bragg"),(1,"Pulver")):
            choose(i,pg);check(f"Mode reset and lattice {name} {ww}×{hh} DPR {dpr}",pg.evaluate("if12.snapshot().p")==m.defaults(i) and check_lattice(200,pg))
            pg.locator("#maximum").click();pg.wait_for_timeout(100);check(f"Layout {name} {ww}×{hh} DPR {dpr}",layout(pg,ww,hh,ww<861))
            shot(f"IF12_HTML_{name}_{ww}x{hh}_DPR{str(dpr).replace('.','_')}.png",pg)
            if i==0:entry("d","310",pg) # focus intentionally held across mode change
        cx.close()
    check("No JS runtime or external network errors",not errors and not remote)
    print("ERRORS",errors,"REMOTE",remote,flush=True);browser.close()
print(f"RESULT {sum(checks)}/{len(checks)}",flush=True)
assert all(checks)
