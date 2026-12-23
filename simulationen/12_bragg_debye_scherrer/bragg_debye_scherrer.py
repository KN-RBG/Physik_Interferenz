#!/usr/bin/env python3
"""IF12 – Bragg-Reflexion und Debye-Scherrer, selbstständiges Python/Tk/NumPy/Matplotlib."""
import math
import sys
import time
import unittest
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
from matplotlib.ticker import FuncFormatter, MaxNLocator
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans",
                            "font.size":10,"axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
NAVY="#16384d"; BG="#e8eff4"; LIGHT="#f1f6fa"; INK="#253946"; GRID="#d9e3eb"
BLUE="#246da3"; RED="#c83d42"; GREEN="#21815e"; GOLD="#c58b30"
MODES=("1 · Bragg-Reflexion","2 · Debye-Scherrer (Pulver)")
RATIOS=(1.,1/math.sqrt(2),1/math.sqrt(3))
def fmt(x,n=3):
    return f"{float(x):.{n}f}".rstrip("0").rstrip(".").replace(".",",") or "0"
def tick(x,pos=None): return fmt(x,3)
def entry_fmt(x): return fmt(x,5)
def mathnum(x,n=3):
    x=float(x)
    if x==0:return "0"
    if abs(x)>=1e5 or abs(x)<1e-3:
        e=math.floor(math.log10(abs(x)))
        return fmt(x/10**e,n).replace(",", "{,}")+r"\cdot10^{"+str(e)+"}"
    return fmt(x,n).replace(",", "{,}")
def path_difference(theta,d):
    return 2*d*np.sin(np.deg2rad(theta))
def phase_cycles(theta,d,w):
    if d<=0 or w<=0:raise ValueError("Positive lengths required")
    return path_difference(theta,d)/w
def amplitude(theta,d,w,N):
    """Normalized complex wave sum; direct phasor approach for scalar or array."""
    if N<1 or int(N)!=N:raise ValueError("Positive integral plane count required")
    q=np.remainder(phase_cycles(theta,d,w),1.)
    return np.mean(np.exp(2j*np.pi*q[...,None]*np.arange(N)),axis=-1)
def intensity(theta,d,w,N):
    """Fejér kernel normalized to N², robust at integral q."""
    if N<1 or int(N)!=N:raise ValueError("Positive integral plane count required")
    u=np.remainder(phase_cycles(theta,d,w)+.5,1.)-.5
    return (np.sinc(N*u)/np.sinc(u))**2
def glancing_angle(m,d,w):
    if m<1 or int(m)!=m or d<=0 or w<=0:raise ValueError("Positive order and lengths required")
    x=m*w/(2*d)
    if x>1+2e-15:return None
    return math.degrees(math.asin(min(1.,x)))
def orders(d,w):
    return [(m,glancing_angle(m,d,w)) for m in range(1,math.floor(2*d/w+2e-14)+1)]
def inferred_w(theta,d,m):
    return float(path_difference(theta,d))/m
def inferred_d(theta,w,m):
    sin=math.sin(math.radians(theta))
    return m*w/(2*sin) if sin>0 else None
def powder_families(d,w):
    return [(i+1,d*r,glancing_angle(1,d*r,w)) for i,r in enumerate(RATIOS)]
def screen_ratio(det):
    """Flat detector normal to incident axis a>0; only forward rays hit it."""
    return math.tan(math.radians(det)) if 0<=det<90-1e-10 else None
def powder_profile(det,d,w):
    """Illustrative equal-height Gaussian markers of first-order family angles.
    Not a calculated material-dependent line profile or intensity distribution.
    """
    t=np.asarray(det,dtype=float); y=np.zeros_like(t)
    for i,di,th in powder_families(d,w):
        if th is not None:y+=np.exp(-.5*((t-2*th)/.7)**2)
    return y
def specs(mode):
    base=(("w","Wellenlänge",r"\lambda","pm",50,250,1,154),
          ("d","Netzebenenabstand",r"d","pm",80,400,1,200))
    if mode==0:return base+(("N","Netzebenen",r"N","",1,40,1,8),
        ("theta","Glanzwinkel",r"\theta","°",0,90,.1,22.643),
        ("m","Ordnung",r"m","",1,16,1,1))
    return base+(("det","Detektorwinkel",r"2\theta","°",0,180,.2,45.286),
                 ("family","Ebenenfamilie","","",1,3,1,1))
