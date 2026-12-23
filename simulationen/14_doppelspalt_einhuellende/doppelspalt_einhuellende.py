#!/usr/bin/env python3
"""14 – Doppelspalt: Einfluss des Einzelspalts. Standalone GUI and optional animation export."""
from __future__ import annotations
from dataclasses import dataclass, replace
import argparse,math,time
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"; PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
# Embedded in each standalone simulation. Tk's Unicode mathematical alphabet
# falls back to another font on Windows, so draw math labels with MathText.
import tkinter as _tk
import tkinter.ttk as _ttk
import tkinter.font as _tkfont
import matplotlib as _mpl
from matplotlib import font_manager as _font_manager
from matplotlib.mathtext import MathTextParser as _MathTextParser
from PIL import Image as _Image, ImageTk as _ImageTk, ImageColor as _ImageColor
from functools import lru_cache as _lru_cache
import numpy as _np

UI_FONT = "DejaVu Sans"
_math_parser = _MathTextParser("agg")

def setup_math_typography(root):
    """Select a sans font available to both Tk and Matplotlib."""
    global UI_FONT
    available = {x.casefold():x for x in _tkfont.families(root)}
    for preferred in ("Arial","DejaVu Sans","Liberation Sans"):
        if preferred.casefold() not in available: continue
        try:
            _font_manager.findfont(_font_manager.FontProperties(family=[preferred]),fallback_to_default=False)
        except ValueError: continue
        UI_FONT = preferred
        break
    _mpl.rcParams.update({"font.family":"sans-serif","font.sans-serif":[UI_FONT,"DejaVu Sans"],
        "mathtext.fontset":"custom","mathtext.rm":UI_FONT,
        "mathtext.it":UI_FONT+":italic","mathtext.bf":UI_FONT+":bold",
        "mathtext.sf":UI_FONT,"mathtext.cal":UI_FONT+":italic",
        "mathtext.tt":UI_FONT,"mathtext.fallback":"stixsans","mathtext.default":"it"})
    _math_rgba.cache_clear()
    return UI_FONT

@_lru_cache(maxsize=256)
def _math_rgba(line, size, dpi, color, family):
    prop=_font_manager.FontProperties(family=[family],size=size,weight="normal")
    parsed=_math_parser.parse(line,dpi=dpi,prop=prop)
    alpha=_np.asarray(parsed.image,dtype=_np.uint8)
    rgba=_np.empty((alpha.shape[0],alpha.shape[1],4),dtype=_np.uint8)
    rgba[:,:,:3]=_ImageColor.getrgb(color)[:3];rgba[:,:,3]=alpha
    return _Image.fromarray(rgba,"RGBA")

