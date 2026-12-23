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
check('Startwerte und Weißlicht',app.p==m.Params() and len(app.ax.images)==1)
check('Symmetrisches Spektrum und Nullordnung',np.allclose(app.power,app.power[::-1]) and app.power[len(app.power)//2]>0)
shot('IF04_Weisslicht_1320x716.png')
ent('density','500');check('Gitterdichte reziprok synchron',app.p.density==500 and abs(app.vars['g'].get()-2)<1e-12)
ent('g','2,5');check('Gitterkonstante reziprok synchron',app.p.density==400 and abs(app.vars['density'].get()-400)<1e-12)
app.scales['density'].set(600);pump(.3);check('Regler und verzögerte Neuberechnung',app.p.density==600 and app.pending is None)
app.modebuttons['hg'].invoke();pump();check('Hg-Modus fünf NIST-Linien',app.p.mode=='hg' and len(m.source(app.p)[0])==5);shot('IF04_Hg_1320x716.png')
app.hgpair.invoke();pump();check('Hg-Gelbdublett Reserve',app.p.mode=='pair' and abs(app.p.lam-m.HG_LAMBDA[-2])<1e-12 and abs(app.p.lam2-m.HG_LAMBDA[-1])<1e-12);shot('IF04_Hg_Dublett_1320x716.png')
app.ray.invoke();pump();check('Rayleigh-Preset',abs(app.p.delta-app.p.lam/(app.p.order*app.p.N))<1e-12);shot('IF04_Rayleigh_1320x716.png')
ent('N','2000');ent('delta','0,01');check('Hohe Spaltzahl und enge Linien stabil',app.p.N==2000 and app.p.delta==.01 and len(app.resax.lines)==3);shot('IF04_Unaufgeloest_1320x716.png')
ent('a','1,5');check('Schirmabstand und Achse',app.p.a==1.5 and np.isclose(app.ax.get_xlim()[1],1.5*math.tan(math.radians(m.SCREEN_ANGLE))))
ent('lam','650');ent('order','3');check('Nicht mögliche Ordnung erklärt',m.resolution(app.p) is None and 'nicht endlich' in app.readvar.get())
ent('order','1');ent('N','2');app.ray.invoke();pump();check('Rayleigh außerhalb Eingabebereich',bool(app.status.cget('text')) and app.p.delta==.01)
ent('N','300');ent('delta','2,1');ent('exposure','2');check('Bildhelligkeit separat, Leistung unverändert',app.p.exposure==2)
ent('a','NaN');check('Ungültiger Wert bleibt unverändert',app.p.a==1.5 and bool(app.status.cget('text')))
app.resetbut.invoke();pump();check('Vollständige Rücksetzung',app.p==m.Params())
root.geometry('1000x645');pump(.3);shot('IF04_Kompakt_1000x645.png');check('Kompakt: relevante Steuerelemente sichtbar',all(w.winfo_viewable() for w in [*app.entries.values(),*app.modebuttons.values(),app.resetbut]))
root.geometry('1800x950');pump(.3);app.modebuttons['hg'].invoke();pump();shot('IF04_Hg_1800x950.png')
check('Keine Callback-Ausnahmen',not errors);print(errors)
root.destroy();print('FINAL',sum(checks),'/',len(checks));assert all(checks)
