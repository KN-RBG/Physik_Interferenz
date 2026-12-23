import sys,os,time
from pathlib import Path
import tkinter as tk
from PIL import ImageGrab
from matplotlib.backend_bases import MouseEvent
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from interferenz_im_raum import *
path=Path(__file__).parent
root=tk.Tk();a=App(root);count=0
def check(cond,label):
    global count
    assert cond,label
    count+=1;print("PASS",label)
def flush():
    root.update();root.update_idletasks()
def shot(name):
    flush();ImageGrab.grab(bbox=(root.winfo_rootx(),root.winfo_rooty(),root.winfo_rootx()+root.winfo_width(),root.winfo_rooty()+root.winfo_height())).save(path/(name+".png"))
def set_entry(k,value):
    a.entries[k].focus_force();a.fields[k].set(str(value));a.entries[k].event_generate("<Return>");flush()
def click(ax,x,y):
    px,py=ax.transData.transform((x,y));me=MouseEvent("button_press_event",a.canvas,px,py,button=1);a.canvas.callbacks.process("button_press_event",me)
    me=MouseEvent("button_release_event",a.canvas,px,py,button=1);a.canvas.callbacks.process("button_release_event",me);flush()
for w,h in [(1000,690),(1336,738),(1600,900)]:
    root.geometry(f"{w}x{h}+0+0");flush();a.reset();flush()
    check(a.reset_btn.winfo_rooty()+a.reset_btn.winfo_height()<=root.winfo_rooty()+h,"controls visible "+str(w))
    shot(f"IF01_Wellenwanne_{w}");check("Gleich große Amplituden" in a.model_note.get(),"amplitude explanation");check("keine Intensität" in a.color_scale.get_title(),"signed displacement colorbar");check(len(a.fig.axes)==4 and not hasattr(a,"profile"),"AB intensity plot removed")
    for k,value in [("d","0,8"),("lam","0,8"),("phase","90"),("px","-1,2"),("py","0,9")]:
        set_entry(k,value);check(abs(a.p[k]-float(value.replace(",",".")))<1e-12,"entry "+k)
    set_entry("d","NaN");check(a.p["d"]==.8,"bad entry")
    set_entry("d",99);check(a.p["d"]==2.4,"clamp")
    a.sliders["d"].set(.4);flush();check(abs(a.p["d"]-.4)<1e-10,"slider")
    click(a.field,.8,1.2);check(abs(a.p["px"]-.8)<.03 and abs(a.p["py"]-1.2)<.03,"field click")
    a.lock_check.invoke();flush();click(a.field,.5,-.7);check(a.lock.get() and a.p["px"]==XAB and abs(a.p["py"]+.7)<.03,"AB locked field click")
    a.mode_box.current(2);a.mode_box.event_generate("<<ComboboxSelected>>");flush();check(a.lock.get(),"sound mode")
    a.n.set(1);a.request_draw();flush();check(len(a.graph.lines)==2,"one source curves")
    a.n.set(2);a.show.set("Amplitude");a.lines.set(False);a.request_draw();flush()
    shot(f"IF01_Schall_{w}");check("Abstand ab" in a.model_note.get(),"spread explanation");check("Schwingungsamplitude" in a.color_scale.get_title(),"amplitude colorbar")
    set_entry("pos",125);check(a.cycles==1.25,"seek")
    a.rewind_btn.invoke();set_entry("speed","0,25");a.play.invoke();root.update();time.sleep(.18);flush();check(0<a.cycles<2 and a.running,"animation")
    a.play.invoke();t=a.cycles;time.sleep(.12);flush();check(a.cycles==t,"pause")
    a.rewind_btn.invoke();flush();check(a.cycles==0,"rewind")
    a.reset_btn.invoke();flush();check(a.p==DEFAULT and a.mode.get()==MODES[0] and a.n.get()==2 and a.lines.get() and a.show.get()=="Momentanbild" and not a.lock.get(),"full reset")
    set_entry("d",0);set_entry("phase",180);set_entry("pos",50);shot(f"IF01_Grenzfall_{w}")
    check("überall" in a.field.get_title(),"coincident explanation")
print(f"{count}/{count} PASS")
root.destroy()
