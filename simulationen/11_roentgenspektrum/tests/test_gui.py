import sys,time
from pathlib import Path
import numpy as np
from PIL import ImageGrab
import tkinter as tk
here=Path(__file__).parent;sys.path.insert(0,str(here.parent))
import roentgenspektrum as m
r=tk.Tk(); errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=m.App(r)
checks=[]
def check(s,c):assert c,s;checks.append(s);print('OK',s,flush=True)
def flush():
    for _ in range(3):r.update();time.sleep(.03)
def shot(name):
    flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def enter(v):
    a.entry.focus_force();a.entry.delete(0,'end');a.entry.insert(0,v);a.entry.event_generate('<Return>');flush()
def choose(box,v):
    box.set(v);box.event_generate('<<ComboboxSelected>>');flush()
def invoke(btn):btn.invoke();flush()
def layout():
    rr=a.canvas.get_renderer()
    check('Achsen Pixelgleich',abs(a.ax.bbox.x0-a.ruler.bbox.x0)<.01 and abs(a.ax.bbox.x1-a.ruler.bbox.x1)<.01)
    check('Beschriftung innerhalb Fenster',all(ax.xaxis.label.get_window_extent(rr).y0>=0 and ax.yaxis.label.get_window_extent(rr).x0>=0 for ax in (a.ax,a.ruler)))
    check('Reset und Bragg-Erläuterung sichtbar',a.resetbtn.winfo_rooty()+a.resetbtn.winfo_height()<=r.winfo_rooty()+r.winfo_height() and a.bragg_note.winfo_rooty()+a.bragg_note.winfo_height()<=r.winfo_rooty()+r.winfo_height() and a.bragg_note.winfo_height()>=a.bragg_note.winfo_reqheight())
def lines():return [l for l in a.ruler.lines if len(l.get_ydata())==2 and l.get_ydata()[1]==.8]
r.geometry('1366x768+0+0');flush()
check('Anfangswerte einschließlich Wellenlängenachse',a.E==m.DEFAULT_E and a.material.get()==m.DEFAULT_MATERIAL and a.axis.get()==m.AXES[1] and len(lines())==2)
check('Start: Grenzwellenlänge und tatsächliche Diagrammachse',np.isclose(a.ax.lines[-1].get_xdata()[0],m.HC/m.DEFAULT_E) and 'Wellenlänge' in a.ruler.get_xlabel());layout();shot('IF11_Start_1366x768.png')
choose(a.axisbox,m.AXES[0]);check('Photonenenergie weiterhin auswählbar',a.axis.get()==m.AXES[0] and 'Photonenenergie' in a.ruler.get_xlabel());shot('IF11_Photonenenergie_1366x768.png')
orig=[l.get_xdata()[0] for l in lines()]
enter('30,5');check('Direkte Eingabe synchron',a.E==30.5 and a.scale.get()==30.5);check('Linienpositionen unverändert',[l.get_xdata()[0] for l in lines()]==orig)
a.scale.set(18);flush();check('Regler synchron und Mo-Linien unter Schwelle aus',a.E==18 and a.energyvar.get()=='18' and len(lines())==0)
shot('IF11_UnterSchwelle_1366x768.png')
choose(a.matbox,'Kupfer (Cu)');check('Cu unter gleicher virtueller Energie angeregt',len(lines())==2 and [l.get_xdata()[0] for l in lines()]==list(m.MATERIALS['Kupfer (Cu)'][1:]))
invoke(a.pinbtn);enter('35');check('Vergleich festhalten',a.saved==18 and len(a.ax.lines)==3)
choose(a.axisbox,m.AXES[1]);check('Wellenlängenachse korrekte Linienlage',np.allclose([l.get_xdata()[0] for l in lines()],m.HC/np.array(m.MATERIALS['Kupfer (Cu)'][1:])))
check('Wellenlängen cut-off',np.isclose(a.ax.lines[-1].get_xdata()[0],m.HC/35));layout();shot('IF11_Wellenlaenge_1366x768.png')
choose(a.axisbox,m.AXES[2]);check('Frequenzachse korrekte Linienlage',np.allclose([l.get_xdata()[0] for l in lines()],np.array(m.MATERIALS['Kupfer (Cu)'][1:])/m.HF));shot('IF11_Frequenz_1366x768.png')
invoke(a.linebtn);check('Linien aus',not a.lines.get() and len(lines())==0);invoke(a.contbtn);check('Kontinuum aus',not a.cont.get() and len(a.ax.lines)==1);invoke(a.cutbtn);check('Grenzmarke aus',not a.cut.get() and not a.ax.lines)
invoke(a.clearbtn);check('Vergleich entfernen',a.saved is None);enter('999');check('Ungültiger Wert abgewiesen',a.E==35 and bool(a.status.get()))
invoke(a.resetbtn);check('Reset vollständig',a.E==25 and a.material.get()==m.DEFAULT_MATERIAL and a.axis.get()==m.AXES[1] and a.cont.get() and a.lines.get() and a.cut.get() and a.saved is None)
check('Reset: tatsächliche Wellenlängen-Grenzmarke und Linien',np.isclose(a.ax.lines[-1].get_xdata()[0],m.HC/25) and np.allclose([l.get_xdata()[0] for l in lines()],m.HC/np.array(m.MATERIALS[m.DEFAULT_MATERIAL][1:])))
choose(a.axisbox,m.AXES[0]);r.geometry('1000x660+0+0');flush();layout();shot('IF11_Kompakt_1000x660.png')
choose(a.axisbox,m.AXES[1]);layout();shot('IF11_Wellenlaenge_Kompakt_1000x660.png')
r.geometry('1920x1080+0+0');flush();layout();shot('IF11_Gross_1920x1080.png')
check('Keine Callbackfehler',not errors);print(len(checks),'Prüfgruppen bestanden');r.destroy()
