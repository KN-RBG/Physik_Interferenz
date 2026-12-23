#!/usr/bin/env python3
"""IF01 – Interferenz im Raum. Python 3, NumPy, Matplotlib, Tkinter.
Ideale kohärente monochromatische Punktquellen; stationärer Betrieb.
"""
import math
import time
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.patches import Circle
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans","font.size":10,
                            "axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
NAVY="#16384d"; INK="#253946"; BLUE="#246da3"; RED="#c83d42"; GREEN="#21815e"; GOLD="#bb751b"
LIGHT="#f1f6fa"; BG="#e8eff4"; GRID="#d9e3eb"
XAB=2.4; YAB=2.1; RMIN=.15
MODES=("Wellenwanne (idealisiert)","Schall (idealisiert)","Schall (mit Abnahme)")
DEFAULT={"d":1.2,"lam":.8,"phase":0.,"px":1.1,"py":1.3,"speed":1.}
SPEC=(("d","Senderabstand","d","m",0,2.4,.05),("lam","Wellenlänge","λ","m",.3,1.8,.05),
      ("phase","Anfangsphase 2","φ₂","°",-180,180,5),("px","Messpunkt","x","m",-3,3,.05),
      ("py","Messpunkt","y","m",-2.1,2.1,.05),("speed","Tempo","","×",.25,2,.25))
def fmt(v,n=3):
    if not math.isfinite(float(v)):return "–"
    if abs(v)<5e-14:v=0.
    return f"{v:.{n}f}".rstrip("0").rstrip(".").replace(".",",") or "0"
def tick(v,pos=None):return fmt(v,2)
def distances(x,y,d):
    return np.hypot(np.asarray(x)+d/2,y),np.hypot(np.asarray(x)-d/2,y)
def phasors(x,y,d,lam,phase,n=2,spread=False):
    """Complex phasors at t=0; source 2 leads source 1 by phase (degrees).
    Source circles excluded from 1/r model, no singular value computed."""
    r1,r2=distances(x,y,d)
    a1=np.where(r1>=RMIN,1/np.maximum(r1,RMIN),np.nan) if spread else np.ones_like(r1)
    a2=np.where(r2>=RMIN,1/np.maximum(r2,RMIN),np.nan) if spread else np.ones_like(r2)
    z1=a1*np.exp(-2j*np.pi*r1/lam)
    z2=a2*np.exp(1j*(math.radians(phase)-2*np.pi*r2/lam)) if n==2 else np.zeros_like(z1)
    return z1,z2
def conditions(d,lam,phase,half=0.):
    """Signed path differences r2-r1, constructive/destructive phase loci.
    At |delta|=d>0, the hyperbola degenerates into an outer axial ray.
    At d=0 the spatial phase difference is constant, not a line."""
    if d<1e-12:return []
    off=phase/360.-half
    mlo=math.ceil(off-d/lam-1e-10);mhi=math.floor(off+d/lam+1e-10)
    return [(m, min(d,max(-d,lam*(off-m)))) for m in range(mlo,mhi+1)]
