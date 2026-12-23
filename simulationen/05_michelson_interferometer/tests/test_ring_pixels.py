"""IF05 actual displayed screen pixels. 20x20 independent physical footprint
quadrature and isotropic Nyquist display filter. No assertion from offscreen
canvas only: screenshot samples are actual Chromium compositor output."""
import argparse,pathlib,os,math,io,itertools
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("--html",type=pathlib.Path,default=here.parent/"simulation.html")
parser.add_argument("--output",type=pathlib.Path,default=here)
parser.add_argument("--baseline",action="store_true",help="Diagnose older SVG-image implementation, no pass claim.")
args=parser.parse_args();args.output.mkdir(exist_ok=True,parents=True)
exe=os.getenv("CHROMIUM_EXECUTABLE") or str(here.parents[2]/"release-tools/chromium")
checks=[]
def check(name,v):
    checks.append(bool(v));print("OK" if v else "FAIL",name,flush=True)
def rgbI(rgb,w):
    cols=[(130,87,206),(65,149,225),(60,191,117),(216,204,37),(237,148,59),(239,69,69)]
    hue=cols[0 if w<450 else 1 if w<495 else 2 if w<570 else 3 if w<590 else 4 if w<625 else 5]
    bg=np.array([16,20,28]);col=np.array(hue)-bg
    return float(np.dot(np.array(rgb[:3])-bg,col)/np.dot(col,col))
def reference(x,y,pixel,s,band=True):
    """Average exact geometric phase over pixel by 20x20 midpoint quadrature.
    Independent path subtraction, independent derivative, optional bandlimiting.
    """
    sub=20;q=((np.arange(sub)+.5)/sub-.5)*pixel
    rr=np.hypot(x+q[:,None],y+q[None,:]);a=s["a"]/100;d=s["d"]*1e-6;w=s["w"]*1e-9
    delta=np.hypot(a+d,rr)-np.hypot(a-d,rr)
    avg=float(np.mean(np.cos(np.pi*(delta/w+s["p"]/360))**2))
    r=math.hypot(x,y);f=abs(r*(1/math.hypot(a+d,r)-1/math.hypot(a-d,r))*pixel/w)
    t=min(1,max(0,(.5-f)/.15));tap=t*t*(3-2*t)
    return (.5+(avg-.5)*tap if band else avg),f
def physical_data(p):
    return p.evaluate("""()=>{let c=ringCanvas,b=c.getBoundingClientRect();return {w:c.width,h:c.height,box:b.toJSON(),dpr:devicePixelRatio,pixel:+c.dataset.pixelM,cycles:+c.dataset.cycles,draws:+c.dataset.draws,mode:if05.snapshot().mode,p:if05.snapshot().p}}""")
def entry(p,k,v):
    e=p.locator("#"+k+"-field");e.fill(str(v));e.press("Enter")
def state(p):return p.evaluate("if05.snapshot()")
def sample(p,box,dpr,s,save=None,band=True):
    raw=p.screenshot(scale="device",animations="disabled")
    im=Image.open(io.BytesIO(raw)).convert("RGB")
    if save:im.save(save)
    err=[];vals=[];expected=[];lost=[];res=[]
    # Device-pixel sample grid, away from the white diameter and edge.
    pos=[(x,y) for y in (.08,.17,.29,.43,.58,.72) for x in np.linspace(.05,.87,29) if x*x+y*y<=.91**2]
    shift=(0,0);source_rmse=0.;source_max=0.
    if band:
        n=p.evaluate("ringCanvas.width");pix=2*s["r"]/100/n
        left=round(box["x"]*dpr);top=round(box["y"]*dpr)
        coords=[(min(n-1,int((1+x)*n/2)),min(n-1,int((1+y)*n/2))) for x,y in pos]
        # Independently determine compositor pixel origin, not pattern phase:
        # Chromium can snap an absolute CSS canvas origin one device pixel away
        # from getBoundingClientRect. Demand an exact RGB source-pixel match,
        # searching ONLY +/- one physical pixel, and report the offset.
        locate=[(int(n*x),int(n*y)) for x,y in itertools.product(np.linspace(.35,.65,19),np.linspace(.35,.65,19)) if abs(y-.5)>.025]
        source=np.array(p.evaluate("a=>a.map(([x,y])=>if05.rasterPixel(x,y).slice(0,3))",locate),dtype=float)
        candidates=[]
        for dx,dy in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)):
            seen=np.array([im.getpixel((left+dx+x,top+dy+y)) for x,y in locate],dtype=float)
            diff=seen-source;candidates.append((float(np.sqrt(np.mean(diff*diff))),float(np.max(np.abs(diff))),dx,dy))
        source_rmse,source_max,dx,dy=min(candidates,key=lambda x:(x[0],x[1]));shift=(dx,dy)
        for xi,yi in coords:
            px=left+dx+xi;py=top+dy+yi
            xx=(xi+.5-n/2)*pix;yy=(yi+.5-n/2)*pix
            ex,f=reference(xx,yy,pix,s,True)
            v=rgbI(im.getpixel((px,py)),s["w"]);err.append(v-ex);vals.append(v);expected.append(ex)
            if f>=.5:lost.append(v)
            if f<.3:res.append(v)
    else:
        # Legacy fixed-raster SVG image has no actual device-pixel mapping.
        for x,y in pos:
            px=round((box["x"]+box["width"]*(1+x)/2)*dpr-.5)
            py=round((box["y"]+box["height"]*(1+y)/2)*dpr-.5)
            xx=((px+.5)/dpr-box["x"]-box["width"]/2)/(box["width"]/2)*s["r"]/100
            yy=((py+.5)/dpr-box["y"]-box["height"]/2)/(box["height"]/2)*s["r"]/100
            ex,f=reference(xx,yy,2*s["r"]/100/(box["width"]*dpr),s,False)
            v=rgbI(im.getpixel((px,py)),s["w"]);err.append(v-ex);vals.append(v);expected.append(ex)
            if f>=.5:lost.append(v)
            if f<.3:res.append(v)
    return {"n":len(err),"rmse":float(np.sqrt(np.mean(np.square(err)))),"max":max(map(abs,err)),"contrast":max(vals)-min(vals),"lost_n":len(lost),"lost_max":max((abs(x-.5) for x in lost),default=0),"resolved_n":len(res),"resolved_contrast":max(res)-min(res) if res else 0,"compositor_shift_px":shift,"compositor_rgb_rmse":source_rmse,"compositor_rgb_max":source_max}