def math_photo(master, text, size=10, color="#253946"):
    """Rendered, transparent mixed math/text; multiline values align left."""
    dpi=round(float(master.winfo_fpixels("1i")))
    content=str(text).splitlines() or [" "]
    imgs=[_math_rgba(line or " ",float(size),dpi,color,UI_FONT) for line in content]
    # Stable label height, enough space for descenders and subscripts.
    heights=[max(round(size*dpi/72*1.18),im.height+2) for im in imgs]
    canvas=_Image.new("RGBA",(max(im.width for im in imgs)+3,sum(heights)))
    y=0
    for im,h in zip(imgs,heights):
        canvas.alpha_composite(im,(1,y+(h-im.height)//2));y+=h
    return _ImageTk.PhotoImage(canvas,master=master)

class MathLabel(_ttk.Label):
    """MathText label with an optional StringVar; native Tk controls stay native."""
    def __init__(self,master,text="",textvariable=None,size=10,color="#253946",**kw):
        self._math_var=textvariable;self._math_text=text;self._math_size=size;self._math_color=color;self._math_last=None
        kw.pop("font",None);kw.pop("foreground",None)
        super().__init__(master,**kw)
        self._math_trace=None
        if textvariable is not None:self._math_trace=textvariable.trace_add("write",self._redraw_math)
        self._redraw_math()
        self.bind("<Destroy>",self._remove_math_trace,add="+")
    def _redraw_math(self,*_):
        new=str(self._math_var.get() if self._math_var is not None else self._math_text)
        if new==self._math_last:return
        self._math_last=new
        self._math_image=math_photo(self,new,self._math_size,self._math_color)
        self.configure(image=self._math_image)
    def _remove_math_trace(self,event):
        if event.widget is self and self._math_trace is not None:
            try:self._math_var.trace_remove("write",self._math_trace)
            except _tk.TclError:pass
            self._math_trace=None



import tkinter as tk
from tkinter import ttk
from matplotlib.animation import FuncAnimation,PillowWriter,FFMpegWriter
@dataclass(frozen=True)
class Parameters:
    b:float=10. # micrometres
    g:float=100. # micrometres, centres
    a:float=1. # m
    wave:float=550. # nm
    xmax:float=6. # cm
DEFAULT=Parameters()
DISTANCE=Parameters(b=20,g=40)
MODES=("Spaltbreite","Spaltabstand")
CURVES=("Spalt 1","Spalt 2","Inkohärente Summe","Einhüllende","Gesamtbild","Minima / Ordnungen")
COLORS=(RED,BLUE,PURPLE,"#d98220",INK)
def fmt(x,d=2):return (f"{x:.{d}f}".rstrip("0").rstrip(".") if d else str(round(x))).replace(".",",").replace("-","−")
def lam(p):return p.wave*.001
def sine(p,x):return np.asarray(x)/np.hypot(x,p.a*100)
def position(p,s):return p.a*100*np.asarray(s)/np.sqrt(1-np.asarray(s)**2)
def fields(p,x):
    s=sine(p,x);amp=.5*np.sinc(p.b*s/lam(p));phase=np.pi*p.g*s/lam(p)
    return amp*np.exp(1j*phase),amp*np.exp(-1j*phase)
def intensities(p,x):
    s=sine(p,x);z=p.b*s/lam(p);q=p.g*s/lam(p)
    env=np.sinc(z)**2
    env=np.where((np.rint(z)!=0)&(abs(z-np.rint(z))<1e-12),0.,env)
    factor=np.cos(np.pi*(q-np.rint(q)))**2
    factor=np.where(abs(abs(q-np.rint(q))-.5)<1e-12,0.,factor)
    return env/4,env/4,env/2,env,env*factor
def orders(p):
    # Positive nominal interference-order locations in visible field.
    smax=float(sine(p,p.xmax));qmax=smax*p.g/lam(p)
    k=np.arange(1,math.floor(qmax+1e-12)+1,dtype=int)
    s=k*lam(p)/p.g
    valid=(s<1)&(s<=smax+1e-14)
    k=k[valid];s=s[valid];z=k*p.b/p.g
    exact=(np.rint(z)!=0)&(abs(z-np.rint(z))<1e-10)
    weak=(np.sinc(z)**2<.002)&~exact
    return k,position(p,s),exact,weak
def minima(p):
    smax=float(sine(p,p.xmax));n=np.arange(1,math.floor(smax*p.b/lam(p)+1e-12)+1,dtype=int)
    s=n*lam(p)/p.b
    return position(p,s[(s<1)&(s<=smax+1e-14)])
def principal_count(p):
    # Strictly inside the single-slit central lobe, and inclusive screen endpoints.
    k,_,_,_=orders(p)
    return 1+2*int(np.sum(k< p.g/p.b-1e-10))
def samples(p):
    # Uniform phase coordinate, exact interference maxima, minima and envelope zeros.
    qmax=float(sine(p,p.xmax))*p.g/lam(p)
    n=max(4001,math.ceil(2*qmax*48)+1)
    if n>100001:raise ValueError("Zu viele Streifen: Schirmausschnitt verkleinern.")
    q=np.linspace(-qmax,qmax,n);o=np.arange(math.ceil(-2*qmax),math.floor(2*qmax)+1)/2.
    r=p.b/p.g;z=np.arange(math.ceil(-qmax*r),math.floor(qmax*r)+1)/r
    q=np.unique(np.clip(np.r_[q,o,z],-qmax,qmax));return position(p,q*lam(p)/p.g)
def validate(p):
    lim={"b":(5,80),"g":(20,240),"a":(.2,5),"wave":(380,780),"xmax":(1,20)}
    for k,(lo,hi) in lim.items():
        v=getattr(p,k)
        if not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Wert außerhalb des vorgesehenen Bereichs.")
    if p.b>p.g:raise ValueError("Spaltbreite darf nicht größer als Spaltabstand sein.")
    samples(p);return p
def sweep_range(p,mode):
    if mode==MODES[0]:return 10.,min(40.,p.g)
    return max(40.,p.b),160.
def sweep_value(p,mode,phase):
    lo,hi=sweep_range(p,mode);v=lo+(hi-lo)*(.5-.5*math.cos(2*math.pi*phase))
    return replace(p,**({"b":v} if mode==MODES[0] else {"g":v}))
def phase_for_value(p,mode):
    lo,hi=sweep_range(p,mode);v=p.b if mode==MODES[0] else p.g
    if hi==lo:return 0.
    return math.acos(1-2*min(1,max(0,(v-lo)/(hi-lo))))/(2*math.pi)
def rgb(nm):
    if nm<440:return ((440-nm)/60,0,1)
    if nm<490:return (0,(nm-440)/50,1)
    if nm<510:return (0,1,(510-nm)/20)
    if nm<580:return ((nm-510)/70,1,0)
    if nm<645:return (1,(645-nm)/65,0)
    return (1,0,0)
def summary(p):
    k,_,ex,we=orders(p)
    exact="keine" if not np.any(ex) else ", ".join("±"+str(v) for v in k[ex][:4])
    weak="keine" if not np.any(we) else ", ".join("±"+str(v) for v in k[we][:4])
    if np.sum(ex)>4:exact+=f" … ({int(np.sum(ex))} Paare)"
    if np.sum(we)>4:weak+=f" … ({int(np.sum(we))} Paare)"
    first=lam(p)/p.b;step=lam(p)/p.g
    central=fmt(2*float(position(p,first)))+" cm" if first<1 else "kein Minimum"
    spacing=fmt(float(position(p,step)))+" cm" if step<1 else "keine erste Ordnung"
    return central,spacing,principal_count(p),exact,weak
class Graph:
    def __init__(self,fig):
        self.fig=fig
        gs=fig.add_gridspec(3,1,height_ratios=[1.0,3.8,.7],left=.095,right=.94,top=.93,bottom=.14,hspace=.48)
        self.ap=fig.add_subplot(gs[0]);self.ax=fig.add_subplot(gs[1]);self.screen=fig.add_subplot(gs[2],sharex=self.ax)
        self.ap.set_facecolor("#3b4b55")
        self.ap.set_xlim(-160,160);self.ap.set_ylim(-1,1);self.ap.set_yticks([])
        self.ap.set_title("Blende (maßstäbliche Aufsicht)",fontsize=10,color=NAVY)
        self.ap.set_xlabel(r"Position in der Blendenebene in $\mathrm{\mu m}$",fontsize=9)
        self.slits=[Rectangle((0,-1),1,2,color=WHITE) for _ in range(2)]
        for patch in self.slits:self.ap.add_patch(patch)
        self.ap_text=self.ap.text(.98,.10,"",transform=self.ap.transAxes,ha="right",va="bottom",fontsize=9,color="#f7cf70")
        self.ax.set_ylim(-.02,1.35);self.ax.set_yticks(np.arange(6)/5);self.ax.set_ylabel(r"$I/I_0$ ($I_0$: beide offen, $x=0$)",fontsize=10)
        
        self.ax.grid(color=GRID,linewidth=.7);self.ax.axvline(0,color=MUTED,lw=.8,alpha=.6)
        self.lines=[]
        for i,(name,col,ls) in enumerate(zip(CURVES,COLORS,("--",":","-.","-","-"))):
            line,=self.ax.plot([],[],color=col,ls=ls,lw=2.2 if i in (0,3) else 1.5,alpha=1,label=name);self.lines.append(line)
        self.fill=self.ax.fill_between([-1,1],0,0,color=INK,alpha=.09)
        self.marks=[]
        self.screen.set_yticks([]);self.screen.set_title("Schirmbild (schematisch)",fontsize=10,color=NAVY)
        self.screen.set_xlabel(r"Ort $x$ auf dem Schirm in cm")
        self.ax.tick_params(labelbottom=False)
        self.image=self.screen.imshow(np.zeros((1,1800,3)),extent=(-6,6,0,1),aspect="auto",interpolation="nearest")
        for a in (self.ap,self.ax,self.screen):
            a.xaxis.set_major_locator(MaxNLocator(7));a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,1)))
        self.ax.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt(y,2)))
        self.last_vis=None
    def render(self,p,vis):
        for patch,c in zip(self.slits,(-p.g/2,p.g/2)):
            patch.set_x(c-p.b/2);patch.set_width(p.b)
        self.ap.set_title(rf"Blende (maßstäblich)   $b={fmt(p.b,1)}\,\mathrm{{\mu m}}$   $g={fmt(p.g,1)}\,\mathrm{{\mu m}}$",fontsize=10,color=NAVY)
        x=samples(p);I=intensities(p,x);self.ax.set_xlim(-p.xmax,p.xmax)
        for i,line in enumerate(self.lines):
            line.set_data(x,I[i]);line.set_visible(vis[i])
        self.fill.set_verts([np.column_stack((np.r_[x,x[-1],x[0]],np.r_[I[-1],0,0]))]);self.fill.set_visible(vis[4])
        if self.last_vis!=tuple(vis):
            leg=self.ax.get_legend()
            if leg:leg.remove()
            hs=[l for l in self.lines if l.get_visible()]
            if vis[-1]:hs.append(Line2D([],[],color="#d98220",ls="-.",lw=.85,label="Einzelspaltminima"))
            if hs:self.ax.legend(handles=hs,loc="upper center",bbox_to_anchor=(.5,.995),ncol=min(3,len(hs)),fontsize=8,framealpha=.95)
            self.last_vis=tuple(vis)
        for obj in self.marks:obj.remove()
        self.marks=[]
        if vis[-1]:
            mm=minima(p);ks,xx,ex,we=orders(p)
            if len(mm)<=20:
                for t in mm:
                    for side in (-1,1):self.marks.append(self.ax.axvline(side*t,color="#d98220",alpha=.7,lw=.85,ls="-."))
            if len(ks)<=28:
                for k,v,missing,weak in zip(ks,xx,ex,we):
                    if missing or weak:
                        for side in (-1,1):
                            pos=side*v;self.marks.append(self.ax.scatter([pos],[.04],marker="x" if missing else "o",s=27,facecolors="none" if weak else None,color=RED if missing else PURPLE,zorder=5))
                            self.marks.append(self.ax.text(pos,.065,fmt(side*k,0),ha="center",va="bottom",fontsize=8,color=RED if missing else PURPLE))
        # raster and profile have precisely the same x transform; actual x centers are uniform.
        edges=np.linspace(-p.xmax,p.xmax,1801);centres=(edges[:-1]+edges[1:])/2
        bright=intensities(p,centres)[-1];idx=np.clip(np.searchsorted(edges,x,side="right")-1,0,1799);np.maximum.at(bright,idx,I[-1])
        raster=np.sqrt(np.clip(bright,0,1))[:,None]*np.clip(rgb(p.wave),0,1)[None,:]
        self.image.set_data(raster[None,:,:]);self.image.set_extent((-p.xmax,p.xmax,0,1))
        self.screen.set_xlim(-p.xmax,p.xmax)
        return I

