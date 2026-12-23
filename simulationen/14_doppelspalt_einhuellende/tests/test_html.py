from pathlib import Path
from dataclasses import replace,asdict
import sys,hashlib,math,os,tempfile,subprocess
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).parent;src=here.parent.parent/'14'/'doppelspalt_einhuellende.py';assert hashlib.sha256(src.read_bytes()).hexdigest()=="a7ee750c4c1f8699426be8047d35f841a34535219a43ef08cc054b0ac21ec406"
sys.path.insert(0,str(src.parent));import doppelspalt_einhuellende as m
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
 state=lambda:p.evaluate('IF14.snapshot()')
 def field(k,v):p.locator('#'+k+'-field').fill(str(v));p.locator('#'+k+'-field').press('Enter')
 def shot(name):p.wait_for_timeout(100);p.screenshot(path=str(here/name))
 check("Offline default original presets",state()['p']==asdict(m.DEFAULT) and not state()['running'] and p.locator('#profile [data-curve]').count()==5)
 check("Actual scale aperture",p.locator('#aperture [data-slit]').count()==2 and p.locator('#aperture [data-slit]').first.get_attribute('data-width')=='10')
 shot('IF14_HTML_Start_1366x768.png')
 tasks=[];ref=[];ind=[];z,w=np.polynomial.legendre.leggauss(120)
 for i in range(240):
  bb=rng.uniform(5,80);gg=rng.uniform(max(20,bb),240);pp=m.Parameters(bb,gg,rng.uniform(.2,5),rng.uniform(380,780),rng.uniform(1,20))
  xx=rng.uniform(-pp.xmax,pp.xmax,41);s=xx/np.hypot(xx,pp.a*100);beta=np.pi*bb*s/m.lam(pp);qa=np.exp(1j*beta[:,None]*z[None,:])@w/2
  ex1=.5*qa*np.exp(1j*np.pi*gg*s/m.lam(pp));ex2=.5*qa*np.exp(-1j*np.pi*gg*s/m.lam(pp))
  for j,x in enumerate(xx):
   tasks.append([asdict(pp),float(x)]);ref.append([float(v) for v in m.intensities(pp,x)]);ind.append(float(abs(ex1[j]+ex2[j])**2) if abs(beta[j])<80 else None)
 actual=p.evaluate('(a)=>a.map(([p,x])=>IF14.model.intensities(p,x))',tasks)
 print("parity positions",len(actual),"max Python delta",np.max(abs(np.array(actual)-ref)),"independent",max(abs(a[-1]-v) for a,v in zip(actual,ind) if v is not None),flush=True)
 check("Full five-curve parity and independent complex quadrature",np.allclose(actual,ref,rtol=1e-10,atol=1e-12) and max(abs(a[-1]-v) for a,v in zip(actual,ind) if v is not None)<1e-10)
 check("Central 1/4 1/4 1/2 1 1",p.evaluate('IF14.model.intensities(IF14.model.DEFAULT,0)')==[.25,.25,.5,1,1])
 for bb,gg in [(10,100),(20,100),(40,100),(20,130),(20,40),(20,20),(31,101),(17,80)]:
  pp=replace(m.DEFAULT,b=bb,g=gg,xmax=20);out=p.evaluate('(p)=>[IF14.model.principalCount(p),IF14.model.orders(p)]',asdict(pp));ks,xx,ex,we=m.orders(pp);check("Strict order classification "+str((bb,gg)),out[0]==m.principal_count(pp) and all(t[0]==k and near(t[1],x) and t[2]==e and t[3]==v for t,k,x,e,v in zip(out[1],ks,xx,ex,we)))
 p.locator('#play').click();p.wait_for_timeout(750);p.locator('#play').click();s=state();check("Real width animation, pause",s['p']['b']>10 and s['p']['g']==100 and not s['running']);p.wait_for_timeout(200);check("Pause retains phase",state()['phase']==s['phase'])
 p.locator('#play').click();p.wait_for_timeout(500);p.locator('#play').click();check("Resume",state()['p']['b']>s['p']['b'])
 p.locator('#mode').select_option('Spaltabstand');check("Separation preset",state()['p']==asdict(m.DISTANCE));p.locator('#play').click();p.wait_for_timeout(700);p.locator('#play').click();check("Real separation animation",state()['p']['g']>40 and state()['p']['b']==20)
 for k,v,target in [('b','20,1',20.1),('g','100',100),('a','1,5',1.5),('wave','600',600),('xmax','8',8),('speed','1,5',1.5)]:
  field(k,v);check("Input "+k,near(state()['speed'] if k=='speed' else state()['p'][k],target) and near(float(p.locator('#'+k+'-range').input_value()),target))
 field('g','20');check("Overlap rejected",state()['p']['g']==100 and 'größer' in p.locator('#status').inner_text())
 field('b','20');field('a','1');field('wave','550');field('xmax','6');check("Missing 5 visible",p.locator('[data-missing="5"]').count()==1);shot('IF14_HTML_Fehlende_Ordnung_1366x768.png')
 field('b','20,1');check("Weak 5 visible and not exact",p.locator('[data-weak="5"]').count()==1 and p.locator('[data-missing="5"]').count()==0);shot('IF14_HTML_Nahe_Unterdrueckung_1366x768.png')
 p.locator('#b-range').evaluate("e=>{e.value=30;e.dispatchEvent(new Event('input',{bubbles:true}))}");check("Slider synchronization",state()['p']['b']==30 and p.locator('#b-field').input_value()=='30')
 for i in range(6):
  p.locator('#vis'+str(i)).uncheck();check("Toggle "+str(i),not state()['vis'][i] and (p.locator('[data-curve="'+str(i)+'"]').count()==0 if i<5 else p.locator('[data-missing],[data-weak]').count()==0));p.locator('#vis'+str(i)).check()
 p.locator('#reset').click();check("Full reset",state()['p']==asdict(m.DEFAULT) and state()['speed']==1 and state()['mode']==m.MODES[0] and not state()['running'] and all(state()['vis']))
 before=state()
 for fmt in ['png','webm']+(['mp4'] if p.evaluate('!!IF14.supported("mp4")') else []):
  p.locator('#format').select_option(fmt)
  with p.expect_download(timeout=120000) as di:p.locator('#export').click()
  d=di.value
  with tempfile.TemporaryDirectory() as td:
   fp=Path(td)/d.suggested_filename;d.save_as(fp)
   if fmt=='png':check("PNG actual export",fp.read_bytes().startswith(b'\x89PNG') and fp.stat().st_size>10000)
   else:
    meta=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames','-of','json',str(fp)],capture_output=True,text=True,check=True)
    check("Video "+fmt+" actual playable export",'"width": 1000' in meta.stdout and '"height": 680' in meta.stdout and fp.stat().st_size>20000);print(meta.stdout,flush=True)
    import json
    stream=json.loads(meta.stdout)['streams'][0];check('Video '+fmt+' multiple decoded frames',int(stream['nb_read_frames'])>=40)
    first=subprocess.run(['ffmpeg','-v','error','-ss','0','-i',str(fp),'-frames:v','1','-f','framemd5','-'],capture_output=True,check=True).stdout.splitlines()[-1].split(b',')[-1].strip()
    middle=subprocess.run(['ffmpeg','-v','error','-ss','3','-i',str(fp),'-frames:v','1','-f','framemd5','-'],capture_output=True,check=True).stdout.splitlines()[-1].split(b',')[-1].strip()
    check('Video '+fmt+' frame content changes',first!=middle)
  check("Export restores state "+fmt,state()['p']==before['p'] and not state()['exporting'])
 for w,h in [(1024,768),(1366,768),(1920,1080)]:
  for dpr in [1,1.25,1.5,2]:
   cx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=cx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto((here.parent/'simulation.html').resolve().as_uri());pg.wait_for_timeout(100)
   layout=pg.evaluate('''()=>({sw:document.documentElement.scrollWidth,w:innerWidth,bad:[...document.querySelectorAll('svg')].some(s=>{let r=s.getBoundingClientRect();return r.width<70||r.height<60||r.right>innerWidth+1||r.bottom>innerHeight+1}),aligned:Math.abs(document.querySelector('#profile').getBoundingClientRect().left-document.querySelector('#screen').getBoundingClientRect().left)<.1&&Math.abs(document.querySelector('#profile').getBoundingClientRect().width-document.querySelector('#screen').getBoundingClientRect().width)<.1})''')
   check(f"Layout {w}x{h} DPR{dpr}",layout['sw']==w and not layout['bad'] and layout['aligned'])
   if dpr in (1,2):pg.screenshot(path=str(here/f"IF14_HTML_{w}x{h}_DPR{dpr}.png"))
   cx.close()
 check("No JS errors or HTTP requests",not errors and not external)
 c.close();b.close()
print(len(checks),"Prüfgruppen bestanden")
