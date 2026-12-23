import sys,time
from pathlib import Path
import numpy as np
from PIL import ImageGrab
import tkinter as tk
here=Path(__file__).parent;sys.path.insert(0,str(here.parent))
import mehrfachspalt as m
r=tk.Tk(); errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v))
a=m.App(r)
checks=[]
def check(s,c):assert c,s;checks.append(s);print('OK',s,flush=True)
def flush():
    for _ in range(3):r.update();time.sleep(.03)
def shot(name):
    flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def enter(k,v):
    a.fields[k].focus_force();a.fields[k].delete(0,'end');a.fields[k].insert(0,v);a.fields[k].event_generate('<Return>');flush()
def widget(text,parent=r):
    for w in parent.winfo_children():
        try:
            if w.cget('text')==text:return w
        except tk.TclError:pass
        found=widget(text,w)
        if found is not None:return found
    return None
def invoke(text):widget(text).invoke();flush()
def layout():
    rr=a.canvas.get_renderer()
    check('Diagramm- und Schirm-X-Achsen pixelgenau ausgerichtet',abs(a.ax.bbox.x0-a.screen.bbox.x0)<.01 and abs(a.ax.bbox.x1-a.screen.bbox.x1)<.01)
    check('Diagramm vollständig im Fenster',a.canvas.get_tk_widget().winfo_rootx()+a.canvas.get_tk_widget().winfo_width()<=r.winfo_rootx()+r.winfo_width())
    check('Achsentitel vollständig',all(ax.xaxis.label.get_window_extent(rr).y0>=0 and ax.yaxis.label.get_window_extent(rr).x0>=0 for ax in (a.ax,a.screen)))
r.geometry('1366x768+0+0');flush()
check('Anfangswerte 2 Spalte',a.p==m.DEFAULT and a.x==0 and a.ns()==(2,));layout();shot('IF03_Start_1366x768.png')
for key,v,target in [('n','1',1),('b','0,1',.1),('g','0,4',.4),('a','1,5',1.5),('wave','500',500),('lo','-40',-40),('hi','50',50),('x','2,5',2.5)]:
    enter(key,v)
    check('Direkte Eingabe '+key,abs((a.x if key=='x' else getattr(a.p,key))-target)<1e-8 and abs(a.scales[key].get()-target)<1e-8)
check('Einfachspalt ohne Beugung konstant',np.allclose(a.ax.lines[0].get_ydata(),1))
invoke('Einzelspalt berücksichtigen');check('Einzelspalt-Beugung sichtbar',a.p.single and np.min(a.ax.lines[0].get_ydata())<1e-3)
invoke('Einzelspalt-Hüllkurve anzeigen');check('Hüllkurve zusätzlich',a.p.envelope and any(l.get_label()=='Einzelspalt-Hüllkurve' for l in a.ax.lines))
shot('IF03_Einzelspalt_1366x768.png')
enter('b','0,8');check('b > g abgewiesen',a.p.b==.1 and 'größer' in a.status.get())
invoke('Standardwerte');check('Reset alle Parameter',a.p==m.DEFAULT and not a.p.single and not a.p.envelope and a.x==0)
a.scales['n'].set(20);flush();check('N Regler synchron',a.p.n==20 and a.vars['n'].get()=='20')
a.scales['wave'].set(550);flush();check('Wellenlängenregler synchron',a.p.wave==550 and a.vars['wave'].get()=='550')
invoke('Spaltzahlen vergleichen');check('Vergleich im Diagramm',a.ns()==(2,3,4) and all(any(l.get_label()==f'$N={n}$' for l in a.ax.lines) for n in a.ns()))
invoke('20');check('Vergleich N=20 zuschaltbar',20 in a.ns())
layout();shot('IF03_Vergleich_1366x768.png')
invoke('Spaltzahlen vergleichen');check('Zurück Einzelkurve',a.ns()==(20,))
invoke('Standardwerte');invoke('Einzelspalt berücksichtigen');invoke('Einzelspalt-Hüllkurve anzeigen')
a.measure.set(4);invoke('Ordnung wählen');check('Fehlende vierte Ordnung',abs(float(m.intensity(a.p,a.x)))<1e-25 and '—' in a.info.get())
shot('IF03_Fehlende_Ordnung_1366x768.png')
# Actual click into diagram artist coordinate mapping
x,y=a.ax.transData.transform((0,.6));h=a.canvas.get_tk_widget().winfo_height();a.canvas.get_tk_widget().event_generate('<ButtonPress-1>',x=round(x),y=round(h-y));flush()
print('CLICK',a.x,x,y,h,flush=True);check('Maus-Messort im Diagramm',abs(a.x)<.3)
a.modebox.set('Mikrowellen – Kreisbogendetektor');a.modebox.event_generate('<<ComboboxSelected>>');flush()
check('Mikrowellen-Umschalten',a.p==m.MICROWAVE and not a.rows['n'].winfo_ismapped() and not a.rows['a'].winfo_ismapped())
a.measure.set(1);invoke('Ordnung wählen');check('Mikrowellenmessung',abs(a.x-np.degrees(np.arcsin(30/80)))<1e-8 and '30' in a.info.get())
layout();shot('IF03_Mikrowellen_1366x768.png')
invoke('Standardwerte');enter('hi','350');check('Freier Schirmbereich erweitert Slider',a.p.hi==350 and abs(a.scales['hi'].get()-350)<1e-8)
invoke('Standardwerte');r.geometry('1000x660+0+0');flush();layout();shot('IF03_Kompakt_1000x660.png')
invoke('Spaltzahlen vergleichen');invoke('5');invoke('10');invoke('20');invoke('Einzelspalt-Hüllkurve anzeigen');check('Sechs Vergleichskurven und Hüllkurve',a.ns()==m.COMPARE and a.p.envelope);layout();check('Reset im kompakten Vergleich sichtbar',widget('Standardwerte').winfo_rooty()+widget('Standardwerte').winfo_height()<=r.winfo_rooty()+r.winfo_height());shot('IF03_Vergleich_Kompakt_1000x660.png')
invoke('Standardwerte')
r.geometry('1920x1080+0+0');flush();layout();shot('IF03_Gross_1920x1080.png')
m.filedialog.asksaveasfilename=lambda **kw:str(here/'IF03_Testexport.png')
invoke('Diagramm speichern');check('Diagrammexport PNG', (here/'IF03_Testexport.png').read_bytes()[:8]==b'\x89PNG\r\n\x1a\n')
check('Keine Callbackfehler',not errors);print(len(checks),'Prüfgruppen bestanden');r.destroy()