class App:
    def __init__(self,root,mode=MODES[0]):
        self.root=root;setup_math_typography(root);root.title("14 – Doppelspalt: Einfluss des Einzelspalts")
        root.geometry("1366x768");root.minsize(1000,645);root.configure(bg=BG)
        s=ttk.Style(root);s.theme_use("clam");s.configure(".",font=(UI_FONT,10),background=BG,foreground=INK);s.configure("TButton",padding=4)
        self.p=DEFAULT if mode==MODES[0] else DISTANCE;self.phase=0.;self.running=False;self.guard=True;self.last=time.monotonic();self.fields={};self.vars={};self.scales={}
        top=ttk.Frame(root,padding=(12,8));top.pack(fill="x")
        ttk.Label(top,text="14 – Doppelspalt: Einfluss des Einzelspalts",font=(UI_FONT,16,"bold"),foreground=NAVY).pack(anchor="w")
        ttk.Label(top,text="Zwei deckungsgleiche Einzelspaltbilder im idealisierten Fernfeld · veränderliche Spaltbreite und veränderlicher Spaltabstand").pack(anchor="w")
        body=ttk.Frame(root,padding=(10,0,10,8));body.pack(fill="both",expand=True)
        sidebar=ttk.Frame(body,width=310);sidebar.pack(side="left",fill="y");sidebar.pack_propagate(False)
        sc=tk.Canvas(sidebar,background=BG,highlightthickness=0);sc.pack(side="left",fill="both",expand=True);bar=ttk.Scrollbar(sidebar,orient="vertical",command=sc.yview);bar.pack(side="right",fill="y");sc.configure(yscrollcommand=bar.set)
        pane=ttk.Frame(sc,padding=(4,4,4,4));wid=sc.create_window(0,0,window=pane,anchor="nw")
        pane.bind("<Configure>",lambda e:sc.configure(scrollregion=sc.bbox("all")));sc.bind("<Configure>",lambda e:sc.itemconfigure(wid,width=e.width))
        self.mode=tk.StringVar(value=mode);self.modebox=ttk.Combobox(pane,textvariable=self.mode,values=MODES,state="readonly");self.modebox.pack(fill="x",pady=2);self.modebox.bind("<<ComboboxSelected>>",self.change_mode)
        self.playbtn=ttk.Button(pane,text="Start",command=self.toggle);self.playbtn.pack(fill="x",pady=2)
        self.speed=1.
        for key,label,lo,hi in (("b",r"Spaltbreite $b$ in µm",5,80),("g",r"Spaltabstand $g$ in µm",20,240),("a",r"Schirmabstand $a$ in m",.2,5),("wave",r"Wellenlänge $\lambda$ in nm",380,780),("xmax",r"Schirmbereich $\pm x_\mathrm{max}$ in cm",1,20),("speed","Tempo",.25,3)):
            row=ttk.Frame(pane);row.pack(fill="x")
            MathLabel(row,text=label,size=9).grid(row=0,column=0,sticky="w")
            v=tk.StringVar();entry=ttk.Entry(row,textvariable=v,width=8);entry.grid(row=0,column=1,sticky="e",padx=2);row.columnconfigure(0,weight=1)
            slider=ttk.Scale(row,from_=lo,to=hi,command=lambda value,k=key:self.slide(k,value));slider.grid(row=1,column=0,columnspan=2,sticky="ew",pady=(0,1))
            self.fields[key]=entry;self.vars[key]=v;self.scales[key]=slider
            entry.bind("<Return>",lambda e,k=key:self.commit(k));entry.bind("<FocusOut>",lambda e,k=key:self.commit(k))
        ttk.Label(pane,text="Darstellung",foreground=NAVY,font=(UI_FONT,10,"bold")).pack(anchor="w",pady=(4,1))
        self.visibility=[]
        for label in CURVES:
            v=tk.BooleanVar(value=True);self.visibility.append(v);ttk.Checkbutton(pane,text=label,variable=v,command=self.draw).pack(anchor="w")
        self.resetbtn=ttk.Button(pane,text="Standardwerte",command=self.reset);self.resetbtn.pack(fill="x",pady=3)
        self.status=tk.StringVar();ttk.Label(pane,textvariable=self.status,foreground=RED,wraplength=275).pack(fill="x")
        right=ttk.Frame(body,padding=(6,0,0,0));right.pack(side="left",fill="both",expand=True)
        self.info=tk.StringVar();MathLabel(right,textvariable=self.info,size=8.5,color=NAVY).pack(anchor="w",fill="x",pady=2)
        self.fig=Figure(figsize=(9,6),dpi=100,facecolor=WHITE);self.graph=Graph(self.fig);self.canvas=FigureCanvasTkAgg(self.fig,master=right);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.guard=False;self.sync();self.draw();self.root.after(70,self.tick)
    def sync(self):
        self.guard=True
        for key in self.fields:
            v=self.speed if key=="speed" else getattr(self.p,key);self.vars[key].set(fmt(v,3));self.fields[key].xview_moveto(0);self.scales[key].set(v)
        self.guard=False
    def set_running(self,v):
        self.running=v;self.playbtn.configure(text="Pause" if v else "Start");self.last=time.monotonic()
    def toggle(self):
        if self.running:self.set_running(False)
        else:
            expected=sweep_value(self.p,self.mode.get(),self.phase)
            if abs(expected.b-self.p.b)+abs(expected.g-self.p.g)>.001:self.phase=phase_for_value(self.p,self.mode.get())
            self.set_running(True)
    def change_mode(self,event=None):
        self.set_running(False);target=DEFAULT if self.mode.get()==MODES[0] else DISTANCE
        self.p=replace(self.p,b=target.b,g=target.g);self.phase=0.;self.status.set("");self.sync();self.draw()
    def reset(self):
        self.set_running(False);self.p=DEFAULT;self.mode.set(MODES[0]);self.speed=1.;self.phase=0
        for v in self.visibility:v.set(True)
        self.status.set("");self.sync();self.draw()
    def commit(self,key):
        if self.guard:return
        try:
            v=float(self.vars[key].get().replace(",",".").replace("−","-"));old=self.speed if key=="speed" else getattr(self.p,key)
            if abs(v-old)<.00051:return
            self.set_value(key,v)
        except ValueError as e:self.status.set(str(e));self.sync()
    def slide(self,key,value):
        if self.guard:return
        v=float(value);old=self.speed if key=="speed" else getattr(self.p,key)
        if abs(v-old)<1e-8:return
        try:self.set_value(key,round(v,2))
        except ValueError as e:self.status.set(str(e));self.sync()
    def set_value(self,key,v):
        if key=="speed":
            if not math.isfinite(v) or not .25<=v<=3:raise ValueError("Tempo: 0,25 bis 3.")
            self.speed=v
        else:
            candidate=replace(self.p,**{key:v});validate(candidate)
            self.set_running(False);self.p=candidate;self.phase=phase_for_value(self.p,self.mode.get())
        self.status.set("");self.sync();self.draw()
    def tick(self):
        now=time.monotonic();dt=min(.4,now-self.last);self.last=now
        if self.running:
            self.phase=(self.phase+dt*self.speed/6.4)%1.;self.p=sweep_value(self.p,self.mode.get(),self.phase);self.sync();self.draw(True)
        self.root.after(60,self.tick)
    def draw(self,immediate=False):
        p=self.p;self.graph.render(p,[v.get() for v in self.visibility]);central,spacing,count,exact,weak=summary(p)
        self.info.set(rf"$g/b={fmt(p.g/p.b,2)}$   |   Breite: {central}   |   1. Ordnung: {spacing}   |   Hauptmaximum: {count} Ordnungen"+"\n"+f"Fehlend (×): {exact}   |   Stark abgeschwächt (○): {weak}"+"\n"+r"$I_1=I_2=I_\mathrm{env}/4$; inkohärent: $I_\mathrm{env}/2$; kohärente Hülle: $I_\mathrm{env}$. Einzelspaltmaxima: $x=0$.")
        self.canvas.draw() if immediate else self.canvas.draw_idle()

