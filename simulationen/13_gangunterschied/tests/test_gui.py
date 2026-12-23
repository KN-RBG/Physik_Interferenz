import sys,os,time
from pathlib import Path
import tkinter as tk
from PIL import ImageGrab
from matplotlib.backend_bases import MouseEvent
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from gangunterschied import *
path=Path(__file__).parent
root=tk.Tk();a=App(root);count=0
def check(cond,label):
    global count
    assert cond,label
    count+=1;print("PASS",label)
def flush():root.update();root.update_idletasks()
def shot(name):
    flush();ImageGrab.grab(bbox=(root.winfo_rootx(),root.winfo_rooty(),root.winfo_rootx()+root.winfo_width(),root.winfo_rooty()+root.winfo_height())).save(path/(name+".png"))
def set_entry(k,value):
    a.entries[k].focus_force();a.fields[k].set(str(value));a.entries[k].event_generate("<Return>");flush()
def event(kind,x,y):
    px,py=a.field.transData.transform((x,y));me=MouseEvent(kind,a.canvas,px,py,button=1);a.canvas.callbacks.process(kind,me)
for w,h in [(1000,690),(1336,738),(1600,900)]:
    root.geometry(f"{w}x{h}+0+0");flush();a.reset();flush()
    check(a.reset_btn.winfo_rooty()+a.reset_btn.winfo_height()<=root.winfo_rooty()+h,"controls visible "+str(w))
    shot(f"IF13_Start_{w}")
    for k,value in [("d","2,4"),("x","-1,2"),("y","0,9")]:
        set_entry(k,value);check(abs(a.p[k]-float(value.replace(",",".")))<1e-12,"entry "+k)
    set_entry("d","NaN");check(a.p["d"]==2.4,"bad entry")
    set_entry("d",99);check(a.p["d"]==4,"clamp")
    a.sliders["d"].set(2);flush();check(abs(a.p["d"]-2)<1e-10,"slider")
    event("button_press_event",.8,1.2);event("motion_notify_event",2.4,-.01);event("button_release_event",2.4,-.01);flush()
    check(abs(a.p["x"]-2.4)<.03 and a.p["y"]==0 and not a.drag,"field drag and axial snap")
    for k in ("bisector","between","left","right"):
        a.presets[k].invoke();flush();check((a.p["x"],a.p["y"])==preset(a.p["d"],k) and a.mode.get()=="Frei","preset "+k)
        if k in ("left","right"):check(abs(geometry(a.p["d"],a.p["x"],a.p["y"])[2])==a.p["d"],"exact maximum "+k)
        if k=="right":shot(f"IF13_Rechts_{w}")
    a.play.invoke();flush();check(a.mode.get()=="Kreisbahn" and a.running,"start circle")
    a.play.invoke();flush();check(not a.running,"pause")
    set_entry("r","2,4");set_entry("phi",90);check((a.p["x"],a.p["y"])==(0,2.4),"circle at 90")
    set_entry("phi",180);check((a.p["x"],a.p["y"])==(-2.4,0),"circle at 180")
    set_entry("phi",0);check((a.p["x"],a.p["y"])==(2.4,0),"circle at 0")
    set_entry("speed","0,25");a.play.invoke();time.sleep(.2);flush();check(a.running and 0<a.p["phi"]<180,"animated angle")
    a.play.invoke();v=a.p["phi"];time.sleep(.12);flush();check(not a.running and a.p["phi"]==v,"pause stable")
    shot(f"IF13_Kreis_{w}")
    event("button_press_event",.7,.8);event("button_release_event",.7,.8);flush();check(a.mode.get()=="Frei" and not a.running,"drag exits circle")
    set_entry("d",0);shot(f"IF13_Null_{w}");check(geometry(0,a.p["x"],a.p["y"])[2]==0,"coincident")
    a.reset_btn.invoke();flush();check(a.p==DEFAULT and a.mode.get()=="Frei" and not a.running,"full reset")
print(f"{count}/{count} PASS");root.destroy()
