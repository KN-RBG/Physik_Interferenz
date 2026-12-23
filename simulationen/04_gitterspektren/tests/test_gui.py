from pathlib import Path
import importlib.util,sys,time,os,tkinter as tk,math
from PIL import ImageGrab
import numpy as np
here=Path(__file__).resolve().parent
src=here.parent/'gitterspektren.py'
spec=importlib.util.spec_from_file_location('if04',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
root=tk.Tk();errors=[];root.report_callback_exception=lambda exc,val,tb:errors.append(str(val));app=m.App(root);root.update()
checks=[]
def check(name,condition):
 checks.append(bool(condition));print('OK' if condition else 'FAIL',name,flush=True)
def pump(sec=.08):
 stop=time.monotonic()+sec
 while time.monotonic()<stop:root.update();time.sleep(.01)
 root.update()
def shot(name):
 pump(.2);im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x=root.winfo_rootx();y=root.winfo_rooty();w=root.winfo_width();h=root.winfo_height();im.crop((x,y,x+w,y+h)).save(here/name)
def ent(k,v):
 e=app.entries[k];e.focus_force();root.update();e.delete(0,tk.END);e.insert(0,str(v));root.update();e.event_generate('<Return>');pump(.1)
def source(k):
 app.modebox.current(list(m.MODE_NAMES).index(k));app.modebox.event_generate('<<ComboboxSelected>>');pump(.12)
check('Startwerte und Weißlicht',app.p==m.Params() and len(app.ax.images)==1)
check('Symmetrisches Spektrum und Nullordnung',np.allclose(app.power,app.power[::-1]) and app.power[len(app.power)//2]>0)
shot('IF04_Weisslicht_1320x716.png')
ent('density','500');check('Gitterdichte reziprok synchron',app.p.density==500 and abs(app.vars['g'].get()-2)<1e-12)
ent('g','2,5');check('Gitterkonstante reziprok synchron',app.p.density==400 and abs(app.vars['density'].get()-400)<1e-12)
app.scales['density'].set(600);pump(.3);check('Regler und verzögerte Neuberechnung',app.p.density==600 and app.pending is None)
source('hg');check('Hg-Modus fünf NIST-Linien',app.p.mode=='hg' and len(m.source(app.p)[0])==5);shot('IF04_Hg_1320x716.png')
app.hgpair.invoke();pump();check('Hg-Gelbdublett Reserve',app.p.mode=='pair' and abs(app.p.lam-m.HG_LAMBDA[-2])<1e-12 and abs(app.p.lam2-m.HG_LAMBDA[-1])<1e-12);shot('IF04_Hg_Dublett_1320x716.png')
app.ray.invoke();pump();check('Rayleigh-Preset',abs(app.p.delta-app.p.lam/(app.p.order*app.p.N))<1e-12);shot('IF04_Rayleigh_1320x716.png')
ent('N','2000');ent('delta','0,01');check('Hohe Spaltzahl und enge Linien stabil',app.p.N==2000 and app.p.delta==.01 and len(app.resax.lines)==3);shot('IF04_Unaufgeloest_1320x716.png')
ent('a','1,5');check('Schirmabstand und Achse',app.p.a==1.5 and np.isclose(app.ax.get_xlim()[1],1.5*math.tan(math.radians(m.SCREEN_ANGLE))))
ent('lam','650');ent('order','3');check('Nicht mögliche Ordnung erklärt',m.resolution(app.p) is None and 'nicht endlich' in app.readvar.get())
ent('order','1');ent('N','2');app.ray.invoke();pump();check('Rayleigh außerhalb Eingabebereich',bool(app.status.cget('text')) and app.p.delta==.01)
ent('N','300');ent('delta','2,1');ent('exposure','2');check('Bildhelligkeit separat, Leistung unverändert',app.p.exposure==2)
# Individual gas sources from real readonly combobox.
for k in ('h','he','ne','na','ar'):
 source(k);w,a=m.source(app.p);check('Lichtquelle '+k,app.p.mode==k and np.all(w>380) and abs(a.sum()-1)<1e-12 and np.all(np.isfinite(app.power)));shot(f'IF04_{k}_1320x716.png')
app.napair.invoke();pump();check('Natrium-Dublett',app.p.mode=='pair' and abs(app.p.lam2-589.5924)<1e-10)
# Zoom both screen and intensity; fixed reference intensity and unchanged full spectrum.
from matplotlib.backend_bases import MouseEvent
base_power=app.power.copy();base_rgb=app.rgb.copy();xp=m.position(app.p.g,app.p.lam,app.p.order,app.p.a)[1];x,y=app.ax.transData.transform((xp,.5));event=MouseEvent('button_press_event',app.canvas,x,y,button=1);app.canvas.callbacks.process('button_press_event',event);pump()
check('Klick im Schirmbild zoomt und berechnet neu',app.zoom[1]-app.zoom[0]<2*m.SCREEN_LIMIT and not np.array_equal(app.zx,app.x))
check('Synchroner Zoom des Intensitätsprofils',np.allclose(app.ax.get_xlim(),app.intax.get_xlim()) and np.array_equal(app.power,base_power) and np.array_equal(app.rgb,base_rgb) and np.allclose(app.intax.lines[0].get_ydata(),app.zpower))
x,y=app.intax.transData.transform((xp,.5));event=MouseEvent('scroll_event',app.canvas,x,y,button='up',step=1);width=app.zoom[1]-app.zoom[0];app.canvas.callbacks.process('scroll_event',event);pump()
check('Mausrad im Intensitätsprofil zoomt beide Ansichten',app.zoom[1]-app.zoom[0]<width and np.allclose(app.ax.get_xlim(),app.intax.get_xlim()))
for _ in range(8):app.zoomin.invoke();pump(.05)
shot('IF04_Na_Zoom_1320x716.png')
zoom_same=app.zoom;ent('N','2000');check('Mehr N: schmalere Maxima bei exakt gleicher Zoomlage und Rayleigh-Auflösung',app.p.N==2000 and app.zoom==zoom_same and app.p.delta>app.p.lam/(app.p.order*app.p.N));shot('IF04_Na_Zoom_2000_1320x716.png')
ent('N','300');base_power=app.power.copy();base_rgb=app.rgb.copy()
width=app.zoom[1]-app.zoom[0];app.zoomout.invoke();pump();check('Zoom minus',app.zoom[1]-app.zoom[0]>width)
app.zoomreset.invoke();pump();check('Gesamtbild, Bezugsintensität unverändert',app.zoom==(-m.SCREEN_LIMIT,m.SCREEN_LIMIT) and np.array_equal(app.zpower,base_power) and np.array_equal(app.zrgb,base_rgb))
ent('a','NaN');check('Ungültiger Wert bleibt unverändert',app.p.a==1.5 and bool(app.status.cget('text')))
app.resetbut.invoke();pump();check('Vollständige Rücksetzung',app.p==m.Params() and app.zoom==(-m.SCREEN_LIMIT,m.SCREEN_LIMIT))
root.geometry('1000x645');pump(.3);shot('IF04_Kompakt_1000x645.png');check('Kompakt: relevante Steuerelemente sichtbar',all(w.winfo_viewable() and w.winfo_rootx()+w.winfo_width()<=root.winfo_rootx()+root.winfo_width()-2 for w in [*app.entries.values(),app.modebox,app.resetbut,app.zoomin,app.zoomout,app.zoomreset]))
root.geometry('1800x950');pump(.3);source('hg');shot('IF04_Hg_1800x950.png')
check('Keine Callback-Ausnahmen',not errors);print(errors)
root.destroy();print('FINAL',sum(checks),'/',len(checks));assert all(checks)