def export_animation(path,mode):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    fig=Figure(figsize=(11,7.5),dpi=100,facecolor=WHITE);FigureCanvasAgg(fig)
    graph=Graph(fig);p=DEFAULT if mode==MODES[0] else DISTANCE
    graph.ap.get_subplotspec().get_gridspec().update(top=.87);note=fig.text(.1,.985,"",ha="left",va="top",fontsize=9)
    def update(i):
        current=sweep_value(p,mode,i/160.);graph.render(current,[True]*6);central,spacing,count,exact,weak=summary(current)
        note.set_text("Doppelspalt – Einhüllende und fehlende Ordnungen\n"+f"Breite Hauptmaximum: {central} | Abstand zur 1. Ordnung: {spacing} | sichtbar: {count}\nFehlend: {exact} | stark abgeschwächt: {weak}");return graph.lines
    ani=FuncAnimation(fig,update,frames=160,interval=40,blit=False)
    writer=PillowWriter(fps=25) if path.lower().endswith(".gif") else FFMpegWriter(fps=25)
    ani.save(path,writer=writer,dpi=100)
def main():
    parser=argparse.ArgumentParser(description="Doppelspalt mit Einzelspalt-Einhüllender")
    parser.add_argument("--animiere",choices=("breite","abstand"),default="breite");parser.add_argument("--save",metavar="DATEI")
    args=parser.parse_args();mode=MODES[0] if args.animiere=="breite" else MODES[1]
    if args.save:
        if not args.save.lower().endswith((".gif",".mp4")):parser.error("--save benötigt .gif oder .mp4")
        export_animation(args.save,mode);return
    root=tk.Tk();App(root,mode);root.mainloop()
if __name__=="__main__":main()