def intrinsic(p,meta):
    n=meta["w"];R=meta["p"]["r"]/100;pix=2*R/n;s=meta["p"]
    coords=[(int(n*x),int(n*y)) for x,y in itertools.product((.12,.25,.35,.47,.59,.72,.83),(.18,.31,.43,.54,.69,.78)) if (2*x-1)**2+(2*y-1)**2<.85]
    seen=p.evaluate("a=>a.map(([x,y])=>if05.rasterPixel(x,y))",coords)
    errors=[]
    for (x,y),rgb in zip(coords,seen):
        xx=(x+.5-n/2)*pix;yy=(y+.5-n/2)*pix;ex,_=reference(xx,yy,pix,s)
        errors.append(rgbI(rgb,s["w"])-ex)
    return len(errors),max(map(abs,errors)),float(np.sqrt(np.mean(np.square(errors))))
def canvas_ok(meta):
    b=meta["box"];dpr=meta["dpr"];return meta["w"]==meta["h"]>=100 and abs(b["width"]*dpr-meta["w"])<.2 and abs(b["height"]*dpr-meta["h"])<.2 and abs(b["left"]*dpr-round(b["left"]*dpr))<.2 and abs(b["top"]*dpr-round(b["top"]*dpr))<.2 and abs(meta["pixel"]-2*meta["p"]["r"]/100/meta["w"])<1e-12
