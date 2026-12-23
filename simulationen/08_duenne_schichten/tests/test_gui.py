import sys,os
from pathlib import Path
import tkinter as tk
from PIL import ImageGrab
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from duenne_schichten import *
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
def choose(cb,n):
    cb.current(n);cb.event_generate("<<ComboboxSelected>>");flush()
for w,h in [(1000,690),(1336,738),(1600,900)]:
    root.geometry(f"{w}x{h}+0+0");flush();a.reset();flush()
    check(a.reset_btn.winfo_rooty()+a.reset_btn.winfo_height()<=root.winfo_rooty()+h,"controls visible "+str(w))
    shot(f"IF08_Start_{w}");check("550" in a.thick.get_title(),"wavelength display")
    for k,value in [("d","0,125"),("n0","1,4"),("n1","1,25"),("n2","2"),("lam","633"),("theta","40")]:
        set_entry(k,value);check(abs(a.p[k]-float(value.replace(",",".")))<1e-12,"entry "+k)
    set_entry("d","NaN");check(a.p["d"]==.125,"bad entry")
    set_entry("theta",99);check(a.p["theta"]==40,"clamp")
    a.sliders["d"].set(.4);flush();check(abs(a.p["d"]-.4)<1e-10,"slider")
    choose(a.pattern_box,1);check(a.pattern.get()==PATTERNS[1] and str(a.sliders["span"].cget("state"))=="normal","wedge")
    set_entry("span","2,2");check(a.p["span"]==2.2,"span entry")
    choose(a.light_box,1);check(a.light.get()==LIGHTS[1],"mono")
    shot(f"IF08_Keil_{w}")
    choose(a.coherence_box,1);check(str(a.sliders["lc"].cget("state"))=="normal","finite coherence")
    set_entry("lc","0,15");check(a.p["lc"]==.15,"Lc entry")
    check(len(a.thick.lines)==4,"coherence curve")
    choose(a.pattern_box,2);check(a.pattern.get()==PATTERNS[2],"rings")
    choose(a.light_box,0);choose(a.coherence_box,0);shot(f"IF08_Ringe_{w}")
    choose(a.pattern_box,3);check(a.pattern.get()==PATTERNS[3] and str(a.sliders["span"].cget("state"))=="disabled","angle rings")
    shot(f"IF08_Neigung_{w}");set_entry("n0","1,5");set_entry("n1",1);set_entry("n2",1);shot(f"IF08_Steil_{w}");choose(a.coherence_box,2);check(str(a.sliders["lc"].cget("state"))=="disabled","incoherent")
    a.reset_btn.invoke();flush();check(a.p==DEFAULT and a.pattern.get()==PATTERNS[0] and a.light.get()==LIGHTS[0] and a.coherence.get()==COHERENCE[0],"full reset")
    set_entry("d",0);shot(f"IF08_Null_{w}");check("Grenzfläche" in a.sketch.get_title(),"zero layer sketch");check("R=0" in a.spec.get_title(),"zero thickness zero reflection equal external indices")
print(f"{count}/{count} PASS");root.destroy()
