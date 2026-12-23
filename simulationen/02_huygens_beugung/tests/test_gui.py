from pathlib import Path
import importlib.util,sys,time,os,tkinter as tk,math
from PIL import ImageGrab
import numpy as np
import importlib.abc
class NoScipy(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname=="scipy" or fullname.startswith("scipy."):
            raise ModuleNotFoundError("SciPy bewusst für den Laufzeittest gesperrt",name=fullname)
sys.meta_path.insert(0,NoScipy())
here=Path(__file__).resolve().parent
src=here.parent/'huygens_beugung.py'
spec=importlib.util.spec_from_file_location('if02',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
root=tk.Tk();errors=[];root.report_callback_exception=lambda exc,val,tb:errors.append(str(val))
app=m.App(root);root.update()
checks=[]
def check(name,condition):
 checks.append(bool(condition));print('OK' if condition else 'FAIL',name,flush=True)
def pump(sec=.08):
 stop=time.monotonic()+sec
 while time.monotonic()<stop:root.update();time.sleep(.01)
 root.update()
def shot(name):
 pump(.25);im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x=root.winfo_rootx();y=root.winfo_rooty();w=root.winfo_width();h=root.winfo_height();im.crop((x,y,x+w,y+h)).save(here/name)
def ent(k,v):
 e=app.entries[k];e.focus_force();e.delete(0,tk.END);e.insert(0,str(v));root.update();e.event_generate('<Return>');pump(.1)
check('Kein SciPy geladen',not any(k=='scipy' or k.startswith('scipy.') for k in sys.modules))
check('Start und Defaultwerte',app.p==m.Params() and app.tau==0)
check('Auslenkung links/rechts korrekt',np.allclose(app.right.get_array(),app.u.real) and np.allclose(app.left.get_array()[0],m.incident(app.leftx,app.p.lam,0)))
shot('IF02_Start_1320x716.png')
app.play.invoke();pump(.25);check('Start und zeitlicher Verlauf',app.running and app.tau>0)
app.play.invoke();t=app.tau;pump(.12);check('Pause hält Phase',not app.running and app.tau==t)
app.timescale.set(.25);pump();check('Zeitregler und Momentanwert',abs(app.tau-.25)<1e-8 and np.allclose(app.right.get_array(),m.instantaneous(app.u,.25)))
ent('tempo','1,5');check('Tempo synchron, Phase erhalten',app.p.tempo==1.5 and app.tau==.25)
ent('cut','8,3');check('Messschnitt direkt synchron',app.p.cut==8.3 and abs(app.vars['cut'].get()-8.3)<1e-9 and np.allclose(app.cutmoment.get_xdata(),m.instantaneous(app.cutu,app.tau)))
from matplotlib.backend_bases import MouseEvent
x,y=app.ax.transData.transform((13.2,0));event=MouseEvent('button_press_event',app.canvas,x,y,button=1);app.canvas.callbacks.process('button_press_event',event);pump();check('Mausklick setzt Messschnitt',abs(app.p.cut-13.2)<=.15)
app.checks[0].invoke();pump();check('Elementarwellen sichtbar',app.elem.get() and len(app.element.get_segments())>0)
app.checks[1].invoke();pump();check('Resultierende Welle separat ausblendbar',not app.right.get_visible() and app.crest is None and len(app.element.get_segments())>0)
shot('IF02_Elementarwellen_1320x716.png')
app.checks[1].invoke();app.checks[2].invoke();pump();check('Wellenfronten separat ausblendbar',app.right.get_visible() and app.crest is None and len(app.incfront.get_segments())==0)
app.checks[2].invoke();app.checks[0].invoke();pump()
app.narrow.invoke();pump();check('Enger Spalt',app.p.ratio==.25 and abs(app.p.b-.5)<1e-12);shot('IF02_Eng_1320x716.png')
app.wide.invoke();pump();check('Breiter Spalt',app.p.ratio==6 and app.p.b==12);shot('IF02_Breit_1320x716.png')
ent('lam','1,5');check('Wellenlänge und Breite synchron',app.p.lam==1.5 and app.p.b==9)
app.scales['ratio'].set(3);pump(.3);check('Regler und verzögerte Neuberechnung',app.p.ratio==3 and app.pending is None and m.parse(app.entries['ratio'].get())==3)
ent('ratio','NaN');check('Ungültiger Wert bleibt unverändert',app.p.ratio==3 and bool(app.status.cget('text')))
app.timescale.set(2.98);pump();app.play.invoke();pump(.35);check('Endstopp bei drei Perioden',not app.running and app.tau==3)
app.play.invoke();pump(.2);check('Neustart am Ende',app.running and app.tau<1)
app.begin.invoke();pump();check('Anfang',app.tau==0 and not app.running)
app.resetbut.invoke();pump();check('Vollständige Rücksetzung',app.p==m.Params() and app.tau==0 and not app.elem.get() and app.front.get() and app.result.get())
root.geometry('1000x645');pump(.3);shot('IF02_Kompakt_1000x645.png');check('Kompakt: relevante Steuerelemente sichtbar',all(w.winfo_viewable() for w in [*app.entries.values(),*app.checks,app.resetbut]))
root.geometry('1800x950');pump(.3);app.wide.invoke();pump();app.checks[0].invoke();pump();shot('IF02_Breit_1800x950.png')
check('Keine Callback-Ausnahmen',not errors);print(errors)
root.destroy();print('FINAL',sum(checks),'/',len(checks));assert all(checks)
