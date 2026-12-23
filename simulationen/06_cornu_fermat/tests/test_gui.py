import os,sys,pathlib,time,json,math
import numpy as np
import tkinter as tk
from PIL import ImageGrab
from matplotlib.backend_bases import MouseEvent
d=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent));import cornu_fermat as m
results=[]
def check(name,good,detail=''):
 results.append(dict(name=name,passed=bool(good),detail=str(detail)));print('OK' if good else 'FAIL',name,detail,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def shot(name):
 flush();time.sleep(.12);root.update_idletasks();im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();im.crop((x,y,x+w,y+h)).save(d/name);print('SCREEN',name,w,h,flush=True)
def ent(k,v):
 e=a.entries[k];e.focus_force();e.delete(0,'end');e.insert(0,str(v));e.event_generate('<Return>');flush()
def mode(v):a.modebox.set(m.MODES[v]);a.modebox.event_generate('<<ComboboxSelected>>');flush()
def loop(s):
 t=time.monotonic()
 while time.monotonic()-t<s:flush();time.sleep(.025)
def exact_sync():
 y0,y,dl,ph,z,cum,k=a.current
 def one(ax,label):return [line for line in ax.lines if line.get_label()==label]
 path=one(a.axG,'Aktueller Weg');mark=one(a.axP,'Aktuelle Stützstelle');vec=one(a.axC,'Aktueller Zeiger')
 if k==0:return not path and not mark and not vec
 if not (len(path)==len(mark)==len(vec)==1):return False
 x=path[0].get_xdata();yy=path[0].get_ydata();v=vec[0]
 return (np.allclose(x,[-a.p.a,0,a.p.zx]) and np.allclose(yy,[a.p.yq,y[k-1],a.p.yz])
  and np.allclose(mark[0].get_xdata(),[y[k-1]]) and np.allclose(mark[0].get_ydata(),[dl[k-1]/a.p.lam])
  and np.allclose(v.get_xdata(),[cum[k-1].real,cum[k].real]) and np.allclose(v.get_ydata(),[cum[k-1].imag,cum[k].imag]))
root=tk.Tk();err=[];root.report_callback_exception=lambda t,v,tb:err.append(str(v));a=m.App(root);root.geometry('1326x722+10+10');flush()
check('Tk-Start, alle Startparameter und vollständige Cornu-Kette',a.p==m.Params() and a.progress==1 and a.current[-1]==a.p.N)
check('Drei Diagramme plus 2. Zeitachse',len(a.fig.axes)==4 and 'ps' in a.axTime.get_ylabel())
check('Gleichmäßige Gewichte der tatsächlichen gezeichneten Kette',len(a.axC.lines[2].get_xdata())==a.p.N+1)
shot('IF06_Direkt_1366x768.png')
check('Direkter Weg bei vollständiger Kette exakt synchron',exact_sync())
a.progressscale.set(45);flush();check('Direkter Weg während Aufbau exakt synchron',a.current[-1]==round(.45*a.p.N) and exact_sync());shot('IF06_Direkt_Aufbau_1366x768.png')
a.progressscale.set(0);flush();check('Bei 0 Zeigern kein aktueller Weg oder Marker',a.current[-1]==0 and exact_sync());a.full.invoke();flush()
for k,v,w in [('a','7,5',7.5),('b','9',9),('yq','−3',-3),('yz','4',4),('center','1,2',1.2),('width','9,5',9.5),('lam','0,2',.2),('N','621',621)]:
 ent(k,v);check('Zahleingabe '+k,abs(getattr(a.p,k)-w)<1e-10)
p0=a.p;ent('N','81,5');check('Nichtganzzahliges N verworfen',a.p==p0)
ent('lam','0');check('Ungültige Wellenlänge verworfen',a.p==p0)
ent('width','NaN');check('NaN verworfen',a.p==p0)
for k,v in [('a',8),('b',10),('width',7),('lam',.25),('N',401)]:
 a.scales[k].set(v);flush();check('Slider synchron '+k,abs(getattr(a.p,k)-v)<1e-10)
mode(1);check('Reflexion: Ziel auf Quellenseite, gleicher Winkel',a.p.mode==1 and a.p.zx<0 and abs(m.angles(a.p,a.current[0])[0]-m.angles(a.p,a.current[0])[1])<1e-12)
shot('IF06_Reflexion_1366x768.png')
a.progressscale.set(50);flush();check('Reflexion während Aufbau: exakter Weg, Phase und Zeiger',exact_sync() and a.current[-1]==round(.5*a.p.N));shot('IF06_Reflexion_Aufbau_1366x768.png');a.full.invoke();flush()
mode(2);check('Brechung: n1/n2 sichtbar',a.entries['n1'].winfo_ismapped() and a.entries['n2'].winfo_ismapped())
ent('n1','1,2');ent('n2','1,8');check('Brechungsindizes Eingabe und Snell',a.p.n1==1.2 and a.p.n2==1.8 and abs(m.angles(a.p,a.current[0])[2]-m.angles(a.p,a.current[0])[3])<1e-12)
a.scales['n2'].set(1.5);flush();check('n2 Slider',a.p.n2==1.5)
shot('IF06_Brechung_1366x768.png')
a.progressscale.set(60);flush();check('Brechung während Aufbau: exakter Weg, Phase und Zeiger',exact_sync() and a.current[-1]==round(.6*a.p.N));shot('IF06_Brechung_Aufbau_1366x768.png');a.full.invoke();flush()
ent('width','0,5');ent('center','−5');check('Fermat-Punkt gesperrt, klare Kennzeichnung',not m.aperture_contains(a.p,a.current[0]) and 'gesperrt' in a.note.get())
shot('IF06_Gesperrt_1366x768.png')
a.align.invoke();flush();check('Fenster um Fermat-Punkt zentriert',abs(a.p.center-a.current[0])<1e-12 and m.aperture_contains(a.p,a.current[0]))
# Click along actual x=0 on geometry.
x,y=a.axG.transData.transform((0,.3));me=MouseEvent('button_press_event',a.g,x,y,button=1);a.g.callbacks.process('button_press_event',me);flush();check('Klick auf Grenzfläche setzt Fenstermitte',abs(a.p.center-.3)<.12)
a.progressscale.set(40);flush();check('Zeigeraufbau-Regler',abs(a.progress-.4)<1e-12 and a.current[-1]==round(.4*a.p.N))
a.progressentry.focus_force();a.progressentry.delete(0,'end');a.progressentry.insert(0,'75');a.progressentry.event_generate('<Return>');flush();check('Zeigeraufbau-Direkteingabe',a.progress==.75 and a.current[-1]==round(.75*a.p.N))
a.full.invoke();flush();check('Vollständig',a.progress==1 and a.current[-1]==a.p.N)
a.play.invoke();root.after(600,lambda:a.play.invoke() if a.running else None);loop(.95);flush();check('Echter Start und Pause beim progressiven Aufbau',0<a.progress<1 and not a.running and a.current[-1]<a.p.N,(a.progress,a.running,a.current[-1]))
v=a.progress;loop(.2);check('Pause hält Aufbau',a.progress==v);check('Pause: Weg und Zeiger bleiben synchron',exact_sync())
a.reset_button.invoke();flush();check('Vollständiger Reset',a.p==m.Params() and a.progress==1 and not a.running and not a.entries['n1'].winfo_ismapped())
check('Reset: letzter Weg exakt zum vollständigen Aufbau synchron',exact_sync());ent('a','2');check('Parameterwechsel synchron zur neu berechneten Kette',exact_sync() and a.current[-1]==a.p.N);ent('b','2');ent('center','6');ent('width','12');ent('lam','0,05');ent('N','81');check('Aliasing-Warnung bei grober Phasenabtastung',m.gap_bound(a.p)>math.pi/2 and 'zu grob' in a.status.get())
a.reset_button.invoke();flush()
for w,h,n in [(1000,690,'IF06_Kompakt_1000x690.png'),(1880,1020,'IF06_Breit_1920x1080.png')]:
 root.geometry(f'{w}x{h}+10+10');flush();mode(2);shot(n)
 widgets=[a.modebox,a.play,a.full,a.reset_button,a.align,a.progressentry,a.g.get_tk_widget(),*a.entries.values()]
 good=all(z.winfo_ismapped() and z.winfo_rootx()-root.winfo_rootx()+z.winfo_width()<=root.winfo_width() and z.winfo_rooty()-root.winfo_rooty()+z.winfo_height()<=root.winfo_height() for z in widgets)
 check(f'Alle Bedienelemente in {w}×{h} sichtbar',good);check(f'Geometrie/Phase/Zeiger synchron in {w}×{h}',exact_sync())
 rr=a.g.get_renderer();check(f'Achsenbeschriftungen in {w}×{h} innerhalb der Figur',all(ax.xaxis.label.get_window_extent(rr).y0>=0 for ax in (a.axG,a.axP,a.axC)) and a.axTime.yaxis.label.get_window_extent(rr).x1<=a.fig.bbox.width)
check('Keine Tk-Callback-Ausnahmen',not err,err)
a.close();print(f"FINAL {sum(x['passed'] for x in results)}/{len(results)}",flush=True);(d/'gui-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));sys.exit(0 if all(x['passed'] for x in results) else 1)