def defaults(mode):
    p={x[0]:x[-1] for x in specs(mode)}
    th=glancing_angle(1,p["d"],p["w"])
    if mode==0:p["theta"]=th
    else:p["det"]=2*th
    return p

class MathLabel:
    """Small vector-math label rasterized with MathText at the Tk device density."""
    def __init__(self,parent,formula):
        import tkinter as tk
        from PIL import Image,ImageTk
        from matplotlib.mathtext import math_to_image
        from io import BytesIO
        from matplotlib.font_manager import FontProperties
        dpi=max(90,float(parent.winfo_fpixels("1i")))
        b=BytesIO();math_to_image("$"+formula+"$",b,prop=FontProperties(size=10),dpi=dpi,format="png",color=INK)
        b.seek(0)
        self.img=ImageTk.PhotoImage(Image.open(b).convert("RGBA"),master=parent)
        self.label=tk.Label(parent,image=self.img,bg=LIGHT,bd=0,padx=0)
        self.label.pack(side="left",padx=3)
        self.label.image=self.img
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("12 – Bragg-Reflexion und Debye-Scherrer");root.geometry("1280x760");root.minsize(1000,650)
        root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        st=ttk.Style(root);st.theme_use("clam");st.configure("TFrame",background=LIGHT);st.configure("TLabel",background=LIGHT,foreground=INK)
        st.configure("TButton",padding=(4,3));st.configure("Primary.TButton",background=BLUE,foreground="white")
        st.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19)
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="12 – Bragg-Reflexion und Debye-Scherrer",bg=NAVY,fg="white",font=("DejaVu Sans",16,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Interferenzphänomene · Netzebenen und Beugungswinkel",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,width=270,padding=5);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(2,2,height_ratios=[1.17,1],wspace=.04,hspace=.04);self.ax=[self.fig.add_subplot(gs[i,j]) for i in range(2) for j in range(2)]
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:self.root.after_idle(self.sync_canvas_size),add="+")
        ttk.Label(self.left,text="Versuch",font=("DejaVu Sans",11,"bold")).pack(anchor="w")
        self.mode=0;self.mode_var=tk.StringVar(value=MODES[0]);self.mode_box=ttk.Combobox(self.left,state="readonly",values=MODES,textvariable=self.mode_var)
        self.mode_box.pack(fill="x",pady=(2,4));self.mode_box.bind("<<ComboboxSelected>>",self.change_mode)
        self.controls=ttk.Frame(self.left);self.controls.pack(fill="both",expand=True)
        self.p=defaults(0);self.scan=0.;self.running=False;self.speed=1.;self.last=time.monotonic();self.syncing=False;self.pending=None;self.message=""
        self.build_controls();self.draw()
        self.timer_id=root.after(90,self.timer);root.protocol("WM_DELETE_WINDOW",self.close)
    def sync_canvas_size(self):
        widget=self.canvas.get_tk_widget();w,h=widget.winfo_width(),widget.winfo_height()
        if w>30 and h>30 and (abs(self.fig.bbox.width-w)>1 or abs(self.fig.bbox.height-h)>1):
            self.fig.set_size_inches(w/self.fig.dpi,h/self.fig.dpi,forward=False);self.canvas.draw_idle()
    def close(self):
        self.running=False
        if self.pending:self.root.after_cancel(self.pending)
        self.root.after_cancel(self.timer_id);self.root.destroy()
    def change_mode(self,event=None):self.mode=MODES.index(self.mode_var.get());self.reset()
    def reset(self):
        self.running=False;self.p=defaults(self.mode);self.speed=1.;self.message="";self.scan=0.
        self.build_controls();self.request_draw()
    def angle_key(self):return "theta" if self.mode==0 else "det"
    def rewind(self):
        self.running=False;self.scan=0.;self.change_value(self.angle_key(),0.);self.play.configure(text="Start")
    def select_max(self):
        p=self.p
        if self.mode==0:
            if p["N"]==1:
                self.message="Kein Interferenzmaximum.";self.request_draw();return
            th=glancing_angle(p["m"],p["d"],p["w"]);value=th
        else:
            th=powder_families(p["d"],p["w"])[p["family"]-1][2];value=None if th is None else 2*th
        if value is None:self.message="Hier kein Winkel möglich.";self.request_draw();return
        self.change_value(self.angle_key(),value);self.message="Maximum eingestellt.";self.request_draw()
    def toggle(self):
        key=self.angle_key()
        if self.p[key]>=self.limits[key][1]:self.rewind()
        self.running=not self.running;self.last=time.monotonic();self.play.configure(text="Pause" if self.running else "Start")
    def build_controls(self):
        tk,ttk=self.tk,self.ttk
        for c in self.controls.winfo_children():c.destroy()
        self.fields={};self.values={};self.sliders={};self.entries={};self.limits={}
        ttk.Label(self.controls,text="Versuchsparameter",font=("DejaVu Sans",11,"bold")).pack(anchor="w")
        for spec in specs(self.mode):
            self.row(*spec[:-1],self.p[spec[0]])
            if spec[0]=="d":
                # Separate lattice schematic: distance measured orthogonally
                # between adjacent atomic planes, with fixed display scale.
                self.lattice=tk.Canvas(self.controls,height=68,background="white",highlightthickness=1,
                                       highlightbackground=GRID,bd=0)
                self.lattice.pack(fill="x",pady=(2,2))
                self.lattice.bind("<Configure>",lambda e:self.draw_lattice())
                self.draw_lattice()
        ttk.Label(self.controls,text="Winkelscan",font=("DejaVu Sans",11,"bold")).pack(anchor="w",pady=(5,0))
        self.row("speed","Wiedergabetempo","","×",.25,2,.25,self.speed)
        bar=ttk.Frame(self.controls);bar.pack(fill="x",pady=4)
        self.play=ttk.Button(bar,text="Start",command=self.toggle,style="Primary.TButton",width=5);self.play.pack(side="left",expand=True,fill="x")
        self.begin=ttk.Button(bar,text="Anfang",command=self.rewind,width=6);self.begin.pack(side="left",expand=True,fill="x",padx=3)
        self.reset_button=ttk.Button(bar,text="Startwerte",command=self.reset,width=9);self.reset_button.pack(side="left",expand=True,fill="x")
        self.max_button=ttk.Button(self.controls,text="Theoretisches Maximum einstellen",command=self.select_max);self.max_button.pack(fill="x")
        hint="Tempo 1: 15°/s. Winkel zur Ebene." if self.mode==0 else "3 illustrative Familien, 1. Ordnung. Winkelkarte."
        ttk.Label(self.controls,text=hint,wraplength=255,justify="left",font=("DejaVu Sans",9)).pack(fill="x",pady=(4,0))
        self.info=tk.StringVar();self.info_label=ttk.Label(self.controls,textvariable=self.info,wraplength=255,foreground=GREEN,font=("DejaVu Sans",9));self.info_label.pack(fill="x",pady=2)
    def draw_lattice(self):
        """Show the base lattice spacing d, independently of contributing N.

        All three horizontal plane spacings have the same fixed conversion
        from pm to canvas pixels, so changing d visibly changes the gap.
        The double arrow is strictly normal to the planes.
        """
        c=self.lattice;c.delete("all")
        W=max(c.winfo_width()-2,252);H=max(c.winfo_height()-2,68)
        x0=109.;x1=W-9.;mid=H/2
        gap=self.p["d"]*(H-14.)/800.
        rows=(mid-gap,mid,mid+gap)
        c.create_text(7,11,anchor="w",text="Netzebenen",fill=INK,font=("DejaVu Sans",8))
        c.create_text(7,31,anchor="w",text=fmt(self.p["d"],2)+" pm",fill=INK,font=("DejaVu Sans",10),tags=("d_value",))
        c.create_text(7,53,anchor="w",text="senkrecht",fill=BLUE,font=("DejaVu Sans",8))
        for y in rows:
            c.create_line(x0,y,x1,y,fill="#9eb1bf",width=1,tags=("plane",))
            for x in np.linspace(x0,x1,8):
                c.create_oval(x-2,y-2,x+2,y+2,fill="#6e8492",outline="",tags=("atom",))
        x=97.;a,b=rows[0],rows[1]
        # Extension lines join the arrow endpoints to their precise plane heights.
        for y in (a,b):c.create_line(x-1,y,x0,y,fill=BLUE,dash=(2,2),tags=("extension",))
        ah=max(1.,min(5.,gap*.35))
        c.create_line(x,a,x,b,fill=BLUE,width=1.5,arrow="both",arrowshape=(ah,ah+1.,max(1.5,ah*.6)),tags=("d_arrow",))
        c.create_text(x-9,(a+b)/2,text="d",fill=BLUE,font=("DejaVu Sans",10,"italic"),tags=("d_symbol",))
    def row(self,key,description,symbol,unit,lo,hi,step,current):
        tk,ttk=self.tk,self.ttk;self.limits[key]=(lo,hi,step)
        row=ttk.Frame(self.controls);row.pack(fill="x",pady=(1,0));label=ttk.Frame(row);label.pack(fill="x")
        ttk.Label(label,text=description).pack(side="left")
        if symbol:MathLabel(label,symbol)
        if unit:ttk.Label(label,text=" / "+unit).pack(side="left")
        bar=ttk.Frame(row);bar.pack(fill="x")
        v=tk.DoubleVar(value=current);sv=tk.StringVar(value=entry_fmt(current));self.values[key]=v;self.fields[key]=sv
        slider=ttk.Scale(bar,from_=lo,to=hi,variable=v,command=lambda val,k=key:self.from_slider(k,float(val)))
        slider.pack(side="left",expand=True,fill="x",padx=(0,5));self.sliders[key]=slider
        e=ttk.Entry(bar,textvariable=sv,width=10,justify="right");e.pack(side="right");self.entries[key]=e
        e.bind("<Return>",lambda ev,k=key:self.from_entry(k));e.bind("<FocusOut>",lambda ev,k=key:self.from_entry(k))
    def from_slider(self,k,v):
        if self.syncing:return
        lo,hi,step=self.limits[k];self.change_value(k,min(hi,max(lo,lo+round((v-lo)/step)*step)))
    def from_entry(self,k):
        if k not in self.fields:return
        if self.fields[k].get()==entry_fmt(self.values[k].get()):return
        try:v=float(self.fields[k].get().strip().replace(",","."));assert math.isfinite(v)
        except (ValueError,AssertionError):self.fields[k].set(entry_fmt(self.values[k].get()));self.message="Ungültige Eingabe.";self.request_draw();return
        lo,hi,_=self.limits[k];v=min(hi,max(lo,v))
        if k in ("N","m","family"):v=round(v)
        if abs(v-self.values[k].get())<1e-11:self.fields[k].set(entry_fmt(v));return
        self.change_value(k,v)
    def change_value(self,k,v,automatic=False):
        if k in ("N","m","family"):v=int(round(v))
        self.syncing=True;self.values[k].set(v);self.fields[k].set(entry_fmt(v));self.syncing=False
        if k=="speed":self.speed=v
        else:
            self.p[k]=v;self.message=""
            if k==self.angle_key():
                self.scan=v
                if not automatic:self.running=False;self.play.configure(text="Start")
            elif k in ("w","d","N"):self.scan=self.p[self.angle_key()]
        self.request_draw()
    def timer(self):
        now=time.monotonic()
        if self.running:
            key=self.angle_key();val=min(self.limits[key][1],self.p[key]+15*self.speed*(now-self.last));self.change_value(key,val,True)
            if val>=self.limits[key][1]:self.running=False;self.play.configure(text="Start")
        self.last=now;self.timer_id=self.root.after(90,self.timer)
    def request_draw(self):
        if self.pending is None:self.pending=self.root.after_idle(self.draw)
    def common(self,ax,xlabel=None,ylabel=None):
        ax.clear();ax.set_facecolor("white");ax.tick_params(colors=INK,labelsize=9)
        for sp in ax.spines.values():sp.set_color(GRID)
        ax.xaxis.set_major_formatter(FuncFormatter(tick));ax.yaxis.set_major_formatter(FuncFormatter(tick))
        ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(5))
        if xlabel:ax.set_xlabel(xlabel,color=INK)
        if ylabel:ax.set_ylabel(ylabel,color=INK)
        ax.grid(color=GRID,linewidth=.7,alpha=.8)
    def arrow(self,ax,a,b,c,lw=1.6):
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle="->",color=c,lw=lw,mutation_scale=12))
    def geometry(self,ax):
        p=self.p;theta=math.radians(p["theta"]);sn,cs=math.sin(theta),math.cos(theta);gap=.0045*p["d"]
        ax.clear();ax.set(xlim=(-3.8,3.8),ylim=(-2.8,3.2));ax.set_aspect("equal");ax.axis("off");ax.set_title("Reflexion an Netzebenen",loc="left",color=INK)
        for yy in (0,-gap):
            ax.plot([-3.4,3.4],[yy,yy],color="#9eb1bf",lw=1)
            ax.scatter(np.linspace(-3.3,3.3,13),np.full(13,yy),s=18,color="#92a5b5")
        ax.annotate("",xy=(-3.25,0),xytext=(-3.25,-gap),arrowprops={"arrowstyle":"<->","color":INK})
        ax.text(-3.52,-gap/2,r"$d$",ha="center",va="center",color=INK)
        if p["N"]==1:
            ax.lines[-1].set_alpha(.25);ax.collections[-1].set_alpha(.2)
        u=np.array([cs,-sn]);v=np.array([cs,sn]);b=np.array([0.,-gap]);origin=np.zeros(2)
        # Rays on the upper and lower planes. For the limiting normal incidence
        # the two rays overlap; a small lateral display separation is not used.
        for point,col in (((origin,BLUE),(b,GREEN)) if p["N"]>1 else ((origin,BLUE),)):
            self.arrow(ax,point-2.7*u,point,col);self.arrow(ax,point,point+2.7*v,col)
        A=b-gap*sn*u;C=b+gap*sn*v
        if p["N"]>1 and sn>1e-4:
            ax.plot([A[0],b[0],C[0]],[A[1],b[1],C[1]],color=GOLD,lw=3.4,zorder=5)
            ax.plot([0,A[0]],[0,A[1]],color=GRID,ls="--");ax.plot([0,C[0]],[0,C[1]],color=GRID,ls="--")
            ax.scatter([A[0],b[0],C[0]],[A[1],b[1],C[1]],color=GOLD,s=14,zorder=6)
            # A and C coincide at 90°; label the common point without overlap.
            if cs<.08:ax.text(0,.18,"A = C",ha="center",fontsize=8,color=GOLD)
            elif sn>.18:
                ax.text(A[0]-.12,A[1]+.13,"A",ha="right",fontsize=8,color=GOLD)
                ax.text(C[0]+.12,C[1]+.13,"C",fontsize=8,color=GOLD)
            ax.text(.05,-gap-.27,"B",fontsize=8,color=GOLD)
        arc=np.linspace(0,theta,51)
        ax.plot(.85*np.cos(arc),.85*np.sin(arc),color=RED,lw=1.5)
        ax.text(1.02*math.cos(theta/2),1.02*math.sin(theta/2)+.18,r"$\theta$",color=RED,fontsize=10)
        ax.text(-3.55,2.77,"Einfall",fontsize=9,color=BLUE)
        ax.text(3.55,2.77,"Ausfall",ha="right",fontsize=9,color=BLUE)
        ax.text(-3.5,-2.5,r"$\delta=AB+BC=2d\sin\theta$" if p["N"]>1 else "Eine Ebene: kein Gangunterschied",fontsize=9,color=INK)
        ax.text(0,2.77,"Zwei Ebenen gezeigt" if p["N"]>1 else "Eine Ebene wirksam",ha="center",fontsize=8,color=INK)
    def phasors(self,ax):
        p=self.p;N=p["N"];q=float(phase_cycles(p["theta"],p["d"],p["w"]))
        z=np.concatenate(([0j],np.cumsum(np.exp(2j*np.pi*np.remainder(q,1.)*np.arange(N))/N)))
        self.common(ax,r"$\mathrm{Re}(E)/(NE_0)$",r"$\mathrm{Im}(E)/(NE_0)$")
        ax.set_title("Zeigersumme – normiert",loc="left",color=INK);ax.set_aspect("equal")
        ax.plot(z.real,z.imag,color=BLUE,lw=1.5)
        for j in range(N):
            if N<=12 or j%max(1,N//8)==0:self.arrow(ax,(z[j].real,z[j].imag),(z[j+1].real,z[j+1].imag),BLUE,1.1)
        if abs(z[-1])>1e-9:self.arrow(ax,(0,0),(z[-1].real,z[-1].imag),RED,2.5)
        else:ax.scatter([0],[0],color=RED,s=30,zorder=4)
        ax.set_xlim(-1.05,1.05);ax.set_ylim(-1.05,1.05);ax.legend(handles=[matplotlib.lines.Line2D([0],[0],color=BLUE,label="Einzelzeiger"),matplotlib.lines.Line2D([0],[0],color=RED,label="Resultierende")],loc="upper left",fontsize=8,frameon=False)
    def bragg_plot(self,ax):
        p=self.p;theta=p["theta"];self.common(ax,r"$\theta\,/\,\mathrm{Grad}$",r"$I/I_{\max}$")
        ax.set_title("Winkelscan – Bragg-Reflexion",loc="left",color=INK);ax.set_xlim(0,90);ax.set_ylim(-.04,1.34)
        # Sufficiently fine grid for N<=40 and 2d/lambda<=16. Include exact peaks
        # and the cursor to avoid losing narrow maxima through discretization.
        # Full light preview is distinct from progressive blue scan.
        xx=np.linspace(0,90,12001);oo=orders(p["d"],p["w"]) if p["N"]>1 else []
        xx=np.unique(np.concatenate([xx,[t for m,t in oo if t is not None],[theta]]))
        yy=intensity(xx,p["d"],p["w"],p["N"])
        ax.plot(xx,yy,color="#c8d6df",lw=1,label="Vorschau")
        mask=xx<=self.scan+1e-12
        if np.any(mask):ax.plot(xx[mask],yy[mask],color=BLUE,lw=1.5,label="Scan")
        ax.scatter([theta],[float(intensity(theta,p["d"],p["w"],p["N"]))],color=RED,s=28,zorder=5,label="aktuell")
        if p["N"]>1:
            for m,t in oo:
                ax.axvline(t,color=GREEN,ls=":",lw=.8,alpha=.7)
            sel=glancing_angle(p["m"],p["d"],p["w"])
            if sel is not None:ax.axvline(sel,color=GOLD,ls="--",lw=1.2,label="gewählte Ordnung")
        ax.legend(loc="upper center",ncol=2,fontsize=8,frameon=False)
    def measurement(self,ax):
        p=self.p;theta=p["theta"];q=float(phase_cycles(theta,p["d"],p["w"]));I=float(intensity(theta,p["d"],p["w"],p["N"]))
        m=p["m"];th=glancing_angle(m,p["d"],p["w"]);dw=inferred_d(theta,p["w"],m);lw=inferred_w(theta,p["d"],m)
        def f(v):return mathnum(v)
        ax.clear();ax.axis("off");ax.set_title("Bragg-Bedingung und Messung",loc="left",color=INK)
        lines=[r"$2d\sin\theta=m\lambda$"+r"   $(m\geq 1)$",
               rf"$\delta/\lambda={f(q)}$"+"     "+rf"$I/I_{{\max}}={f(I)}$",
               rf"$2\theta={f(2*theta)}^\circ$"+" · Detektorwinkel",
               "Eine Ebene: keine Interferenz." if p["N"]==1 else (r"$m\lambda>2d$ – keine Lösung." if th is None else rf"$\theta_{{m}}={f(th)}^\circ$"+" · theoretisches Maximum"),
               rf"$\lambda_{{\mathrm{{mess}}}}=2d\sin\theta/m={f(lw)}\ \mathrm{{pm}}$" if theta>0 else r"$\lambda_{\mathrm{mess}}$ – kein positiver Messwert",
               rf"$d_{{\mathrm{{mess}}}}=m\lambda/(2\sin\theta)={f(dw)}\ \mathrm{{pm}}$" if dw is not None else r"$d_{\mathrm{mess}}$ – bei $\theta=0$ undefiniert",
               "Messformeln nur am Hauptmaximum\ngewählter positiver Ordnung anwenden."]
        for i,t in enumerate(lines):ax.text(.035,.95-i*.135,t,transform=ax.transAxes,va="top",fontsize=9.5 if i<6 else 9,color=INK)
        if p["N"]==1:
            # Values above are algebraic only; not a Bragg determination.
            ax.texts[4].set_text("Keine Wellenlängenmessung.");ax.texts[5].set_text("Keine Abstandsmessung.")
    def powder_cones(self,ax):
        p=self.p;ax.clear();ax.set(xlim=(-3.3,3.3),ylim=(-3.15,2.9));ax.set_aspect("equal");ax.axis("off");ax.set_title("Beugungskegel – Achsenschnitt",loc="left",color=INK)
        self.arrow(ax,(-3,0),(0,0),GOLD,2.0);ax.text(-2.95,.22,"Einfall",fontsize=9,color=GOLD)
        ax.add_patch(Circle((0,0),.13,color=INK));ax.text(.12,-.4,"Pulver",fontsize=8,color=INK)
        cols=(BLUE,RED,GREEN)
        for i,di,th in powder_families(p["d"],p["w"]):
            if th is None:continue
            angle=math.radians(2*th)
            for sign in (-1,1):
                self.arrow(ax,(0,0),(2.65*math.cos(angle),sign*2.65*math.sin(angle)),cols[i-1],1.7)
            if i==p["family"]:
                t=np.linspace(0,angle,81);ax.plot(.8*np.cos(t),.8*np.sin(t),color=cols[i-1],lw=1.3)
                ax.text(1.05*math.cos(angle/2),1.05*math.sin(angle/2)+.13,r"$2\theta$",color=cols[i-1],fontsize=10)
        det=math.radians(p["det"]);self.arrow(ax,(0,0),(2.9*math.cos(det),2.9*math.sin(det)),INK,1)
        ax.text(2.8,-2.95,"Kegelmantel um Einfallsachse",ha="right",fontsize=8,color=INK)
    def powder_map(self,ax):
        p=self.p;self.common(ax);ax.set_title("Winkelkarte – Detektor gold",loc="left",color=INK);ax.set_aspect("equal");ax.grid(False)
        ax.set_xlim(-185,185);ax.set_ylim(-185,185);ax.set_xticks([]);ax.set_yticks([])
        ax.add_patch(Circle((0,0),180,facecolor="#131b24",edgecolor=GRID,linewidth=1));ax.add_patch(Circle((0,0),90,facecolor="none",edgecolor="#aebbc4",linestyle="--",lw=.8))
        cols=("#78bfe9","#ef7778","#66d7a4")
        for i,di,t in powder_families(p["d"],p["w"]):
            if t is not None:ax.add_patch(Circle((0,0),2*t,facecolor="none",edgecolor=cols[i-1],lw=2.3 if i==p["family"] else 1.5))
        ax.add_patch(Circle((0,0),p["det"],facecolor="none",edgecolor="#e7d28a",linestyle=":",lw=1.5));ax.scatter([0],[0],s=12,color="white")
        ax.text(0,174,"180°",color="white",ha="center",va="top",fontsize=8);ax.text(0,91,"90°",color="white",ha="center",va="bottom",fontsize=8)
        ax.text(0,-195,r"Radius entspricht $2\theta$ (Winkel)",ha="center",fontsize=8,color=INK)
    def powder_plot(self,ax):
        p=self.p;self.common(ax,r"$2\theta\,/\,\mathrm{Grad}$","Relative Anzeige")
        ax.set_title("Pulver – schematische Linien",loc="left",color=INK);ax.set_xlim(0,180)
        peaks=[2*t for i,di,t in powder_families(p["d"],p["w"]) if t is not None]
        xx=np.unique(np.concatenate([np.linspace(0,180,3601),peaks,[p["det"]]]));yy=powder_profile(xx,p["d"],p["w"]);ax.set_ylim(-.04,max(1.25,1.25*float(np.max(yy))));ax.plot(xx,yy,color="#c8d6df",lw=1,label="Vorschau")
        mask=xx<=self.scan+1e-12
        if mask.any():ax.plot(xx[mask],yy[mask],color=BLUE,lw=1.5,label="Scan")
        ax.scatter([p["det"]],[float(powder_profile(p["det"],p["d"],p["w"]))],color=GOLD,s=28,zorder=5,label="aktuell")
        cols=(BLUE,RED,GREEN)
        for i,di,t in powder_families(p["d"],p["w"]):
            if t is not None:ax.axvline(2*t,color=cols[i-1],ls=":",lw=1)
        ax.legend(loc="upper right",fontsize=8,ncol=2,frameon=False)
    def powder_table(self,ax):
        p=self.p;ax.clear();ax.axis("off");ax.set_title("Ebenenfamilien – 1. Ordnung",loc="left",color=INK)
        ax.text(.03,.94,r"$d_1=d,\quad d_2=d/\sqrt{2},\quad d_3=d/\sqrt{3}$",transform=ax.transAxes,va="top",fontsize=10)
        xs=(.07,.35,.60,.84)
        labels=("Familie",r"$d_i$ / pm",r"$\theta_i$ / °",r"$2\theta_i$ / °")
        for x,label in zip(xs,labels):ax.text(x,.81,label,transform=ax.transAxes,ha="center",va="top",fontsize=9,color=INK)
        fam=powder_families(p["d"],p["w"])
        for j,(i,di,t) in enumerate(fam):
            row=(str(i),fmt(di,2),"—" if t is None else fmt(t,2),"—" if t is None else fmt(2*t,2))
            for x,val in zip(xs,row):
                ax.text(x,.68-j*.12,val,transform=ax.transAxes,ha="center",va="top",fontsize=9,color=(BLUE,RED,GREEN)[i-1],fontweight="bold" if i==p["family"] else "normal")
        est=inferred_d(p["det"]/2,p["w"],1)
        if all(t is None for i,di,t in fam):label="Keine Linie: keine Messung möglich."
        elif est is None:label="Kein positiver Messwinkel."
        else:label=rf"$d_{{\mathrm{{mess}}}}={mathnum(est)}\ \mathrm{{pm}}$"+" · aus Detektorwinkel"
        ax.text(.03,.31,label,transform=ax.transAxes,va="top",fontsize=10,color=INK)
        rr=screen_ratio(p["det"])
        line="Keine Vorwärtsprojektion bei diesem Winkel." if rr is None else rf"$R/a=\tan(2\theta)={mathnum(rr)}$"+" · ebener Schirm"
        ax.text(.03,.19,line,transform=ax.transAxes,va="top",fontsize=9,color=INK)
        ax.text(.03,.045,"Nur am Linienmaximum messen; keine Materialdaten.",transform=ax.transAxes,va="top",fontsize=8,color=INK)
    def draw(self):
        self.pending=None;self.sync_canvas_size();self.draw_lattice()
        if self.mode==0:self.geometry(self.ax[0]);self.phasors(self.ax[1]);self.bragg_plot(self.ax[2]);self.measurement(self.ax[3])
        else:self.powder_cones(self.ax[0]);self.powder_map(self.ax[1]);self.powder_plot(self.ax[2]);self.powder_table(self.ax[3])
        info="Normiertes Lehrmodell." if self.mode==0 else "Schematische Linienhöhen."
        self.info.set(self.message or info);self.canvas.draw_idle()

class ModelTests(unittest.TestCase):
    def test_orders(self):
        self.assertAlmostEqual(glancing_angle(1,200,200),30);self.assertEqual(glancing_angle(2,200,200),90);self.assertIsNone(glancing_angle(3,200,200))
    def test_zero(self):self.assertAlmostEqual(float(intensity(0,200,154,40)),1)
    def test_one(self):np.testing.assert_allclose(intensity(np.linspace(0,90,200),400,50,1),1)
    def test_bragg(self):
        for m,t in orders(400,50):self.assertAlmostEqual(float(intensity(t,400,50,40)),1,places=12)
    def test_minimum(self):self.assertAlmostEqual(float(intensity(math.degrees(math.asin(.125)),200,100,2)),0)
    def test_complex(self):
        x=np.linspace(0,90,1001);np.testing.assert_allclose(intensity(x,210,154,30),abs(amplitude(x,210,154,30))**2,atol=2e-14)
    def test_measurement(self):
        a=glancing_angle(2,200,154);self.assertAlmostEqual(inferred_w(a,200,2),154);self.assertAlmostEqual(inferred_d(a,154,2),200);self.assertIsNone(inferred_d(0,154,1))
    def test_powder(self):
        self.assertEqual(len(powder_families(200,154)),3);self.assertIsNone(powder_families(80,250)[0][2]);self.assertIsNone(screen_ratio(90));self.assertIsNone(screen_ratio(135));self.assertAlmostEqual(screen_ratio(45),1)
    def test_invalid(self):
        self.assertRaises(ValueError,intensity,1,100,154,0);self.assertRaises(ValueError,phase_cycles,1,100,0)
def main():
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2);return
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
