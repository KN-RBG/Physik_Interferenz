import sys,time
from pathlib import Path
from PIL import ImageGrab
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import tkinter as tk
from kohaerenz import App
r=tk.Tk(); errors=[];r.report_callback_exception=lambda *e:errors.append(e)
app=App(r);n=0
def check(v,t):
 global n
 assert v,t
 n+=1;print("PASS",t,flush=True)
def update(t=.0):
 end=time.monotonic()+t
 while True:
  r.update()
  if time.monotonic()>=end:break
  time.sleep(.015)
def snap(name):
 update(.1)
 x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height()
 ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(Path(__file__).parent/(name+".png"))
 check(app.canvas.get_tk_widget().winfo_width()>500,"Diagrammbereich sichtbar "+name)
 check(not errors,"keine Tk-Fehler "+name)
def entry(k,v):
 e=app.entries[k];e.focus_force();app.vars[k].set(v);e.event_generate("<Return>");update()
update(.2)
for k,v in [("lam","600"),("d","0,4"),("a","1,5"),("s","1,2"),("L","2")]:
 entry(k,v);check(abs(app.p[k]-float(v.replace(",",".")))<1e-9,k+" Eingabe")
app.presets["zero"].invoke();update();check(app.p["s"]==0,"Punktquelle")
app.presets["one"].invoke();update();check(abs(app.p["s"]-2.25)<1e-10,"erste Nullstelle")
app.presets["wide"].invoke();update();check(app.p["s"]==6,"breite Quelle")
entry("s","nan");check(app.p["s"]==6,"NaN abgewehrt")
app.scales["s"].set(.4);update();check(abs(app.p["s"]-.4)<1e-9,"Slider")
app.rewindbtn.invoke();check(app.p["s"]==0,"Anfang")
app.playbtn.invoke();update(.6);app.playbtn.invoke();update();v=app.p["s"];check(v>0 and not app.running,"Start/Pause")
update(.2);check(app.p["s"]==v,"Pause stabil")
app.scancheck.invoke();update();fixed=app.p["s"];app.playbtn.invoke();update(2.1);app.playbtn.invoke();update()
check(app.p["s"]==fixed and app.clock>1,"Quellpunkte bei fester Breite")
check(app.active_index==int(app.clock)%3,"aktiver Quellpunkt synchron")
before=app.clock;update(.2);check(app.clock==before,"Animationsphase pausiert")
app.rewindbtn.invoke();update();check(app.clock==0 and app.p["s"]==fixed,"Anfang bei festem Parameter")
app.scancheck.invoke();update()
app.radio["temporal"].invoke();update();check(app.mode.get()=="temporal","Modus")
for k,v in [("lam","650"),("lc","12,5"),("delta","3,2")]:
 entry(k,v);check(abs(app.p[k]-float(v.replace(",",".")))<1e-9,k+" Eingabe zeitlich")
app.presets["zero"].invoke();check(app.p["delta"]==0,"kein Versatz")
app.presets["one"].invoke();check(app.p["delta"]==12.5,"keine Überlappung")
app.presets["wide"].invoke();check(app.p["delta"]==25,"getrennt")
app.scales["delta"].set(5);update();check(app.p["delta"]==5,"Slider zeitlich")
app.rewindbtn.invoke();app.playbtn.invoke();update(.6);app.playbtn.invoke();check(app.p["delta"]>0,"Scan zeitlich")
app.scancheck.invoke();update();fixed=app.p["delta"];app.playbtn.invoke();update(.6);app.playbtn.invoke();update()
check(app.p["delta"]==fixed and app.packet_cursor>0,"Abtastung bei festem Gangunterschied")
check(app.packet_overlap==(fixed<=app.packet_cursor<=app.p["lc"] and fixed<app.p["lc"]),"Überlappungsanzeige synchron")
entry("speed","2");check(app.speed==2,"Tempo")
app.resetbtn.invoke();update();check(app.mode.get()=="spatial" and app.p["s"]==.55 and app.speed==1 and app.clock==0 and app.scanvar.get(),"Startwerte vollständig")
for w,h in [(1000,690),(1326,722),(1600,900)]:
 r.geometry(f"{w}x{h}+0+0");update(.2)
 app.radio["spatial"].invoke();update();snap(f"IF07_raeumlich_{w}x{h}")
 app.radio["temporal"].invoke();update();snap(f"IF07_zeitlich_{w}x{h}")
r.geometry("1326x722+0+0");app.radio["spatial"].invoke();app.scancheck.invoke();app.playbtn.invoke();update(2.4);app.playbtn.invoke();snap("IF07_aktiver_Quellpunkt_1326x722")
app.radio["temporal"].invoke();app.playbtn.invoke();update(.6);app.playbtn.invoke();snap("IF07_Abtastung_1326x722")
check(not errors,"keine Callback-Ausnahmen")
print(n,"passed");app.close()
