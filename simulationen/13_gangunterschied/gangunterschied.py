#!/usr/bin/env python3
"""IF13 – Gangunterschied zweier Punktquellen. Exakte ebene Geometrie.
Python 3, Tkinter, NumPy und Matplotlib. Keine Fernfeldnäherung.
"""
import math
import time
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import Circle
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans","font.size":10,
                            "axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
NAVY="#16384d";INK="#253946";BLUE="#246da3";RED="#c83d42";GREEN="#21815e";GOLD="#bb751b"
LIGHT="#f1f6fa";BG="#e8eff4";GRID="#d9e3eb"
DEFAULT={"d":2.,"x":1.4,"y":1.7,"r":2.5,"phi":55.,"speed":1.}
SPEC=(("d","Quellenabstand","d","m",0,4,.05),("x","Messpunkt","x","m",-4,4,.05),("y","Messpunkt","y","m",-3,3,.05),
      ("r","Kreisradius","r","m",.1,2.8,.05),("phi","Winkel","φ","°",-180,180,1),("speed","Tempo","","×",.25,2,.25))
def fmt(v,n=3):
    if not math.isfinite(float(v)):return "–"
    if abs(v)<5e-14:v=0.
    raw=f"{v:.{n}f}"
    return (raw.rstrip("0").rstrip(".") if n else raw).replace(".",",") or "0"
def tick(v,pos=None):return fmt(v,2)
def mt(v,n=3):return fmt(v,n).replace(",",r"{,}")
def geometry(d,x,y):
    """S1=(-d/2,0), S2=(d/2,0). Signed δ=s2−s1."""
    s1=math.hypot(x+d/2,y);s2=math.hypot(x-d/2,y)
    # Stable rationalization of difference, including coincident source/point.
    delta=-2*d*x/(s1+s2) if s1+s2 else 0.
    return s1,s2,delta
def equality(d,x,y):
    """Classification of exact geometric equality, not merely rounded lengths."""
    if d==0:return "coincident"
    if y==0 and x<=-d/2:return "left"
    if y==0 and x>= d/2:return "right"
    if x==0:return "bisector"
    return "interior"
def circle_point(r,phi):
    a=math.radians(phi);x=r*math.cos(a);y=r*math.sin(a)
    # The cardinal positions are exact, even with floating point trig.
    if abs(x)<1e-14:x=0.
    if abs(y)<1e-14:y=0.
    return x,y