def format_tag(w,h,dpr):return f"{w}x{h}_DPR{str(dpr).replace('.','_')}"
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=exe,headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--no-proxy-server"]);print("BROWSER",browser.version,flush=True)
    errors=[];remote=[]
    sizes=[(1024,768)] if args.baseline else [(1024,768),(1366,768),(1920,1080)]
    for ww,hh in sizes:
      for dpr in (1,1.25,1.5,2):
        tag=format_tag(ww,hh,dpr)
        ctx=browser.new_context(viewport={"width":ww,"height":hh},device_scale_factor=dpr,offline=True)
        p=ctx.new_page();p.on("pageerror",lambda e:errors.append(str(e)));p.on("console",lambda x:errors.append(x.text) if x.type=="error" else None);p.on("request",lambda r:remote.append(r.url) if r.url.startswith(("http:","https:")) else None)
        p.goto(args.html.resolve().as_uri());p.wait_for_function("window.if05!==undefined")
        p.locator("#mode").select_option("1");p.wait_for_timeout(120)
        if not args.baseline:p.evaluate("window.originalCanvas=ringCanvas")
        for label,par in (("Standard",{}),("Dicht",{"d":120,"w":380,"a":20,"r":15}),("KleinerRadius",{"d":-20,"w":780,"a":80,"r":5})):
            for k,v in par.items():entry(p,k,v)
            p.wait_for_timeout(100)
            if args.baseline:
                box=p.locator("#ring image").bounding_box();s=state(p)["p"]
                x=sample(p,box,dpr,s,save=args.output/f"IF05_HTML_Ring_Vorher_{label}_{tag}.png" if label=="Dicht" and dpr in (1,2) else None,band=False);print("BASELINE",tag,label,x,flush=True);continue
            meta=physical_data(p);s=meta["p"];n,err,rmse=intrinsic(p,meta)
            save=args.output/f"IF05_HTML_Ring_{label}_{tag}.png" if label in ("Standard","Dicht") and ((ww==1024 and dpr in (1,1.25,1.5,2)) or (ww==1366 and dpr==1.25) or (ww==1920 and dpr==2)) else None
            x=sample(p,meta["box"],dpr,s,save)
            print("PIXELS",tag,label,"canvas",meta["w"],"cycles/pixel",meta["cycles"],"intrinsic",n,err,rmse,"display",x,flush=True)
            check(f"Physical canvas and persistent node {tag} {label}",canvas_ok(meta) and p.evaluate("originalCanvas===ringCanvas") and p.locator("#ring image").count()==0)
            check(f"Intrinsic pixel quadrature {tag} {label}",err<.025 and rmse<.008)
            check(f"Actually displayed screenshot pixels {tag} {label}",x["rmse"]<.012 and x["max"]<.06 and x["compositor_rgb_rmse"]<1 and x["compositor_rgb_max"]<=4 and (x["lost_n"]==0 or x["lost_max"]<.02))
            if label=="Standard":check(f"Clearly visible full-contrast standard rings {tag}",x["contrast"]>.92)
            if label=="Dicht":check(f"Dense pattern truthful sampling limit {tag}",meta["cycles"]<.5 or ("Auflösungsgrenze" in p.locator("#screenNote").inner_text() and x["lost_n"]>0 and x["lost_max"]<.12))
        if not args.baseline:
            # Repeated actual mode selections following focused fields and
            # reset; same visible canvas persists, no SVG-image fallback.
            for j in range(3):
                p.locator("#mode").select_option("0");p.locator("#mode").select_option("1");p.wait_for_timeout(60)
            meta=physical_data(p);x=sample(p,meta["box"],dpr,meta["p"])
            check(f"Three repeated mode changes, actual default rings {tag}",state(p)["p"]["d"]==25 and p.evaluate("originalCanvas===ringCanvas") and x["contrast"]>.92 and x["rmse"]<.012 and x["compositor_rgb_rmse"]<1)
            # d=0 gives genuinely uniform bright or dark field (actual screenshot pixels).
            entry(p,"d",0);entry(p,"p",0);meta=physical_data(p);x=sample(p,meta["box"],dpr,meta["p"]);check(f"Uniform bright equal arms {tag}",x["rmse"]<.01 and x["contrast"]<.01)
            entry(p,"p",180);meta=physical_data(p);x=sample(p,meta["box"],dpr,meta["p"]);check(f"Uniform dark equal arms {tag}",x["rmse"]<.01 and x["contrast"]<.01)
            p.locator("#reset").click();meta=physical_data(p);before=meta["draws"];p.locator("#play").click();p.wait_for_timeout(400)
            im=Image.open(io.BytesIO(p.screenshot(scale="device",animations="disabled"))).convert("RGB");meta=physical_data(p);box=meta["box"]
            px=round((box["x"]+box["width"]*.65)*dpr);py=round((box["y"]+box["height"]*.63)*dpr)
            color=im.getpixel((px,py));check(f"Animation paints actual visible canvas {tag}",meta["draws"]>before and state(p)["running"] and max(color)<245 and state(p)["p"]["d"]>25)
            p.locator("#play").click();p.wait_for_timeout(80);meta=physical_data(p);x=sample(p,meta["box"],dpr,meta["p"])
            check(f"Paused frame visible and current {tag}",not state(p)["running"] and x["rmse"]<.012 and x["compositor_rgb_rmse"]<1)
        ctx.close()
    if not args.baseline:
        for dpr in (1,1.25,1.5,2):
            ctx=browser.new_context(viewport={"width":1024,"height":768},device_scale_factor=dpr,offline=True)
            p=ctx.new_page();p.goto(args.html.resolve().as_uri());p.wait_for_function("window.if05!==undefined");p.locator("#mode").select_option("1");p.evaluate("window.originalCanvas=ringCanvas")
            sizes_seen=[]
            for ww,hh in ((1024,768),(1366,768),(1920,1080),(1024,768)):
                p.set_viewport_size({"width":ww,"height":hh});p.wait_for_timeout(180);meta=physical_data(p);sizes_seen.append(meta["w"]);x=sample(p,meta["box"],dpr,meta["p"])
                check(f"Actual resize {format_tag(ww,hh,dpr)}",canvas_ok(meta) and p.evaluate("ringCanvas===originalCanvas") and x["contrast"]>.92 and x["rmse"]<.012 and x["compositor_rgb_rmse"]<1)
            check(f"Backing size increases and returns at DPR {dpr}",sizes_seen[2]>sizes_seen[0] and sizes_seen[-1]==sizes_seen[0])
            ctx.close()
        check("No JS runtime / external network errors",not errors and not remote);print("ERRORS",errors,"REMOTE",remote,flush=True)
    browser.close()
if not args.baseline:
    print(f"RESULT {sum(checks)}/{len(checks)}",flush=True);assert all(checks)