def locus(delta,d):
    if abs(delta)<1e-10:return np.zeros(2),np.array([-2.2,2.2])
    if abs(abs(delta)-d)<1e-9:
        return -np.sign(delta)*np.array([d/2,3.2]),np.zeros(2)
    a=abs(delta)/2;b=math.sqrt(max(0,(d/2)**2-a*a))
    y=np.linspace(-2.2,2.2,300)
    return -np.sign(delta)*a*np.sqrt(1+(y/b)**2),y
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("01 – Interferenz im Raum");root.geometry("1280x800");root.minsize(910,650)
        root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        st=ttk.Style(root);st.theme_use("clam")
        for cl in ("TFrame","TLabel","TCheckbutton","TRadiobutton"):st.configure(cl,background=LIGHT,foreground=INK)
        st.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19)
        st.configure("TButton",padding=(5,3));st.configure("Primary.TButton",background=BLUE,foreground="white")
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="01 – Interferenz im Raum",bg=NAVY,fg="white",font=("DejaVu Sans",15,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Interferenz · Zwei kohärente Punktquellen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,padding=4,width=260);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(3,2,width_ratios=[1.45,1],height_ratios=[1.2,1,.10])
        self.field=self.fig.add_subplot(gs[:2,0]);self.vec=self.fig.add_subplot(gs[0,1]);self.color_scale=self.fig.add_subplot(gs[2,0]);self.graph=self.fig.add_subplot(gs[1:,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.resize),add="+")
        self.p=dict(DEFAULT);self.cycles=0.;self.running=False;self.pending=None;self.syncing=False;self.drag=False;self.last=time.monotonic()
        self.mode=tk.StringVar(value=MODES[0]);self.n=tk.IntVar(value=2);self.lines=tk.BooleanVar(value=True)
        self.show=tk.StringVar(value="Momentanbild");self.lock=tk.BooleanVar(value=False)
        self.input_status=tk.StringVar(value="");self.model_note=tk.StringVar()
        cb=ttk.Combobox(self.left,textvariable=self.mode,values=MODES,state="readonly",width=28);cb.pack(fill="x");cb.bind("<<ComboboxSelected>>",self.mode_change);self.mode_box=cb
        self.note_label=ttk.Label(self.left,textvariable=self.model_note,wraplength=246,justify="left",font=("DejaVu Sans",9));self.note_label.pack(anchor="w",fill="x",pady=(2,0))
        row=ttk.Frame(self.left);row.pack(fill="x",pady=2)
        for k in (1,2):ttk.Radiobutton(row,text=f"{k} Sender",variable=self.n,value=k,command=self.request_draw).pack(side="left")
        row=ttk.Frame(self.left);row.pack(fill="x")
        for k in ("Momentanbild","Amplitude"):ttk.Radiobutton(row,text=k,variable=self.show,value=k,command=self.request_draw).pack(side="left")
        self.line_check=ttk.Checkbutton(self.left,text="Maxima- und Minima-Linien",variable=self.lines,command=self.request_draw);self.line_check.pack(anchor="w")
        self.lock_check=ttk.Checkbutton(self.left,text="Mikrofon auf Strecke AB",variable=self.lock,command=self.lock_change);self.lock_check.pack(anchor="w")
        self.values={};self.fields={};self.sliders={};self.entries={}
        for spec in SPEC:self.add_row(*spec)
        self.add_row("pos","Zeitfortschritt","","%",0,200,1)
        row=ttk.Frame(self.left);row.pack(fill="x",pady=(4,0))
        self.play=ttk.Button(row,text="Start",width=6,command=self.toggle,style="Primary.TButton");self.play.pack(side="left",expand=True,fill="x")
        self.rewind_btn=ttk.Button(row,text="Anfang",width=6,command=self.rewind);self.rewind_btn.pack(side="left",expand=True,fill="x",padx=2)
        self.reset_btn=ttk.Button(row,text="Startwerte",width=10,command=self.reset);self.reset_btn.pack(side="left",expand=True,fill="x")
        ttk.Label(self.left,textvariable=self.input_status,foreground=RED,wraplength=246,font=("DejaVu Sans",9)).pack(anchor="w")
        self.canvas.mpl_connect("button_press_event",self.press);self.canvas.mpl_connect("motion_notify_event",self.move);self.canvas.mpl_connect("button_release_event",self.release)
        self.draw();root.after(90,self.timer);root.protocol("WM_DELETE_WINDOW",root.destroy)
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
        r=ttk.Frame(f);r.pack(fill="x");v=self.p.get(key,0.)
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
            self.fields[k].set(fmt(self.values[k].get()));self.input_status.set("Ungültige Eingabe.");return
        self.change(k,min(hi,max(lo,v)))
    def sync(self,k,v):
        self.syncing=True;self.values[k].set(v);self.fields[k].set(fmt(v));self.syncing=False
    def change(self,k,v):
        self.input_status.set("")
        if k=="px" and self.lock.get():v=XAB
        self.sync(k,v)
        if k=="pos":
            self.running=False;self.cycles=v/100.;self.play.config(text="Start")
        else:self.p[k]=v
        self.request_draw()
    def lock_change(self):
        if self.lock.get():self.p["px"]=XAB;self.sync("px",XAB)
        state="disabled" if self.lock.get() else "normal"
        self.sliders["px"].configure(state=state);self.entries["px"].configure(state=state);self.request_draw()
    def mode_change(self,event=None):
        self.lock.set(self.mode.get()!=MODES[0]);self.lock_change()
    def toggle(self):
        if self.cycles>=2.:self.cycles=0.;self.sync("pos",0.)
        self.running=not self.running;self.last=time.monotonic();self.play.config(text="Pause" if self.running else "Start");self.request_draw()
    def rewind(self):
        self.running=False;self.cycles=0.;self.sync("pos",0.);self.play.config(text="Start");self.request_draw()
    def reset(self):
        self.mode.set(MODES[0]);self.n.set(2);self.lines.set(True);self.show.set("Momentanbild");self.lock.set(False)
        self.p=dict(DEFAULT)
        for k,v in self.p.items():self.sync(k,v)
        self.lock_change();self.input_status.set("");self.rewind()
    def request_draw(self):
        if self.pending is None:self.pending=self.root.after_idle(self.draw)
    def timer(self):
        now=time.monotonic()
        if self.running:
            self.cycles=min(2.,self.cycles+(now-self.last)*self.p["speed"]/4)
            self.sync("pos",self.cycles*100)
            if self.cycles>=2:self.running=False;self.play.config(text="Start")
            if self.pending is not None:
                self.root.after_cancel(self.pending);self.pending=None
            self.draw(immediate=True)
        self.last=now;self.root.after(90,self.timer)
    def press(self,e):
        if e.button==1 and e.inaxes==self.field:
            self.drag=True;self.move(e)
    def move(self,e):
        if not self.drag or e.xdata is None or e.ydata is None:return
        if e.inaxes==self.field:
            x=XAB if self.lock.get() else float(np.clip(e.xdata,-3,3));y=float(np.clip(e.ydata,-2.1,2.1))
        else:return
        self.p.update(px=x,py=y);self.sync("px",x);self.sync("py",y);self.request_draw()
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
        d,lam,phase,x,y=(self.p[k] for k in ("d","lam","phase","px","py"))
        n=self.n.get();spread=self.mode.get()==MODES[2];theta=2*np.pi*self.cycles
        self.model_note.set("Beide Sender gleich stark; Amplitude nimmt mit dem Abstand ab (1/r)." if spread else "Gleich große Amplituden der Einzelwellen, ohne Abnahme mit dem Abstand.")
        z1,z2=phasors(x,y,d,lam,phase,n,spread);z=z1+z2;z1,z2,z=(complex(v) for v in (z1,z2,z))
        r1,r2=(float(v) for v in distances(x,y,d));delta=r2-r1;diff=phase/360-delta/lam
        ax=self.field;self.common(ax,r"$x\,/\,\mathrm{m}$",r"$y\,/\,\mathrm{m}$")
        xx,yy=np.meshgrid(np.linspace(-3,3,300),np.linspace(-2.2,2.2,220))
        a,b=phasors(xx,yy,d,lam,phase,n,spread);result=a+b
        amplitude=self.show.get()=="Amplitude";q=np.abs(result) if amplitude else np.real(result*np.exp(1j*theta))
        ax.imshow(q,origin="lower",extent=(-3,3,-2.2,2.2),cmap="viridis" if amplitude else "RdBu_r",vmin=0 if amplitude else -2,vmax=2,interpolation="bilinear",aspect="equal")
        if n==2 and self.lines.get():
            for kind,c,ls in ((0,GREEN,"-"),(.5,GOLD,"--")):
                for _,dlt in conditions(d,lam,phase,kind):
                    lx,ly=locus(dlt,d);ax.plot(lx,ly,color=c,ls=ls,lw=1.6,zorder=3)
        if spread:
            for xpos in [-d/2]+([d/2] if n==2 else []):ax.add_patch(Circle((xpos,0),RMIN,facecolor="#d9e3eb",edgecolor=INK,zorder=4))
        for xpos,c,label in [(-d/2,BLUE,"1")]+([(d/2,RED,"2")] if n==2 else []):
            ax.scatter([xpos],[0],s=42,c=c,edgecolor="white",zorder=5);ax.annotate(label,(xpos,0),xytext=(-9 if label=="1" else 8,-15),textcoords="offset points",color=INK,weight="bold")
            ax.plot([xpos,x],[0,y],c=c,lw=1.5,zorder=4)
        ax.plot([XAB,XAB],[-YAB,YAB],c=INK,ls=":",lw=1.3);ax.text(XAB,-YAB+.05," A",va="bottom",color=INK);ax.text(XAB,YAB-.05," B",va="top",color=INK)
        ax.scatter([x],[y],s=60,facecolor="white",edgecolor=INK,zorder=6);ax.annotate("P",(x,y),xytext=(5,6),textcoords="offset points",color=INK)
        ax.set(xlim=(-3,3),ylim=(-2.2,2.2));ax.set_aspect("equal",adjustable="box")
        maxn=len(conditions(d,lam,phase));minn=len(conditions(d,lam,phase,.5))
        title="Amplitude" if amplitude else "Momentanbild"
        if n==1:title+=" · ein Sender"
        elif d<1e-12:title+=" · überall gleiche Phase" if abs(phase)<1e-9 else " · überall gleiche Phasendifferenz"
        else:title+=f" · {maxn} Max. / {minn} Min." if not spread else f" · {maxn} gleich / {minn} gegen"
        ax.set_title(title,fontsize=10,color=INK)
        if n==2 and self.lines.get() and d>1e-12:
            from matplotlib.lines import Line2D
            ax.legend(handles=[Line2D([0],[0],color=GREEN,label="Gleichphasig"),Line2D([0],[0],color=GOLD,ls="--",label="Gegenphasig")],loc="upper left",fontsize=7,framealpha=.85)
        ax=self.vec;self.common(ax);ax.axhline(0,color=GRID);ax.axvline(0,color=GRID)
        finite=math.isfinite(abs(z))
        scale=max(2.15,1.15*(abs(z1)+abs(z2))) if finite else 2.15
        ax.set(xlim=(-scale,scale),ylim=(-scale,scale));ax.set_aspect("equal",adjustable="box")
        if finite:
            u=z1*np.exp(1j*theta);v=z2*np.exp(1j*theta)
            for origin,target,c in [(0,u,BLUE),(u,u+v,RED),(0,u+v,GREEN)]:
                if abs(target-origin)>1e-12:ax.annotate("",xy=(target.real,target.imag),xytext=(complex(origin).real,complex(origin).imag),arrowprops=dict(arrowstyle="->",color=c,lw=2.2))
            ax.scatter([0],[0],s=10,color=INK)
        ax.set_title("Zeigeraddition (gegen Uhrzeiger)",fontsize=9,color=INK)
        rtext=r"$s_1="+fmt(r1).replace(",",r"{,}")+r"\,\mathrm{m}"+(r",\quad s_2="+fmt(r2).replace(",",r"{,}")+r"\,\mathrm{m}" if n==2 else "")+"$"
        detail=(r"$\Delta s="+fmt(delta).replace(",",r"{,}")+r"\,\mathrm{m},\quad \Delta\varphi="+fmt(diff*360,1).replace(",",r"{,}")+r"^\circ$") if n==2 else "Keine Interferenz mit einem Sender"
        ax.set_xlabel(rtext+"\n"+detail,fontsize=9)
        if not finite:ax.text(.5,.53,"Messpunkt im\nNahbereich – ausgeschlossen",ha="center",transform=ax.transAxes,color=RED)
        ax=self.color_scale;self.common(ax)
        lo=0 if amplitude else -2
        ax.imshow(np.linspace(lo,2,256)[None,:],origin="lower",extent=(lo,2,0,1),
                  cmap="viridis" if amplitude else "RdBu_r",vmin=lo,vmax=2,aspect="auto")
        ax.set_yticks([]);ax.set_xticks([0,1,2] if amplitude else [-2,0,2])
        ax.set_xticklabels(["0","1","2"] if amplitude else ["−2 · negativ (blau)","0 · weiß","+2 · positiv (rot)"],fontsize=8)
        ax.set_title(r"Schwingungsamplitude $A/A_0$" if amplitude else r"Momentane Auslenkung $s/s_0$ (keine Intensität)",fontsize=9,color=INK)
        if spread:ax.set_xlabel("Größere Beträge farblich gesättigt",fontsize=8,color=INK)
        ax=self.graph;self.common(ax,r"$t\,/\,T$",r"$s\,/\,s_0$ (relativ)")
        if finite:
            tt=np.linspace(0,self.cycles,max(2,int(self.cycles*220)+1));e=np.exp(2j*np.pi*tt)
            ax.plot(tt,np.real(z1*e),c=BLUE,label="Sender 1")
            if n==2:ax.plot(tt,np.real(z2*e),c=RED,label="Sender 2")
            ax.plot(tt,np.real(z*e),c=GREEN,lw=2,label="Summe");ax.scatter([self.cycles],[np.real(z*np.exp(1j*theta))],c=GREEN,s=18)
        ax.set(xlim=(0,2),ylim=(-scale,scale));ax.set_title("Schwingungen am Messpunkt P",fontsize=10,color=INK);ax.grid(color=GRID,alpha=.65)
        if finite:ax.legend(loc="upper right",fontsize=8)
        if immediate:self.canvas.draw()
        else:self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();app=App(root);root.mainloop()
