import os,sys,pathlib,time,json,math
import numpy as np
import tkinter as tk
from PIL import ImageGrab
from matplotlib.backend_bases import MouseEvent
d=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent));import dispersion as m
results=[]
def check(name,good,detail=''):
 results.append(dict(name=name,passed=bool(good),detail=str(detail)));print('OK' if good else 'FAIL',name,detail,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def shot(name):
 flush();time.sleep(.12);root.update_idletasks();im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();im.crop((x,y,x+w,y+h)).save(d/name);print('SCREEN',name,w,h,flush=True)
def ent(k,v):
 e=a.entries[k];e.focus_force();e.delete(0,'end');e.insert(0,str(v));e.event_generate('<Return>');flush()
root=tk.Tk();err=[];root.report_callback_exception=lambda t,v,tb:err.append(str(v));a=m.App(root);root.geometry('1326x722+10+10');flush()
check('Tk-Start, alle Startparameter',a.p==m.Params() and a.current[8] and a.current[-1])
check('Vier Diagramme und zwei gemeinsame Kurven',len(a.fig.axes)==4 and len(a.axA.lines)>=5)
check('Normale Dispersion: Prisma blau, Gitter rot stärker',a.axA.lines[0].get_ydata()[0]>a.axA.lines[0].get_ydata()[-1] and a.axA.lines[1].get_ydata()[0]<a.axA.lines[1].get_ydata()[-1])
shot('IF10_Start_1366x768.png')
for k,v,w in [('lam','430',430),('nref','1,55',1.55),('B','0,015',.015),('A','45',45),('inc','42',42),('g','2,25',2.25),('m','−2',-2)]:
 ent(k,v);check('Zahleingabe '+k,abs(getattr(a.p,k)-w)<1e-10)
p0=a.p
for k,v in [('m','1,5'),('lam','0'),('B','NaN')]:
 ent(k,v);check('Ungültiger Wert verworfen '+k,a.p==p0)
for k,v in [('lam',650),('nref',1.52),('B',.012),('A',50),('inc',40),('g',1.8),('m',1)]:
 a.scales[k].set(v);flush();check('Slider synchron '+k,abs(getattr(a.p,k)-v)<1e-10)
check('Medienwerte korrekt',np.allclose(a.current[:4],list(map(float,m.medium(a.p,a.p.lam)))))
shot('IF10_Rot_1366x768.png')
a.dispcheck.invoke();flush();check('Dispersion aus, B gesperrt und Prisma konstant',not a.p.disperse and a.entries['B'].instate(['disabled']) and np.ptp(a.axA.lines[0].get_ydata())<1e-10)
shot('IF10_Konstant_1366x768.png')
a.dispcheck.invoke();flush();check('Dispersion wieder an, B-Wert erhalten',a.p.disperse and a.p.B==.012 and not a.entries['B'].instate(['disabled']))
ent('m','0');check('Gitterordnung 0: weiß und Winkel null',a.current[-1] and a.current[-2]==0 and np.all(a.axA.lines[1].get_ydata()==0))
shot('IF10_Nullordnung_1366x768.png')
ent('m','3');ent('g','0,5');check('Nicht vorhandene Gitterordnung',not a.current[-1] and np.isnan(a.current[-2]) and 'nicht vorhanden' in a.angledata.get())
ent('A','65');ent('inc','0');check('Totalreflexion: kein Austrittsstrahl, gestrichelte Reflexion',not a.current[8] and np.isnan(a.current[6]) and 'Totalreflexion' in a.angledata.get() and any(l.get_linestyle()=='--' for l in a.axP.lines))
shot('IF10_Totalreflexion_1366x768.png')
a.reset_button.invoke();flush();check('Vollständiger Reset',a.p==m.Params() and a.current[8] and a.current[-1])
a.min_dev.invoke();flush();check('Minimum bei 550 nm: symmetrischer Durchgang',abs(a.current[4]-a.current[5])<1e-12 and abs(a.current[6]-math.radians(a.p.inc))<1e-12)
# Click on angle plot selects wavelength.
px,py=a.axA.transData.transform((420,20));mc=MouseEvent('button_press_event',a.g,px,py,button=1);a.g.callbacks.process('button_press_event',mc);flush();check('Ausgewählte Wellenlänge per Diagrammklick',abs(a.p.lam-420)<2)
a.reset_button.invoke();flush()
for w,h,n in [(1000,690,'IF10_Kompakt_1000x690.png'),(1880,1020,'IF10_Breit_1920x1080.png')]:
 root.geometry(f'{w}x{h}+10+10');flush();shot(n)
 widgets=[a.dispcheck,a.reset_button,a.min_dev,a.g.get_tk_widget(),*a.entries.values(),*a.scales.values()]
 good=all(z.winfo_ismapped() and z.winfo_rootx()-root.winfo_rootx()+z.winfo_width()<=root.winfo_width() and z.winfo_rooty()-root.winfo_rooty()+z.winfo_height()<=root.winfo_height() for z in widgets)
 check(f'Alle Bedienelemente in {w}×{h} sichtbar',good)
 rr=a.g.get_renderer();check(f'Achsenbeschriftungen in {w}×{h} innerhalb der Figur',all(ax.xaxis.label.get_window_extent(rr).y0>=0 for ax in (a.axA,a.axS)))
check('Keine Tk-Callback-Ausnahmen',not err,err)
a.close();print(f"FINAL {sum(x['passed'] for x in results)}/{len(results)}",flush=True);(d/'gui-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));sys.exit(0 if all(x['passed'] for x in results) else 1)