def preset(d,k):
    return {"bisector":(0,1.8),"between":(d/4,0),"left":(-d/2-1.3,0),"right":(d/2+1.3,0)}[k]
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("13 – Gangunterschied zweier Punktquellen");root.geometry("1280x800");root.minsize(910,650)
        root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        st=ttk.Style(root);st.theme_use("clam")
        for cl in ("TFrame","TLabel","TCheckbutton","TRadiobutton"):st.configure(cl,background=LIGHT,foreground=INK)
        st.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19)
        st.configure("TButton",padding=(5,3));st.configure("Primary.TButton",background=BLUE,foreground="white")
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="13 – Gangunterschied zweier Punktquellen",bg=NAVY,fg="white",font=("DejaVu Sans",15,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Interferenz · Exakte geometrische Wege",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,padding=4,width=260);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(2,2,width_ratios=[1.55,1],height_ratios=[1,1])
        self.field=self.fig.add_subplot(gs[:,0]);self.bars=self.fig.add_subplot(gs[0,1]);self.bound=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.resize),add="+")
        self.p=dict(DEFAULT);self.pending=None;self.syncing=False;self.drag=False;self.running=False;self.last=time.monotonic()
        self.mode=tk.StringVar(value="Frei");self.msg=tk.StringVar(value="")
        ttk.Label(self.left,text="Messpunkt P",font=("DejaVu Sans",10,"bold")).pack(anchor="w")
        row=ttk.Frame(self.left);row.pack(fill="x")
        for k in ("Frei","Kreisbahn"):ttk.Radiobutton(row,text=k,variable=self.mode,value=k,command=self.mode_change).pack(side="left")
        ttk.Label(self.left,text="P im Bild anklicken oder ziehen.",font=("DejaVu Sans",9),wraplength=246).pack(anchor="w",pady=(0,4))
        self.values={};self.fields={};self.sliders={};self.entries={}
        for spec in SPEC:self.add_row(*spec)
        ttk.Label(self.left,text="Besondere Messpunkte",font=("DejaVu Sans",10,"bold")).pack(anchor="w",pady=(5,1))
        self.presets={}
        for pair in [(("bisector","Mittelsenkrechte"),("between","Dazwischen")),(("left","Links außen"),("right","Rechts außen"))]:
            row=ttk.Frame(self.left);row.pack(fill="x",pady=1)
            for k,label in pair:
                b=ttk.Button(row,text=label,width=13,command=lambda key=k:self.choose(key));b.pack(side="left",expand=True,fill="x",padx=1);self.presets[k]=b
        row=ttk.Frame(self.left);row.pack(fill="x",pady=(4,0))
        self.play=ttk.Button(row,text="Start Kreisfahrt",command=self.toggle,width=13,style="Primary.TButton");self.play.pack(side="left",expand=True,fill="x",padx=(0,2))
        self.reset_btn=ttk.Button(row,text="Startwerte",command=self.reset,width=10);self.reset_btn.pack(side="left",expand=True,fill="x")
        ttk.Label(self.left,textvariable=self.msg,foreground=RED,wraplength=246,font=("DejaVu Sans",9)).pack(anchor="w")
        self.canvas.mpl_connect("button_press_event",self.press);self.canvas.mpl_connect("motion_notify_event",self.move);self.canvas.mpl_connect("button_release_event",self.release)
        self.mode_change();root.after(90,self.timer);root.protocol("WM_DELETE_WINDOW",root.destroy)
    def resize(self):
        w=self.canvas.get_tk_widget();ww,hh=w.winfo_width(),w.winfo_height()
        if ww>30 and hh>30 and (abs(self.fig.bbox.width-ww)>1 or abs(self.fig.bbox.height-hh)>1):
            self.fig.set_size_inches(ww/self.fig.dpi,hh/self.fig.dpi,forward=False);self.canvas.draw_idle()
    def add_row(self,key,description,symbol,unit,lo,hi,step):
        ttk,tk=self.ttk,self.tk
        f=ttk.Frame(self.left);f.pack(fill="x",pady=(2,0));row=ttk.Frame(f);row.pack(fill="x")
        ttk.Label(row,text=description).pack(side="left")
        if symbol:tk.Label(row,text="  "+symbol,font=("DejaVu Sans",10,"italic"),bg=LIGHT,fg=INK).pack(side="left")
        ttk.Label(row,text=" / "+unit).pack(side="left")
        r=ttk.Frame(f);r.pack(fill="x");v=self.p[key]
        dv=tk.DoubleVar(value=v);sv=tk.StringVar(value=fmt(v));self.values[key]=dv;self.fields[key]=sv
        slider=ttk.Scale(r,from_=lo,to=hi,variable=dv,command=lambda raw:self.slide(key,float(raw),lo,hi,step));slider.pack(side="left",fill="x",expand=True,padx=(0,5));self.sliders[key]=slider
        e=ttk.Entry(r,width=7,justify="right",textvariable=sv);e.pack(side="left");self.entries[key]=e
        e.bind("<Return>",lambda ev:self.entry(key,lo,hi));e.bind("<FocusOut>",lambda ev:self.entry(key,lo,hi))
    def slide(self,k,v,lo,hi,s):
        if not self.syncing:self.change(k,min(hi,max(lo,lo+round((v-lo)/s)*s)))
    def entry(self,k,lo,hi):
        try:
            v=float(self.fields[k].get().replace(",","."))
            if not math.isfinite(v):raise ValueError()
        except ValueError:
            self.fields[k].set(fmt(self.values[k].get()));self.msg.set("Ungültige Eingabe.");return
        self.change(k,min(hi,max(lo,v)))
    def sync(self,k,v):
        self.syncing=True;self.values[k].set(v);self.fields[k].set(fmt(v));self.syncing=False
    def point(self,x,y):
        self.p.update(x=x,y=y);self.sync("x",x);self.sync("y",y)
    def update_circle(self):
        self.point(*circle_point(self.p["r"],self.p["phi"]))
    def change(self,k,v):
        self.msg.set("");self.p[k]=v;self.sync(k,v)
        if k in ("r","phi") and self.mode.get()=="Kreisbahn":self.update_circle()
        if k=="phi":self.pause()
        self.request_draw()
    def pause(self):
        self.running=False;self.play.config(text="Start Kreisfahrt")
    def mode_change(self):
        self.pause();circle=self.mode.get()=="Kreisbahn"
        for k in ("x","y","r","phi","speed"):
            state="normal" if ((k in ("r","phi","speed"))==circle) else "disabled"
            self.sliders[k].configure(state=state);self.entries[k].configure(state=state)
        if circle:self.update_circle()
        self.request_draw()
    def choose(self,k):
        self.mode.set("Frei");self.mode_change();self.point(*preset(self.p["d"],k));self.request_draw()
    def toggle(self):
        if self.running:self.pause()
        else:
            if self.mode.get()!="Kreisbahn":self.mode.set("Kreisbahn");self.mode_change()
            self.last=time.monotonic();self.running=True;self.play.config(text="Pause")
        self.request_draw()
    def reset(self):
        self.p=dict(DEFAULT)
        for k,v in self.p.items():self.sync(k,v)
        self.mode.set("Frei");self.mode_change();self.msg.set("")
    def request_draw(self):
        if self.pending is None:self.pending=self.root.after_idle(self.draw)
    def timer(self):
        now=time.monotonic()
        if self.running:
            self.p["phi"]=(self.p["phi"]+(now-self.last)*90*self.p["speed"]+180)%360-180
            self.sync("phi",self.p["phi"]);self.update_circle()
            if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
            self.draw(immediate=True)
        self.last=now;self.root.after(90,self.timer)
    def press(self,e):
        if e.button==1 and e.inaxes==self.field:
            if self.mode.get()!="Frei":self.mode.set("Frei");self.mode_change()
            self.drag=True;self.move(e)
    def move(self,e):
        if not self.drag or e.inaxes!=self.field or e.xdata is None or e.ydata is None:return
        x=float(np.clip(e.xdata,-4,4));y=float(np.clip(e.ydata,-3,3))
        # Make the mathematically exact axial/bisector cases easy to reach by mouse.
        if abs(y)<.025:y=0.
        if abs(x)<.025:x=0.
        self.point(x,y);self.request_draw()
    def release(self,e):self.drag=False
    def common(self,ax,xlabel=None,ylabel=None):
        ax.clear();ax.set_facecolor("white");ax.tick_params(colors=INK,labelsize=9)
        for s in ax.spines.values():s.set_color(GRID)
        ax.xaxis.set_major_formatter(FuncFormatter(tick));ax.yaxis.set_major_formatter(FuncFormatter(tick))
        ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(5))
        if xlabel:ax.set_xlabel(xlabel,color=INK)
        if ylabel:ax.set_ylabel(ylabel,color=INK)
    def draw(self,immediate=False):
        self.pending=None
        d,x,y=(self.p[k] for k in ("d","x","y"));s1,s2,delta=geometry(d,x,y);case=equality(d,x,y)
        ax=self.field;self.common(ax,r"$x\,/\,\mathrm{m}$",r"$y\,/\,\mathrm{m}$")
        ax.grid(color=GRID,alpha=.7);ax.axvline(0,color=GRID,ls="--",lw=1)
        if d>0:
            ax.plot([-4,-d/2],[0,0],c=GREEN,ls="--",lw=2,zorder=2,label=r"$|\delta|=d$")
            ax.plot([d/2,4],[0,0],c=GREEN,ls="--",lw=2,zorder=2)
            ax.plot([-d/2,d/2],[0,0],c=INK,lw=1.6,zorder=2)
        else:ax.axhline(0,color=GRID,ls=":",lw=1)
        if self.mode.get()=="Kreisbahn":
            ax.add_patch(Circle((0,0),self.p["r"],fill=False,edgecolor=GOLD,ls=":",lw=1.4))
            ax.plot([0,x],[0,y],c=GOLD,ls=":",lw=1.2)
        # Actual coincident or partly overlapping paths: a thick blue path with
        # dashed red overlay preserves both exact geometries, no artificial offsets.
        for i,sx,c,ls,lw in [(1,-d/2,BLUE,"-",3.5),(2,d/2,RED,"--",2.0)]:
            ax.plot([sx,x],[0,y],c=c,ls=ls,lw=lw,zorder=4,label=rf"$s_{i}$")
            mx=(sx+x)/2;my=y/2
            # At exact axial/coincident positions avoid label overlap and keep both visible.
            ax.annotate(rf"$s_{i}$",(mx,my),
                        xytext=(0,11 if i==1 else (27 if abs(y)<.35 or d==0 else -16)),textcoords="offset points",ha="center",color=c,fontsize=9,
                        bbox=dict(boxstyle="round,pad=.12",fc="white",ec="none",alpha=.85),zorder=7)
            ax.scatter([sx],[0],s=65,c=c,edgecolor="white",zorder=6)
            ax.annotate(rf"$S_{i}$",(sx,0),xytext=(-10 if i==1 else 10,-18),textcoords="offset points",ha="center",color=c,zorder=7)
        if d>0:
            ax.annotate("",xy=(d/2,-.55),xytext=(-d/2,-.55),arrowprops=dict(arrowstyle="<->",color=INK,lw=1.3))
            ax.text(0,-.7,rf"$d={mt(d)}\,\mathrm{{m}}$",ha="center",va="top",color=INK,fontsize=9)
        ax.scatter([x],[y],s=70,facecolor="white",edgecolor=INK,zorder=8);ax.annotate("$P$",(x,y),xytext=(-8 if x>3.5 else 7,-8 if y>2.6 else 7),textcoords="offset points",ha="right" if x>3.5 else "left",color=INK,zorder=8,fontsize=11)
        ax.set(xlim=(-4.15,4.15),ylim=(-3.15,3.15));ax.set_aspect("equal",adjustable="box")
        ax.set_title("Wege von den Quellen zum Punkt P",fontsize=10,color=INK)
        if d>0:ax.legend(loc="upper left",fontsize=8,framealpha=.85)
        else:ax.legend(loc="upper left",fontsize=8,framealpha=.85)
        ax=self.bars;self.common(ax,r"Weglänge $s\,/\,\mathrm{m}$")
        maxlen=max(1.,s1,s2,d);ax.set(xlim=(0,maxlen*1.35),ylim=(-.75,2.05))
        ax.barh([1.3],[s1],height=.27,color=BLUE);ax.barh([.5],[s2],height=.27,color=RED)
        ax.set_yticks([.5,1.3]);ax.set_yticklabels([r"$s_2$",r"$s_1$"])
        ax.text(s1+.025*maxlen,1.3,fmt(s1)+" m",va="center",fontsize=9,color=BLUE)
        ax.text(s2+.025*maxlen,.5,fmt(s2)+" m",va="center",fontsize=9,color=RED)
        a,b=min(s1,s2),max(s1,s2)
        if b-a>1e-12:
            ax.vlines([a,b],[-.05,-.05],[.3,.3],color=GOLD,ls=":",lw=1.2)
            ax.annotate("",xy=(b,-.05),xytext=(a,-.05),arrowprops=dict(arrowstyle="<->",color=GOLD,lw=1.6))
        ax.text(maxlen*.675,-.33,rf"$|\delta|={mt(abs(delta))}\,\mathrm{{m}}$",ha="center",va="center",color=GOLD,fontsize=10)
        ax.grid(axis="x",color=GRID,alpha=.6);ax.set_title("Weglängen und ihr Unterschied",fontsize=10,color=INK)
        ax=self.bound;self.common(ax);ax.set_axis_off();ax.set(xlim=(-1.2,1.2),ylim=(-1.1,1.05))
        ax.set_title("Dreiecksungleichung",fontsize=10,color=INK)
        ax.text(0,.84,r"$\delta=s_2-s_1="+mt(delta)+r"\,\mathrm{m}$",ha="center",fontsize=12,color=INK)
        ax.text(0,.60,r"$|\delta|\leq d$",ha="center",fontsize=15,color=INK)
        if d>0:
            ax.plot([-1,1],[.14,.14],c=GRID,lw=8,solid_capstyle="round")
            ax.plot([-1,1],[.14,.14],c=INK,lw=1)
            for u,lab in [(-1,r"$-d$"),(0,"0"),(1,r"$+d$")]:
                ax.plot([u,u],[.09,.19],c=INK,lw=1);ax.text(u,.02,lab,ha="center",va="top",fontsize=10,color=INK)
            ax.scatter([float(np.clip(delta/d,-1,1))],[.14],s=90,c=GREEN if case in ("left","right") else GOLD,zorder=4)
        else:ax.scatter([0],[.14],s=90,c=GREEN);ax.text(0,.02,"0",ha="center",va="top")
        note={"coincident":"Quellen fallen zusammen:\nüberall gilt δ = 0 = d.",
              "left":"Linke Verlängerung:\nmaximaler Gangunterschied +d.",
              "right":"Rechte Verlängerung:\nmaximaler Betrag, δ = −d.",
              "bisector":"Mittelsenkrechte:\nbeide Wege gleich lang.",
              "interior":"Hier ist der Betrag kleiner als d."}[case]
        ax.text(0,-.31,note,ha="center",va="center",fontsize=10,color=GREEN if case in ("left","right","coincident") else INK)
        ax.text(0,-.77,"Gleichheit nur auf den äußeren\nHalbgeraden (einschl. Quellen)." if d>0 else "Sonderfall: d = 0.",ha="center",va="center",fontsize=9,color=INK)
        if self.mode.get()=="Kreisbahn":
            ax.text(0,-1.02,"Kreisfahrt gegen Uhrzeigersinn",ha="center",fontsize=8,color=GOLD)
        if immediate:self.canvas.draw()
        else:self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();app=App(root);root.mainloop()
