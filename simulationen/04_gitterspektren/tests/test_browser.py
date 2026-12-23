"""Offline Chromium, analytic independent references and approved Python numerical parity."""
import sys,os,math,itertools,importlib.util
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
src=base.parent/'04'/'gitterspektren.py'
if not src.exists():src=base/'gitterspektren.py'
spec=importlib.util.spec_from_file_location('if04',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
checks=0
def ok(c,label):
 global checks
 assert c,label
 checks+=1;print('OK',label,flush=True)
with sync_playwright() as pw:
 kw={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote']}
 if os.getenv('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
 browser=pw.chromium.launch(**kw);ctx=browser.new_context(viewport={'width':1366,'height':768},offline=True)
 page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.goto((base/'simulation.html').as_uri());page.wait_for_function('window.IF04 && IF04.base()[0].length===1001')
 state=lambda:page.evaluate('IF04.state()');ok(state()['p']==m.Params().__dict__,'Offline-Einstieg und Startwerte')
 cases=[[float(q),N] for N in (2,3,7,33,300,2000) for q in np.concatenate((np.linspace(-2,3,91),1+np.linspace(-2,2,101)/N))]
 ret=page.evaluate('cs=>cs.map(c=>IF04.grating(...c))',cases);err=par=0
 for (q,N),v in zip(cases,ret):err=max(err,abs(v-abs(np.mean(np.exp(2j*np.pi*q*np.arange(N))))**2));par=max(par,abs(v-m.grating(q,N)))
 ok(err<2e-11 and par<1e-12,f'{len(cases)} Zeigersummen: abs {err:.5g}, Python-Parität {par:.5g}')
 cases=[[q,q+d,N] for N in (2,3,20,300,2000) for q in (-2.03,-.00015,0,.001,.025,.5,1.00001,2.1,7.99) for d in (.001,.02,.1)]
 ret=page.evaluate('cs=>cs.map(c=>IF04.binAverage(...c))',cases);err=par=0
 for (q,r,N),v in zip(cases,ret):
  j=np.arange(1,N,dtype=float);F=lambda a:a/N+np.sum((N-j)/(np.pi*j*N*N)*np.sin(2*np.pi*j*a));err=max(err,abs(v-(F(r)-F(q))/(r-q)));par=max(par,abs(v-m.bin_average(q,r,N)))
 ok(err<.001 and par<1e-10,f'{len(cases)} Fourier-Binmittel: abs {err:.5g}, Python-Parität {par:.5g}')
 cases=[[1e6/density,w,k,a] for density in (100,450,600,1200) for w in (380,577,780) for k in range(-25,26) for a in (.25,2)]
 ret=page.evaluate('cs=>cs.map(c=>IF04.position(...c))',cases)
 for c,r in zip(cases,ret):
  py=m.position(*c)
  if py is None:assert r is None
  else:assert np.allclose(r,py,atol=1e-11) and abs(math.sin(math.radians(r[0]))-c[1]*c[2]/c[0])<1e-12
 ok(True,f'{len(cases)} exakte Winkel-/Schirmfälle inkl. streifender Ordnung')
 ps=[m.Params(mode=md,N=N,density=100) for md in m.MODE_NAMES for N in (2,2000)]
 ret=page.evaluate('ps=>ps.map(p=>IF04.screen(p,401))',[p.__dict__ for p in ps]);err=0
 for p,r in zip(ps,ret):
  py=m.screen(p,401);err=max(err,max(np.max(abs(np.asarray(a)-b)) for a,b in zip(r,py)));assert np.allclose(r[1],r[1][::-1],atol=2e-12)
  if p.mode in m.GAS_LINES:
   w,a=page.evaluate('p=>IF04.source(p)',p.__dict__);ww,aa=m.source(p);assert np.allclose(w,ww,atol=1e-12) and np.allclose(a,aa,atol=1e-12)
 ok(err<1e-9,f'{len(ps)} Spektren aller acht Quellen einschließlich N=2000; Python-Parität {err:.5g}')
 ps=[m.Params(mode=md,N=2000) for md in m.GAS_LINES];ret=page.evaluate('ps=>ps.map(p=>IF04.screen(p,21,[.3812,.3831]))',[p.__dict__ for p in ps]);err=0
 for p,r in zip(ps,ret):
  w,a=m.source(p);edges=np.linspace(.3812,.3831,22);j=np.arange(1,p.N,dtype=float);F=lambda q:q/p.N+np.sum((p.N-j)/(np.pi*j*p.N*p.N)*np.sin(2*np.pi*j*q));py=m.screen(p,21,bounds=(.3812,.3831));assert np.allclose(r[1],py[1],atol=1e-10)
  for i in (0,10,20):
   q0=p.g*edges[i]/math.hypot(1,edges[i])/w;q1=p.g*edges[i+1]/math.hypot(1,edges[i+1])/w;exact=sum(weight*(F(v)-F(u))/(v-u) for u,v,weight in zip(q0,q1,a));err=max(err,abs(r[1][i]-exact))
 ok(err<.001,f'18 unabhängige Zoom-Binmittelwerte: max {err:.5g}')
 ps=[m.Params(density=100,N=N,order=k,lam=500,delta=min(50,500/(k*N))) for N in (2,33,300,2000) for k in (1,2,5)]
 ret=page.evaluate('ps=>ps.map(IF04.resolution)',[p.__dict__ for p in ps]);err=0
 for p,r in zip(ps,ret):
  v,a,b,t=r;assert max(x for x in a if x is not None)>.999999 and max(x for x in b if x is not None)>.999999
  q1=p.order*np.array(v)/p.lam;q2=p.order*np.array(v)/p.lam2;ra=np.where(abs(q1-p.order)<=.5,m.grating(q1,p.N),np.nan);rb=np.where(abs(q2-p.order)<=.5,m.grating(q2,p.N),np.nan)
  aa=np.array(a,dtype=float);bb=np.array(b,dtype=float);assert np.allclose(aa,ra,equal_nan=True,atol=1e-11) and np.allclose(bb,rb,equal_nan=True,atol=1e-11)
  if p.delta==500/(p.order*p.N):assert abs(m.grating(p.order*p.lam2/p.lam,p.N))<1e-18
 ok(True,f'{len(ps)} adaptive Zweipeak-/Rayleigh-Fälle')
 def shot(name):page.screenshot(path=str(base/'tests'/name),full_page=True)
 def num(k,v):el=page.locator('#value-'+k);el.fill(str(v).replace('.',','));el.press('Enter');page.wait_for_function('!IF04.state().pending')
 def source(k):page.locator('#source').select_option(k);page.wait_for_function('!IF04.state().pending')
 shot('IF04_HTML_Weisslicht_1366x768.png')
 ok(np.allclose(page.evaluate('IF04.base()[1]'),m.screen(m.Params())[1],atol=1e-10),'Tatsächliche Bildwerte im Startzustand')
 num('density',500);ok(state()['p']['density']==500 and page.locator('#value-g').input_value()=='2','Reziproke Gitterdichte')
 num('g',2.5);ok(state()['p']['density']==400 and page.locator('#value-density').input_value()=='400','Reziproke Gitterkonstante')
 page.locator('#slider-density').fill('600');page.wait_for_function('!IF04.state().pending');ok(state()['p']['density']==600,'Regler synchron und Berechnung beendet')
 for k in ('h','he','ne','na','hg','ar'):
  source(k);ok(state()['p']['mode']==k and len(page.evaluate('IF04.source(IF04.state().p)[0]'))==len(m.GAS_LINES[k][0]),'Auswahl '+k);shot('IF04_HTML_'+k+'_1366x768.png')
 page.locator('#hgpair').click();ok(state()['p']['mode']=='pair' and abs(state()['p']['lam']-m.HG_LAMBDA[-2])<1e-12,'Hg-Dublett')
 page.locator('#rayleigh').click();p=m.Params(**state()['p']);ok(abs(p.delta-p.lam/(p.order*p.N))<1e-12,'Rayleigh-Preset');shot('IF04_HTML_Rayleigh_1366x768.png')
 num('N',2000);num('delta',.01);ok(state()['p']['N']==2000 and state()['p']['delta']==.01 and page.evaluate('IF04.resolution(IF04.state().p)[0].length')>1000,'Hohes N, enge Linie')
 num('a',1.5);num('lam',650);num('order',3);ok('nicht endlich' in page.locator('#readout').inner_text(),'Unzulässige Ordnung')
 num('order',1);num('N',2);page.locator('#rayleigh').click();ok('außerhalb' in page.locator('#status').inner_text(),'Rayleigh-Grenze außerhalb Eingabebereich')
 num('N',300);num('exposure',2);ok(state()['p']['exposure']==2,'Displayhelligkeit')
 num('a','NaN');ok(state()['p']['a']==1.5 and 'Ungültiger' in page.locator('#status').inner_text(),'Ungültige Eingabe')
 page.locator('#napair').click();ok(state()['p']['mode']=='pair' and abs(state()['p']['lam']+state()['p']['delta']-589.5924)<1e-12,'Na-Dublett')
 p=m.Params(**state()['p']);pos=m.position(p.g,p.lam,p.order,p.a)[1];old=page.evaluate('IF04.base()')
 def click_at(id,d,wheel=False):
  geo=page.evaluate(f'IF04.geometry().{id}');box=page.locator('#'+id).bounding_box();x=box['x']+geo['x']+(d-geo['lo'])/(geo['hi']-geo['lo'])*geo['w'];y=box['y']+geo['y']+geo['h']/2
  if wheel:page.mouse.move(x,y);page.mouse.wheel(0,-100)
  else:page.mouse.click(x,y)
  page.wait_for_timeout(60)
 click_at('screen',pos);z=state()['zoom'];ok(z[1]-z[0]<2*m.SCREEN_LIMIT and page.evaluate('IF04.base()')==old,'Schirmklick zoomt; Gesamtbild unverändert')
 click_at('intensity',pos,True);zz=state()['zoom'];ok(zz[1]-zz[0]<z[1]-z[0] and page.evaluate('IF04.geometry().screen.lo===IF04.geometry().intensity.lo && IF04.geometry().screen.hi===IF04.geometry().intensity.hi'),'Echtes Mausrad im Profil, synchroner Zoom')
 for _ in range(3):page.locator('#zoomin').click()
 click_at('screen',pos) # re-center on the actual spectral line before deep zoom
 for _ in range(4):page.locator('#zoomin').click()
 shot('IF04_HTML_Na_Zoom_300_1366x768.png')
 z=state()['zoom'];v=page.evaluate('IF04.view()[1]');p=m.Params(**state()['p']);ok(np.allclose(v,m.screen(m.replace(p,a=1),bounds=z)[1],atol=1e-10),'Zoom neu integriert mit fester Intensitätsreferenz')
 num('N',2000);ok(state()['zoom']==z and state()['p']['N']==2000,'N erhöht bei unverändertem Zoom');shot('IF04_HTML_Na_Zoom_2000_1366x768.png');pp=m.Params(**state()['p']);q=m.position(pp.g,pp.lam2,pp.order,pp.a)[1];ok(state()['zoom'][0]*pp.a<pos<q<state()['zoom'][1]*pp.a,'Beide Na-Linien im tatsächlichen Zoomausschnitt')
 page.locator('#zoomout').click();ok(state()['zoom'][1]-state()['zoom'][0]>z[1]-z[0],'Zoom minus')
 page.locator('#full').click();ok(page.evaluate('IF04.base()===IF04.view()'),'Gesamtbild wiederhergestellt')
 page.locator('#reset').click();ok(state()['p']==m.Params().__dict__ and state()['zoom']==[-m.SCREEN_LIMIT,m.SCREEN_LIMIT],'Vollständiger Reset')
 for w,h in ((1024,768),(1920,1080)):
  page.set_viewport_size({'width':w,'height':h});source('ne');shot(f'IF04_HTML_Ne_{w}x{h}.png');ok(page.evaluate('document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+2'),f'Layout {w}×{h} ohne Scrollbedarf')
 ctx2=browser.new_context(viewport={'width':1366,'height':768},device_scale_factor=2,offline=True);p2=ctx2.new_page();p2.goto((base/'simulation.html').as_uri());p2.wait_for_function('window.IF04 && IF04.base()[0].length===1001');p2.wait_for_timeout(100);p2.screenshot(path=str(base/'tests/IF04_HTML_DPR2.png'));ok(p2.evaluate('devicePixelRatio===2 && document.querySelector("#screen").width===document.querySelector("#screen").clientWidth*2'),'DPR 2')
 ok(not errors,'Keine JS-Fehler '+str(errors));ok(all(r.startswith('file:') for r in requests),'Offline: keine externen Ressourcenabrufe');browser.close()
print(f'FINAL {checks}/{checks} bestanden')
