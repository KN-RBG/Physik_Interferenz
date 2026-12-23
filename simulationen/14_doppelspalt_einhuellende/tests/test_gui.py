import sys,time
from pathlib import Path
import numpy as np
from PIL import ImageGrab
import tkinter as tk
here=Path(__file__).parent;sys.path.insert(0,str(here.parent))
import doppelspalt_einhuellende as m
r=tk.Tk(); errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=m.App(r)
checks=[]
def check(s,c):assert c,s;checks.append(s);print('OK',s,flush=True)
def flush(n=3):
    for _ in range(n):r.update();time.sleep(.03)
def shot(name):
    flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def pump(t):r.after(round(t*1000),r.quit);r.mainloop()
def enter(k,v):
    a.fields[k].focus_force();a.fields[k].delete(0,'end');a.fields[k].insert(0,v);a.fields[k].event_generate('<Return>');flush()
def choose(v):a.modebox.set(v);a.modebox.event_generate('<<ComboboxSelected>>');flush()
def invoke(btn):btn.invoke();flush()
def layout():
    rr=a.canvas.get_renderer()
    check('Profil/Schirm exakt gleiche Pixelachse',abs(a.graph.ax.bbox.x0-a.graph.screen.bbox.x0)<.01 and abs(a.graph.ax.bbox.x1-a.graph.screen.bbox.x1)<.01)
    check('Plotfläche vollständig',a.canvas.get_tk_widget().winfo_rootx()+a.canvas.get_tk_widget().winfo_width()<=r.winfo_rootx()+r.winfo_width() and all(ax.bbox.x1<=a.fig.bbox.width+1 for ax in (a.graph.ax,a.graph.screen,a.graph.ap)))
    check('Achsentitel vollständig',all(ax.xaxis.label.get_window_extent(rr).y0>=0 and ax.yaxis.label.get_window_extent(rr).x0>=0 for ax in (a.graph.ax,a.graph.screen,a.graph.ap)))
    check('Reset sichtbar',a.resetbtn.winfo_rooty()+a.resetbtn.winfo_height()<=r.winfo_rooty()+r.winfo_height())
r.geometry('1366x768+0+0');flush()
check('Anfangswerte Original',a.p==m.DEFAULT and not a.running and a.mode.get()==m.MODES[0]);layout();shot('IF14_Start_1366x768.png')
check('Spalte maßstäblich',all(abs(patch.get_width()-10)<1e-12 for patch in a.graph.slits) and abs(a.graph.slits[1].get_x()-a.graph.slits[0].get_x()-100)<1e-12)
check('Einzelprofile deckungsgleich auf 1/4 bei Mitte',np.array_equal(a.graph.lines[0].get_ydata(),a.graph.lines[1].get_ydata()) and np.max(a.graph.lines[0].get_ydata())==.25)
check('Minima-Legende vorhanden',any(t.get_text()=='Einzelspaltminima' for t in a.graph.ax.get_legend().get_texts()))
check('incoherente Summe und Hülle getrennt',np.max(a.graph.lines[2].get_ydata())==.5 and np.max(a.graph.lines[3].get_ydata())==1)
a.playbtn.invoke();pump(.8);invoke(a.playbtn);check('Breite real animiert',a.p.b>10 and a.p.g==100 and not a.running);b=a.p.b;pump(.2);check('Pause hält Parameter',a.p.b==b)
a.playbtn.invoke();pump(.5);invoke(a.playbtn);check('Fortsetzen',a.p.b>b)
choose(m.MODES[1]);check('Abstandspreset',a.p.b==20 and a.p.g==40)
a.playbtn.invoke();pump(.7);invoke(a.playbtn);check('Abstand real animiert',a.p.g>40 and a.p.b==20)
for key,v,target in [('b','20,1',20.1),('g','100',100),('a','1,5',1.5),('wave','600',600),('xmax','8',8),('speed','1,5',1.5)]:
    enter(key,v);check('Direkte Eingabe synchron '+key,abs((a.speed if key=='speed' else getattr(a.p,key))-target)<1e-8 and abs(a.scales[key].get()-target)<1e-8)
enter('g','20');check('Überlappende Spalte abgelehnt',a.p.g==100 and bool(a.status.get()))
enter('b','20');enter('a','1');enter('wave','550');enter('xmax','6')
check('Fehlende fünfte Ordnung sichtbar','±5' in a.info.get());shot('IF14_Fehlende_Ordnung_1366x768.png')
enter('b','20,1');check('Nahe Unterdrückung getrennt','Stark abgeschwächt' in a.info.get() and '±5' in a.info.get());shot('IF14_Nahe_Unterdrueckung_1366x768.png')
a.scales['b'].set(30);flush();check('Regler synchron',a.p.b==30 and a.vars['b'].get()=='30')
# actual widgets via discover
def widget(text,parent=r):
    for w in parent.winfo_children():
        try:
            if w.cget('text')==text:return w
        except tk.TclError:pass
        found=widget(text,w)
        if found is not None:return found
    return None
for i,name in enumerate(m.CURVES):
    invoke(widget(name));check('Ausblenden '+name,not a.visibility[i].get() and (not a.graph.lines[i].get_visible() if i<5 else not a.graph.marks))
    invoke(widget(name))
invoke(a.resetbtn);check('Reset alle Parameter',a.p==m.DEFAULT and a.speed==1 and not a.running and a.mode.get()==m.MODES[0] and all(x.get() for x in a.visibility))
r.geometry('1000x660+0+0');flush();layout();shot('IF14_Kompakt_1000x660.png')
choose(m.MODES[1]);layout();shot('IF14_Abstand_Kompakt_1000x660.png')
r.geometry('1920x1080+0+0');flush();layout();shot('IF14_Gross_1920x1080.png')
check('Keine Callbackfehler',not errors);print(len(checks),'Prüfgruppen bestanden');r.destroy()
