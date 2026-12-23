"""Offline browser through user entry point; independent SciPy and approved Python parity."""
import sys,os,math,itertools,importlib.util
from pathlib import Path
import numpy as np
from scipy.special import hankel1,roots_legendre
from scipy.integrate import quad
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
src=base.parent/'02'/'huygens_beugung.py'
if not src.exists():src=base/'huygens_beugung.py'
spec=importlib.util.spec_from_file_location('if02',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
checks=0
def ok(c,label):
 global checks
 assert c,label
 checks+=1;print('OK',label,flush=True)
with sync_playwright() as pw:
 kw={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote']}
 if os.getenv('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
 browser=pw.chromium.launch(**kw);ctx=browser.new_context(viewport={'width':1366,'height':768},offline=True)
 page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.goto((base/'simulation.html').as_uri());page.wait_for_function('window.IF02 && IF02.grid().xs.length===190')
 state=lambda:page.evaluate('IF02.state()');ok(state()['p']==m.Params().__dict__ and state()['tau']==0,'Offline-Einstieg und Startwerte')
 args=np.unique(np.r_[np.geomspace(.01,500,5000),np.linspace(11.9,12.1,1001),np.linspace(1.13,250,2000)])
 r=np.array(page.evaluate('a=>a.map(IF02.hankel)',args.tolist()));z=r[:,0]+1j*r[:,1];ref=hankel1(1,args);err=np.max(abs(z-ref));errrel=np.max(abs(z-ref)/abs(ref));ok(err<2e-8 and errrel<2e-8 and np.max(abs(z-m.hankel1_order1(args)))<2e-11,f'{len(args)} Hankel-Referenzwerte: absolute {err:.5g}, relative {errrel:.5g}')
 ne=we=0
 for n in (48,144,360,2400):
  a,b=page.evaluate('n=>IF02.nodes(n)',n);x,w=roots_legendre(n);ne=max(ne,np.max(abs(np.array(a)-x)));we=max(we,np.max(abs(np.array(b)-w)))
 ok(ne<1e-12 and we<1e-10,f'Gauss-Knoten/Gewichte: {ne:.5g}, {we:.5g}')
 cases=[]
 for lam in (.8,1.5,2.5):
  for ratio in (.25,1,3,6):
   for x in (.18*lam,.5*lam,2*lam,10*lam):
    for y in (0,lam*ratio/2,lam*ratio/2+.11*lam,2.3*lam):cases.append([x,y,lam,lam*ratio])
 ret=page.evaluate('cs=>cs.map(c=>IF02.field(...c))',cases);err=par=0
 for (x,y,lam,b),(re,im) in zip(cases,ret):
  k=2*np.pi/lam
  def kern(q):r=math.hypot(x,y-q);return 1j*k*x/(2*r)*hankel1(1,k*r)
  ref=complex(quad(lambda q:kern(q).real,-b/2,b/2,epsabs=1e-10)[0],quad(lambda q:kern(q).imag,-b/2,b/2,epsabs=1e-10)[0]);v=complex(re,im);err=max(err,abs(v-ref));par=max(par,abs(v-m.field(x,y,lam,b)))
 ok(err<5e-5 and par<1e-10,f'{len(cases)} unabhängige Einzelspalt-Integrale {err:.5g}; Python-Parität {par:.5g}')
 cases=[]
 for lam in (.8,2.5):
  for ratio,g in ((.25,.25),(.25,2.5),(1,3),(3,3),(2,5)):
   p=m.Params(mode="double",lam=lam,ratio=ratio,distance=g)
   for x in (.18*lam,.8*lam,10*lam):
    for y in (0,.4*lam,p.g/2,4):cases.append([x,y,p.__dict__])
 ret=page.evaluate('cs=>cs.map(([x,y,p])=>IF02.fieldApertures(x,y,p))',cases);err=par=0
 for (x,y,pp),(re,im) in zip(cases,ret):
  p=m.Params(**pp);k=2*np.pi/p.lam
  def kern(q):r=math.hypot(x,y-q);return 1j*k*x/(2*r)*hankel1(1,k*r)
  ref=0j
  for c in (-p.g/2,p.g/2):
   lo,hi=c-p.b/2,c+p.b/2;ref+=complex(quad(lambda q:kern(q).real,lo,hi,epsabs=1e-10)[0],quad(lambda q:kern(q).imag,lo,hi,epsabs=1e-10)[0])
  v=complex(re,im);err=max(err,abs(v-ref));par=max(par,abs(v-m.field_apertures(x,y,p)))
 ok(err<5e-5 and par<1e-10,f'{len(cases)} unabhängige Doppelspalt-Integrale {err:.5g}; Python-Parität {par:.5g}')
 p=m.Params(mode='double',lam=1,ratio=.25,distance=4);theta=math.asin(p.lam/(2*p.g));r=page.evaluate('([p,x,y])=>[IF02.fieldApertures(x,y,p),IF02.fieldApertures(500,0,p)]',[p.__dict__,500*math.cos(theta),500*math.sin(theta)]);ok(abs(complex(*r[0]))<.025*abs(complex(*r[1])),'Fernfeldminimum des engen Doppelspalts')
 def checkgrid():
  pp=m.Params(**state()['p']);z=page.evaluate('IF02.grid()');ids=[(0,0),(95,75),(189,150),(30,97)];r=page.evaluate('ids=>ids.map(([i,j])=>IF02.sample(i,j))',ids)
  assert all(abs(complex(*v)-m.field_apertures(z['xs'][i],z['ys'][j],pp))<1e-10 for (i,j),v in zip(ids,r));assert np.allclose(np.array(z['cut'])[:,0]+1j*np.array(z['cut'])[:,1],m.field_apertures(pp.cut,np.array(z['ys']),pp),atol=1e-10)
 checkgrid();ok(True,'Tatsächlich gerastertes Feld und kompletter Schnitt')
 def shot(name):page.screenshot(path=str(base/'tests'/name),full_page=True)
 def num(k,v):el=page.locator('#value-'+k);el.fill(str(v).replace('.',','));el.press('Enter');page.wait_for_function('!IF02.state().pending')
 def scrub(v):page.locator('#phase').fill(str(v));page.wait_for_timeout(40)
 shot('IF02_HTML_Start_1366x768.png')
 page.locator('#play').click();page.wait_for_timeout(200);ok(state()['running'] and state()['tau']>0,'Start und zeitliche Entwicklung')
 page.locator('#play').click();t=state()['tau'];page.wait_for_timeout(120);ok(not state()['running'] and state()['tau']==t,'Pause')
 scrub(.25);num('tempo',1.5);ok(state()['tau']==.25 and state()['p']['tempo']==1.5,'Zeitregler und Tempo ohne Phasenverlust')
 num('cut',8.3);checkgrid();ok(state()['p']['cut']==8.3,'Messschnitt per Eingabe')
 geo=page.evaluate('IF02.geometry()');box=page.locator('#wave').bounding_box();page.mouse.click(box['x']+geo['x']+21.2*geo['scale'],box['y']+geo['y']+geo['h']/2);ok(abs(state()['p']['cut']-13.2)<.15,'Messschnitt per echtem Mausklick')
 page.locator('#elem').check();page.locator('#result').uncheck();ok(state()['elem'] and not state()['result'],'Elementarwellen und Resultierende unabhängig');shot('IF02_HTML_Elementarwellen_1366x768.png')
 page.locator('#result').check();page.locator('#front').uncheck();ok(not state()['front'] and state()['result'],'Wellenfronten separat aus');page.locator('#front').check();page.locator('#elem').uncheck()
 page.locator('#narrow').click();ok(state()['p']['ratio']==.25,'Enger Spalt');shot('IF02_HTML_Eng_1366x768.png')
 page.locator('#wide').click();ok(state()['p']['ratio']==6,'Breiter Spalt');shot('IF02_HTML_Breit_1366x768.png')
 num('lam',1.5);ok(state()['p']['lam']==1.5,'Wellenlänge direkt')
 page.locator('#slider-ratio').fill('3');page.wait_for_function('!IF02.state().pending');ok(state()['p']['ratio']==3 and page.locator('#value-ratio').input_value()=='3','Regler synchron und Berechnung beendet')
 num('ratio','NaN');ok(state()['p']['ratio']==3 and 'Ungültiger' in page.locator('#status').inner_text(),'Ungültige Eingabe')
 page.locator('#reset').click();ok(page.locator('#value-distance').is_disabled() and state()['p']==m.Params().__dict__,'Einzelspalt: Abstand deaktiviert')
 page.locator('input[value=double]').check();ok(state()['p']['mode']=='double' and page.locator('#value-distance').is_enabled(),'Doppelspalt wählbar')
 num('distance',3.5);ok(state()['p']['distance']==3.5 and float(page.locator('#slider-distance').input_value())==3.5,'Abstand direkt synchron')
 page.locator('#slider-distance').fill('4');page.wait_for_function('!IF02.state().pending');ok(state()['p']['distance']==4,'Abstand per Regler')
 num('distance',.3);ok(state()['p']['distance']==4 and 'Ungültiger' in page.locator('#status').inner_text(),'Überlappung verhindert')
 page.locator('#interference').click();checkgrid();ok(state()['p']['ratio']==.25 and state()['p']['distance']==2.5,'Doppelspalt-Preset, kohärente Feldsumme')
 shot('IF02_HTML_Doppel_1366x768.png')
 page.locator('#elem').check();shot('IF02_HTML_Doppel_Elementar_1366x768.png')
 num('distance',.25);ok(len(page.evaluate('IF02.intervals(IF02.state().p)'))==1 and len(page.evaluate('IF02.barriers(IF02.state().p)'))==2,'Berührungsgrenze')
 num('lam',2.5);page.locator('#wide').click();p=m.Params(**state()['p']);ok(p.b<=p.g+1e-9 and p.b+p.g<=18+1e-9,'Blende maximal passend')
 page.locator('#interference').click();scrub(2.95);page.locator('#play').click();page.wait_for_timeout(200);ok(not state()['running'] and state()['tau']==3,'Endstopp')
 page.locator('#play').click();page.wait_for_timeout(150);ok(state()['running'] and state()['tau']<1,'Neustart am Ende')
 page.locator('#rewind').click();ok(not state()['running'] and state()['tau']==0,'Anfang')
 for w,h in ((1024,768),(1920,1080)):
  page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(150);shot(f'IF02_HTML_Doppel_{w}x{h}.png');ok(page.evaluate('document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+2'),f'Layout {w}×{h} ohne Scrollbedarf')
 page.locator('#reset').click();ok(state()['p']==m.Params().__dict__ and state()['tau']==0 and not state()['elem'] and state()['result'] and state()['front'],'Vollständiger Reset')
 ctx2=browser.new_context(viewport={'width':1366,'height':768},device_scale_factor=2,offline=True);p2=ctx2.new_page();p2.goto((base/'simulation.html').as_uri());p2.wait_for_function('window.IF02 && IF02.grid().xs.length===190');p2.wait_for_timeout(100);p2.screenshot(path=str(base/'tests/IF02_HTML_DPR2.png'));ok(p2.evaluate('devicePixelRatio===2 && document.querySelector("#wave").width===document.querySelector("#wave").clientWidth*2'),'DPR 2')
 ok(not errors,'Keine JS-Fehler '+str(errors));ok(all(r.startswith('file:') for r in requests),'Offline: keine externen Ressourcenabrufe');browser.close()
print(f'FINAL {checks}/{checks} bestanden')
