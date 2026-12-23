import sys,time,math
from pathlib import Path
from PIL import ImageGrab
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import tkinter as tk
from lichtpolarisation import App,project,vec,chain,sugar_chain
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
def drag(k,deg):
 widget=app.canvas.get_tk_widget();x=app.positions[k]
 def coords(b):
  v=vec(b)*.8;px,py=app.scene.transData.transform(project(x,*v));return round(px),round(app.fig.bbox.height-py)
 x0,y0=coords(app.p[k]);x1,y1=coords(deg)
 widget.event_generate("<ButtonPress-1>",x=x0,y=y0);update();widget.event_generate("<B1-Motion>",x=x1,y=y1);update();widget.event_generate("<ButtonRelease-1>",x=x1,y=y1);update()
 check(abs(((app.p[k]-deg+90)%180)-90)<2,"Mausdrehung "+k)
update(.2)
app.countbuttons[1].invoke();update();check(set(app.entries)=={"p","speed"},"1 Folie")
entry("p","37");check(app.p["p"]==37,"Winkel direkte Eingabe")
app.countbuttons[2].invoke();update();check(set(app.entries)=={"p","a","speed"},"2 Folien")
app.presets["cross"].invoke();update();check(chain(2,app.p["p"],app.p["m"],app.p["a"])[1][-1]<1e-30,"gekreuzt")
app.presets["parallel"].invoke();update();check(chain(2,app.p["p"],app.p["m"],app.p["a"])[1][-1]==.5,"parallel")
app.presets["third"].invoke();update();check(app.count.get()==3 and abs(chain(3,app.p["p"],app.p["m"],app.p["a"])[1][-1]-.125)<1e-14,"dritte Folie")
for k,b in [("p",22),("m",71),("a",143)]:drag(k,b)
entry("a","nan");check(abs(app.p["a"]-143)<2,"ungültige Eingabe")
app.scales["a"].set(90);update();check(app.p["a"]==90,"Slider")
app.playbtn.invoke();update(.5);app.playbtn.invoke();v=app.tau;check(v>0 and not app.running,"Start/Pause")
update(.15);check(app.tau==v,"Pause stabil")
app.rewindbtn.invoke();check(app.tau==0,"Anfang")
entry("speed","2");check(app.speed==2,"Tempo")
app.radio["sugar"].invoke();update();check(set(app.entries)=={"p","a","l","c","speed"},"Zuckermodus")
for k,v in [("l","1,5"),("c","0,25"),("p","25"),("a","100")]:
 entry(k,v);check(abs(app.p[k]-float(v.replace(",",".")))<1e-9,"Zucker Eingabe "+k)
drag("p",35);drag("a",88)
app.presets["dark"].invoke();update();check(sugar_chain(app.p["p"],app.p["a"],app.p["l"],app.p["c"])[1][-1]<1e-30,"Dunkelstellung")
app.presets["clear"].invoke();update();check(app.p["c"]==0,"Keine Lösung")
app.resetbtn.invoke();update();check(app.mode.get()=="film" and app.count.get()==2 and app.speed==1 and app.tau==0,"vollständiges Reset")
for w,h in [(1000,690),(1326,722),(1600,900)]:
 r.geometry(f"{w}x{h}+0+0");update(.2)
 app.radio["film"].invoke();app.presets["third"].invoke();update();snap(f"IF09_folien_{w}x{h}")
 app.radio["sugar"].invoke();update();snap(f"IF09_zucker_{w}x{h}")
r.geometry("1326x722+0+0");app.radio["film"].invoke();app.countbuttons[1].invoke();update();snap("IF09_eine_Folie_1326x722")
app.countbuttons[2].invoke();app.presets["cross"].invoke();update();snap("IF09_gekreuzt_1326x722")
app.radio["sugar"].invoke();app.presets["dark"].invoke();update();snap("IF09_zucker_dunkel_1326x722")
check("Bestimmt: 0,2 g/mL" in app.read.get(),"Konzentration aus Dunkelstellung")
check(not errors,"keine Callback-Ausnahmen")
print(n,"passed");app.close()
