import os,sys,math,itertools,hashlib,importlib.util,pathlib,json
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent;html=here.parent/"simulation.html";src=here.parents[1]/"01/interferenz_im_raum.py"
if not src.exists():src=here.parent/"interferenz_im_raum.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="f29310c0e6db90c2726111ff31b023125c01bd45117a8887080b5a4c3f683396"
spec=importlib.util.spec_from_file_location("approved",src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks=[];errors=[];external=[]
def check(k,ok):
    checks.append((k,bool(ok)));print("PASS" if ok else "FAIL",k,flush=True)
def enter(page,k,val):
    p=page.locator("#"+k+"-field");p.fill(str(val));p.press("Enter");page.wait_for_timeout(40)
def get(page):return page.evaluate("IF01.readState()")
def layout(page,name):
    v=page.evaluate("""()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,bad:[...document.querySelectorAll('input,button,select,.panel,h2,canvas')].filter(e=>e.getClientRects().length).filter(e=>{let b=e.getBoundingClientRect();return b.x< -1||b.right>innerWidth+1||b.bottom>innerHeight+1||b.y< -1}).map(e=>e.id||e.tagName)})""")
    check(name+" Layout",v["sw"]<=v["w"]+1 and v["sh"]<=v["h"]+1 and not v["bad"])
def shot(page,name):page.wait_for_timeout(100);page.screenshot(path=str(here/(name+".png")))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM","/usr/bin/chromium"),headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"])
    for j,(w,h,dpr) in enumerate([(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,2)]):
        ctx=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,offline=True)
        page=ctx.new_page();page.on("pageerror",lambda e:errors.append(str(e)));page.on("request",lambda r:external.append(r.url) if r.url.startswith(("http:","https:")) else None)
        page.goto(html.as_uri());page.wait_for_timeout(350);check(str(w)+" direct file open",page.title().startswith("01") and page.evaluate("typeof IF01")=="object")
        if j==0:
            rows=list(itertools.product((-.5,0,1.3),(0,.7),(0,.4,.8,2.4),(.3,.8,1.8),(-180,0,45,180),(1,2),(False,True)))
            got=page.evaluate("rows=>rows.map(a=>IF01.phasors(...a))",rows);ok=True;ind=True
            for row,a in zip(rows,got):
                ref=m.phasors(*row)
                for q,v in zip(a,ref):
                    if math.isfinite(abs(v)):ok&=abs(complex(*q)-v)<2e-12
                    else:ok&=all(z is None or math.isnan(z) for z in q)
                x,y,d,lam,phase,n,spread=row
                if not spread and n==2:
                    r1=math.hypot(x+d/2,y);r2=math.hypot(x-d/2,y);refp=2+2*math.cos(math.radians(phase)-2*math.pi*(r2-r1)/lam)
                    ind&=abs(abs(complex(*a[0])+complex(*a[1]))**2-refp)<2e-11
            check(f"{len(rows)} exact Python phasor cases",ok);check("independent intensity formula",ind)
            params=list(itertools.product((0,.399,.4,.8,1.2,2.4),(.3,.8,1.8),(-180,0,45,180),(0,.5)))
            got=page.evaluate("rows=>rows.map(a=>IF01.conditions(...a))",params)
            check(f"{len(params)} path alignment conditions",all(np.allclose(x,m.conditions(*p),atol=1e-12) for x,p in zip(got,params)))
            lrows=[(delta,d) for d in (.4,.8,1.2,2.4) for _,delta in m.conditions(d,.8,0,.5)]
            got=page.evaluate("rows=>rows.map(a=>IF01.locus(...a))",lrows)
            check("hyperbola coordinates and degenerate rays",all(np.allclose(np.array(a),np.array(m.locus(*p)).T,atol=1e-10) for a,p in zip(got,lrows)))
            c=page.evaluate("[-2,0,2].map(x=>IF01.color(x))");check("blue negative white zero red positive",c[0][2]>c[0][0] and min(c[1])>240 and c[2][0]>c[2][2])
        tag=f"{w}x{h}_DPR{dpr}";layout(page,tag);shot(page,"HTML01_Start_"+tag)
        check("no AB intensity profile",page.locator("#field").count()==1 and page.locator("canvas").count()==3 and "keine Intensität" in page.locator("#scaleTitle").inner_text())
        for k,v in [("d","0,8"),("lam","0,8"),("phase","90"),("px","-1,2"),("py","0,9")]:
            enter(page,k,v);check(k+" input "+tag,abs(get(page)[k]-float(v.replace(",",".")))<1e-12)
        enter(page,"d","NaN");check("invalid",get(page)["d"]==.8)
        enter(page,"d",99);check("clamp",get(page)["d"]==2.4 and page.locator("#d-field").input_value()=="2,4")
        page.locator("#d-range").evaluate("(e)=>{e.value=.4;e.dispatchEvent(new Event('input'))}");page.wait_for_timeout(80);check("slider",abs(get(page)["d"]-.4)<1e-12)
        b=page.evaluate("IF01.getBox()");r=page.locator("#field").bounding_box();X=lambda x:r["x"]+b["L"]+(x+3)/6*b["W"];Y=lambda y:r["y"]+b["T"]+(2.2-y)/4.4*b["H"]
        page.mouse.move(X(.8),Y(1.2));page.mouse.down();page.mouse.move(X(-.7),Y(.6),steps=5);page.mouse.up();page.wait_for_timeout(80);check("actual drag",abs(get(page)["px"]+.7)<.03 and abs(get(page)["py"]-.6)<.03)
        page.check("#lock");page.wait_for_timeout(50);page.mouse.click(X(.4),Y(-.7));page.wait_for_timeout(80);check("AB lock",get(page)["px"]==2.4 and abs(get(page)["py"]+.7)<.03)
        page.select_option("#mode",m.MODES[2]);check("sound mode",get(page)["lock"] and get(page)["mode"]==m.MODES[2])
        page.check('[name=n][value="1"]');check("single sender",get(page)["n"]==1);page.check('[name=n][value="2"]')
        page.check('[name=show][value=Amplitude]');page.uncheck("#lines");page.wait_for_timeout(80);check("amplitude and lines",get(page)["show"]=="Amplitude" and not get(page)["lines"] and "Schwingungsamplitude" in page.locator("#scaleTitle").inner_text());shot(page,"HTML01_Schall_"+tag);layout(page,tag+" sound")
        enter(page,"pos",125);check("seek",get(page)["pos"]==125)
        page.click("#rewind");page.click("#play");page.wait_for_timeout(350);check("play",get(page)["running"] and get(page)["pos"]>0);page.click("#play");p=get(page)["pos"];page.wait_for_timeout(120);check("pause",not get(page)["running"] and get(page)["pos"]==p)
        page.click("#rewind");check("rewind",get(page)["pos"]==0);page.click("#reset");check("full reset",get(page)["d"]==1.2 and get(page)["n"]==2 and get(page)["show"]=="Momentanbild" and not get(page)["lock"])
        enter(page,"d",0);enter(page,"phase",180);enter(page,"pos",50);page.wait_for_timeout(80);shot(page,"HTML01_Null_"+tag);check("coincident case","überall" in page.locator("#field-title").inner_text())
        ctx.close()
    browser.close()
check("no JS error",not errors);check("offline no external requests",not external)
print(f"{sum(v for k,v in checks)}/{len(checks)} PASS")
(here/"HTML_checks.json").write_text(json.dumps({"checks":checks,"errors":errors,"external":external},indent=2))
assert all(v for k,v in checks),[k for k,v in checks if not v]
