#!/usr/bin/env python3
"""03 – Interferenz am Einzel-, Doppel- und Mehrfachspalt.
Python 3, NumPy, Matplotlib, Tkinter, Pillow. Start: python mehrfachspalt.py.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math, sys, unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.patches import Arc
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
from tkinter import ttk, filedialog

@dataclass(frozen=True)
class Parameters:
    n:int=2
    b:float=.05 # mm
    g:float=.20 # mm, centre-to-centre
    a:float=2.0 # m
    wave:float=650.0 # nm in optical mode, mm in microwave mode
    lo:float=-60.
    hi:float=60.
    microwave:bool=False
    single:bool=False
    envelope:bool=False

DEFAULT=Parameters()
MICROWAVE=Parameters(n=2,b=10,g=80,a=1,wave=30,lo=-80,hi=80,microwave=True)
COMPARE=(2,3,4,5,10,20)
COLORS=(BLUE,RED,GREEN,PURPLE,"#98641e","#2e8292")
def wavelength_mm(p):return p.wave if p.microwave else p.wave*1e-6
def theta(p,x):
    return np.deg2rad(x) if p.microwave else np.arctan(np.asarray(x)/(p.a*1000))
def coordinate(p,angle):return np.rad2deg(angle) if p.microwave else p.a*1000*np.tan(angle)
def qvalue(p,x):return p.g*np.sin(theta(p,x))/wavelength_mm(p)
def factors(p,x,n=None):
    """I_N/I_N(0) and envelope, with a stable reduction modulo one."""
    n=p.n if n is None else n
    q=qvalue(p,x)
    d=q-np.rint(q)
    mult=(np.sinc(n*d)/np.sinc(d))**2
    z=(p.b/p.g)*q;env=np.sinc(z)**2
    mult=np.where((np.rint(n*d)!=0)&(abs(n*d-np.rint(n*d))<1e-11),0.,mult)
    env=np.where((np.rint(z)!=0)&(abs(z-np.rint(z))<1e-11),0.,env)
    return mult,env
def intensity(p,x,n=None):
    m,e=factors(p,x,n)
    return m*e if p.single else m
def samples(p,ns=None):
    """Uniform q mesh resolves narrow peaks; include q=k and all first zeros.
    q is monotonic on the valid coordinate interval.
    """
    ns=tuple(ns or (p.n,));lo,hi=qvalue(p,np.array([p.lo,p.hi]))
    n=max(ns);count=max(2001,int(np.ceil((hi-lo)*max(n,1)*32))+1)
    if count>300001:raise ValueError("Zu viele Streifen im Ausschnitt – bitte Schirmbereich verkleinern.")
    q=np.linspace(lo,hi,count)
    parts=[q]
    for m in ns:
        if m>1:
            k=np.arange(math.ceil(lo*m),math.floor(hi*m)+1)/m;parts.append(k)
    k=np.arange(math.ceil(lo),math.floor(hi)+1);parts.append(k)
    if p.single or p.envelope:
        r=p.b/p.g;parts.append(np.arange(math.ceil(lo*r),math.floor(hi*r)+1)/r)
    q=np.unique(np.clip(np.concatenate(parts),lo,hi))
    return coordinate(p,np.arcsin(np.clip(q*wavelength_mm(p)/p.g,-1,1)))
def orders(p):
    q0,q1=qvalue(p,np.array([p.lo,p.hi]))
    k=np.arange(math.ceil(q0),math.floor(q1)+1)
    return k,coordinate(p,np.arcsin(k*wavelength_mm(p)/p.g))
def missing(p,k):return (np.abs(k)>0)&(np.abs(k*p.b/p.g-np.rint(k*p.b/p.g))<1e-9)
def phasors(p,x,n=None):
    n=p.n if n is None else n
    phase=2*np.pi*(qvalue(p,x)-np.rint(qvalue(p,x)))
    return np.r_[0,np.cumsum(np.exp(1j*phase*np.arange(n))/n)]
def measured_lambda(p,x,k):
    return None if k==0 else p.g*np.sin(theta(p,x))/k
def fmt(x,d=3):
    return f"{x:.{d}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if d else str(round(x)).replace("-","−")
def sci_math(x):
    if x==0 or abs(x)>=.001:return fmt(x,3)
    exponent=math.floor(math.log10(abs(x)));return fmt(x/10**exponent,2)+r"\cdot10^{"+str(exponent)+"}"
def rgb(w):
    # Approximate visible tint, not calibrated vision.
    if w<440:return (min(1,(440-w)/60),0,1)
    if w<490:return (0,(w-440)/50,1)
    if w<510:return (0,1,(510-w)/20)
    if w<580:return ((w-510)/70,1,0)
    if w<645:return (1,(645-w)/65,0)
    return (1,0,0)
def validate(p,ns=None):
    if not all(math.isfinite(v) for v in (p.n,p.b,p.g,p.a,p.wave,p.lo,p.hi)):raise ValueError("Bitte endliche Zahlen eingeben.")
    if not (1<=p.n<=200 and p.n==int(p.n)):raise ValueError("Anzahl der Spalte: ganze Zahl 1–200.")
    if min(p.b,p.g,p.a,p.wave)<=0:raise ValueError("Alle geometrischen Größen und die Wellenlänge müssen positiv sein.")
    if not (1e-6<=p.b<=1e6 and 1e-6<=p.g<=1e6 and 1e-4<=p.a<=1e6 and 1<=p.wave<=1e6 and max(abs(p.lo),abs(p.hi))<=1e6):raise ValueError("Eingabe außerhalb des numerisch unterstützten Bereichs.")
    if p.b>p.g:raise ValueError("Spaltbreite darf nicht größer als Spaltabstand sein.")
    if p.lo>=p.hi:raise ValueError("Untergrenze muss kleiner als Obergrenze sein.")
    if p.microwave and not (-89<=p.lo<p.hi<=89):raise ValueError("Winkelbereich: −89° bis +89°.")
    samples(p,ns)
    return p

class App:
    def __init__(self,root):
        self.root=root;setup_math_typography(root);root.title("03 – Interferenz am Einzel-, Doppel- und Mehrfachspalt")
        root.geometry("1366x768");root.minsize(1000,645);root.configure(bg=BG)
        s=ttk.Style(root);s.theme_use("clam");s.configure(".",font=(UI_FONT,10),background=BG,foreground=INK);s.configure("TButton",padding=4);s.configure("TCheckbutton",padding=2);s.configure("TScale",background=BG)
        self.p=DEFAULT;self.x=0;self.k=1;self.in_update=False;self.fields={};self.scales={};self.vars={};self.compare_vars={};self.after_id=None
        top=ttk.Frame(root,padding=(12,8));top.pack(fill="x")
        ttk.Label(top,text="03 – Interferenz am Einzel-, Doppel- und Mehrfachspalt",font=(UI_FONT,16,"bold"),foreground=NAVY).pack(anchor="w")
        ttk.Label(top,text="Fernfeldmodell · kohärent einfallende Welle · Intensität bezogen auf das theoretische Hauptmaximum").pack(anchor="w")
        body=ttk.Frame(root,padding=(10,0,10,8));body.pack(fill="both",expand=True)
        sidebar=ttk.Frame(body,width=340);sidebar.pack(side="left",fill="y");sidebar.pack_propagate(False)
        sc=tk.Canvas(sidebar,background=BG,highlightthickness=0,width=310);sc.pack(side="left",fill="both",expand=True)
        bar=ttk.Scrollbar(sidebar,orient="vertical",command=sc.yview);bar.pack(side="right",fill="y");sc.configure(yscrollcommand=bar.set)
        pane=ttk.Frame(sc,padding=(4,4,5,4));wid=sc.create_window(0,0,window=pane,anchor="nw")
        pane.bind("<Configure>",lambda e:sc.configure(scrollregion=sc.bbox("all")));sc.bind("<Configure>",lambda e:sc.itemconfigure(wid,width=e.width))
        sc.bind("<MouseWheel>",lambda e:sc.yview_scroll(-int(e.delta/120),"units"))
        self.mode=tk.StringVar(value="Licht – Schirm")
        box=ttk.Combobox(pane,textvariable=self.mode,values=("Licht – Schirm","Mikrowellen – Kreisbogendetektor"),state="readonly",width=30);box.pack(fill="x",pady=3);box.bind("<<ComboboxSelected>>",self.change_mode);self.modebox=box
        self.compare=tk.BooleanVar(value=False);self.comparecheck=ttk.Checkbutton(pane,text="Spaltzahlen vergleichen",variable=self.compare,command=self.change_compare);self.comparecheck.pack(anchor="w")
        self.compframe=ttk.Frame(pane)
        for i,n in enumerate(COMPARE):
            v=tk.BooleanVar(value=n in (2,3,4));self.compare_vars[n]=v;ttk.Checkbutton(self.compframe,text=str(n),variable=v,command=self.render).grid(row=i//3,column=i%3,sticky="w")
        self.rows={}
        for key,label in (("n",r"Spaltzahl $N$"),("b",r"Breite $b$ in mm"),("g",r"Abstand $g$ in mm"),("a",r"Schirmabstand $a$ in m"),("wave",r"Wellenlänge $\lambda$ in nm"),("lo",r"Bereich von in mm"),("hi",r"Bereich bis in mm"),("x",r"Messposition $x$ in mm")):
            row=ttk.Frame(pane);row.pack(fill="x",pady=0);self.rows[key]=row
            labelw=MathLabel(row,text=label,size=9);labelw.grid(row=0,column=0,sticky="w")
            v=tk.StringVar();entry=ttk.Entry(row,textvariable=v,width=9);entry.grid(row=0,column=1,sticky="e",padx=3);row.columnconfigure(0,weight=1)
            slider=ttk.Scale(row,from_=0,to=1,command=lambda value,k=key:self.slide(k,value));slider.grid(row=1,column=0,columnspan=2,sticky="ew",pady=(0,1))
            self.fields[key]=entry;self.vars[key]=v;self.scales[key]=slider
            entry.bind("<Return>",lambda e,k=key:self.commit(k));entry.bind("<FocusOut>",lambda e,k=key:self.commit(k))
            setattr(self,"label_"+key,labelw)
        self.single=tk.BooleanVar();self.envelope=tk.BooleanVar()
        ttk.Checkbutton(pane,text="Einzelspalt berücksichtigen",variable=self.single,command=self.flags).pack(anchor="w")
        ttk.Checkbutton(pane,text="Einzelspalt-Hüllkurve anzeigen",variable=self.envelope,command=self.flags).pack(anchor="w")
        self.mark=tk.BooleanVar(value=True);ttk.Checkbutton(pane,text="Hauptmaxima / fehlende Ordnungen",variable=self.mark,command=self.render).pack(anchor="w")
        self.measure=tk.IntVar(value=1);mf=ttk.Frame(pane);mf.pack(fill="x",pady=3)
        MathLabel(mf,text=r"Messordnung $k$:",size=9).pack(side="left");self.order_entry=ttk.Spinbox(mf,from_=-1000,to=1000,textvariable=self.measure,width=4,command=self.render);self.order_entry.pack(side="left")
        self.order_entry.bind("<Return>",lambda e:self.render());ttk.Button(mf,text="Ordnung wählen",command=self.select_order).pack(side="right")
        actions=ttk.Frame(pane);actions.pack(fill="x",pady=4)
        ttk.Button(actions,text="Standardwerte",command=self.reset).pack(side="left",fill="x",expand=True,padx=(0,2))
        ttk.Button(actions,text="Diagramm speichern",command=self.save_figure).pack(side="right",fill="x",expand=True,padx=(2,0))
        self.status=tk.StringVar();ttk.Label(pane,textvariable=self.status,foreground=RED,wraplength=275).pack(fill="x")
        right=ttk.Frame(body,padding=(8,0,0,0));right.pack(side="left",fill="both",expand=True)
        self.info=tk.StringVar();MathLabel(right,textvariable=self.info,size=9,color=NAVY).pack(anchor="w",fill="x",pady=(1,3))
        self.fig=Figure(figsize=(9,6),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(3,2,width_ratios=[2.5,1.05],height_ratios=[3.7,.66,1.55],left=.11,right=.92,bottom=.10,top=.90,wspace=.30,hspace=.38)
        self.ax=self.fig.add_subplot(gs[0,0]);self.screen=self.fig.add_subplot(gs[1,0],sharex=self.ax);self.geo=self.fig.add_subplot(gs[2,0]);self.phase=self.fig.add_subplot(gs[:,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=right);self.canvas.get_tk_widget().pack(fill="both",expand=True);self.canvas.mpl_connect("button_press_event",self.pick)
        self.refresh_controls();self.render()
    def limits(self,key):
        p=self.p
        lo,hi={"n":(1,200),"b":(.005,100) if p.microwave else (.001,1),"g":(1,200) if p.microwave else (.005,2),"a":(.1,10),"wave":(10,100) if p.microwave else (380,780),"lo":(-89,88) if p.microwave else (-200,199),"hi":(-88,89) if p.microwave else (-199,200),"x":(p.lo,p.hi)}[key]
        v=self.x if key=="x" else getattr(p,key)
        return min(lo,v),max(hi,v)
    def refresh_controls(self):
        self.in_update=True
        for key in self.fields:
            lo,hi=self.limits(key);value=self.x if key=="x" else getattr(self.p,key)
            self.scales[key].configure(from_=lo,to=hi);self.scales[key].set(value)
            self.vars[key].set(fmt(value,0 if key=="n" else 4));self.fields[key].xview_moveto(0)
        for key in ("wave","lo","hi","x"):
            label={"wave":r"Wellenlänge $\lambda$","lo":"Bereich von","hi":"Bereich bis","x":r"Messposition $\alpha$" if self.p.microwave else r"Messposition $x$"}[key]
            unit=("mm" if self.p.microwave else "nm") if key=="wave" else ("°" if self.p.microwave else "mm")
            l=getattr(self,"label_"+key);l._math_text=label+" in "+unit;l._redraw_math()
        self.rows["n"].pack_forget() if self.p.microwave else self.rows["n"].pack(before=self.rows["b"],fill="x",pady=0)
        self.rows["a"].pack_forget() if self.p.microwave else self.rows["a"].pack(before=self.rows["wave"],fill="x",pady=0)
        self.comparecheck.configure(state="disabled" if self.p.microwave else "normal")
        for w in (self.fields["n"],self.scales["n"]):w.configure(state="disabled" if self.compare.get() else "normal")
        self.single.set(self.p.single);self.envelope.set(self.p.envelope);self.in_update=False
    def ns(self):return tuple(n for n,v in self.compare_vars.items() if v.get()) if self.compare.get() else (self.p.n,)
    def change_compare(self):
        if self.p.microwave:self.compare.set(False)
        if self.compare.get():self.compframe.pack(before=self.rows["n"],fill="x")
        else:self.compframe.pack_forget()
        self.refresh_controls();self.render()
    def change_mode(self,_=None):
        self.p=MICROWAVE if self.mode.get().startswith("Mikro") else DEFAULT;self.compare.set(False);self.compframe.pack_forget();self.x=0;self.measure.set(1);self.status.set("");self.refresh_controls();self.render()
    def reset(self):
        self.mode.set("Licht – Schirm");self.mark.set(True)
        for n,v in self.compare_vars.items():v.set(n in (2,3,4))
        self.change_mode()
    def save_figure(self):
        path=filedialog.asksaveasfilename(parent=self.root,title="Diagramm speichern",defaultextension=".png",filetypes=[("PNG-Bild","*.png"),("PDF-Dokument","*.pdf"),("SVG-Vektorgrafik","*.svg")])
        if path:
            try:self.fig.savefig(path,dpi=160);self.status.set("Diagramm gespeichert.")
            except (OSError,ValueError) as e:self.status.set("Speichern fehlgeschlagen: "+str(e))
    def flags(self):
        self.p=replace(self.p,single=self.single.get(),envelope=self.envelope.get());self.render()
    def commit(self,key):
        if self.in_update:return
        try:
            v=float(self.vars[key].get().replace("−","-").replace(",","."))
            current=self.x if key=="x" else getattr(self.p,key)
            if abs(v-current)<.000051:return
            self.set_value(key,v)
        except (ValueError,OverflowError) as e:
            self.status.set(str(e));self.refresh_controls()
    def slide(self,key,value):
        if self.in_update:return
        v=float(value);current=self.x if key=="x" else getattr(self.p,key)
        if abs(v-current)<1e-8:return
        digits={"n":0,"b":3,"g":3,"wave":1,"a":2,"lo":1,"hi":1,"x":2}[key];v=round(v,digits)
        try:self.set_value(key,v)
        except ValueError as e:self.status.set(str(e));self.refresh_controls()
    def set_value(self,key,value):
        if not math.isfinite(value):raise ValueError("Bitte endliche Zahl eingeben.")
        if key=="x":self.x=min(max(value,self.p.lo),self.p.hi)
        else:
            if key=="n" and value!=int(value):raise ValueError("Spaltzahl muss ganzzahlig sein.")
            candidate=replace(self.p,**{key:int(value) if key=="n" else value});validate(candidate,self.ns() if self.compare.get() else (candidate.n,));self.p=candidate;self.x=min(max(self.x,self.p.lo),self.p.hi)
        self.status.set("");self.refresh_controls();self.render()
    def select_order(self):
        try:
            k=int(self.measure.get());q=k*wavelength_mm(self.p)/self.p.g
            if abs(q)>=1:raise ValueError("Ordnung nicht im endlichen Winkel-/Schirmbereich.")
            x=float(coordinate(self.p,np.arcsin(q)))
            if not self.p.lo<=x<=self.p.hi:raise ValueError("Ordnung liegt außerhalb des sichtbaren Bereichs.")
            self.x=x;self.status.set("");self.refresh_controls();self.render()
        except (ValueError,tk.TclError) as e:self.status.set(str(e))
    def pick(self,e):
        if e.inaxes in (self.ax,self.screen) and e.xdata is not None:self.set_value("x",e.xdata)
    def render(self):
        p=self.p;ns=self.ns()
        if not ns:
            self.compare_vars[2].set(True);ns=self.ns();self.status.set("Mindestens eine Spaltzahl nötig: N = 2 bleibt ausgewählt.")
        try:xs=samples(p,ns)
        except ValueError as e:self.status.set(str(e));return
        n=ns[0] if self.compare.get() else p.n
        for ax in (self.ax,self.screen,self.geo,self.phase):ax.clear()
        ax=self.ax;ax.set_xlim(p.lo,p.hi);ax.set_ylim(-.02,1.13);ax.grid(color=GRID,linewidth=.7)
        ax.set_ylabel(r"$I/I(0)$");ax.set_title("Intensitätsverteilung",fontsize=11,color=NAVY)
        for j,m in enumerate(ns):ax.plot(xs,intensity(p,xs,m),color=COLORS[j%len(COLORS)],lw=1.5,label=rf"$N={m}$")
        if p.envelope:ax.plot(xs,factors(p,xs)[1],color=RED,ls="--",lw=1.5,label="Einzelspalt-Hüllkurve")
        if self.mark.get() and max(ns)>1:
            ks,xx=orders(p)
            if len(ks)<=41:
                bad=missing(p,ks)&p.single
                for k,pos,miss in zip(ks,xx,bad):
                    ax.axvline(pos,color=MUTED,alpha=.25,lw=.7)
                    ax.text(pos,1.075,("×" if miss else "")+str(k).replace("-","−"),fontsize=8,ha="center",va="top",color=RED if miss else MUTED)
        ax.axvline(self.x,color=PURPLE,lw=1.4);ax.scatter([self.x],[intensity(p,self.x,n)],s=22,color=PURPLE,zorder=5)
        ax.legend(loc="lower center",bbox_to_anchor=(.5,1.015),fontsize=8,ncol=min(4,len(ns)+int(p.envelope)));ax.set_title("");ax.tick_params(labelbottom=False)
        screen=self.screen
        # Exact same abscissa and axes left/right as curve. Display raster is
        # sampled at equal x pixels rather than uniform q; use max bin hold
        # so very narrow fringes cannot disappear merely due to pixel sampling.
        edges=np.linspace(p.lo,p.hi,1801);centres=(edges[:-1]+edges[1:])/2
        bright=np.asarray(intensity(p,centres,n));inds=np.clip(np.searchsorted(edges,xs,side="right")-1,0,1799);np.maximum.at(bright,inds,intensity(p,xs,n))
        tint=np.array((.8,.8,.8) if p.microwave or not 380<=p.wave<=780 else rgb(p.wave));col=np.sqrt(np.clip(bright,0,1))[:,None]*tint[None,:]
        screen.imshow(col[None,:,:],extent=(p.lo,p.hi,0,1),aspect="auto",origin="lower",interpolation="nearest")
        screen.axvline(self.x,color="white",lw=.8,ls="--");screen.set_yticks([]);screen.set_xlabel(r"Detektorwinkel $\alpha$ in °" if p.microwave else r"Ort $x$ auf dem Schirm in mm")
        screen.set_title(("Detektorausschlag" if p.microwave else "Schirmbild (schematisch)")+rf" · $N={n}$",fontsize=9)
        for a in (ax,screen):a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));a.xaxis.set_major_locator(MaxNLocator(7))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt(y,2)))
        self.draw_geometry(p)
        phase=self.phase;phase.set_title("Zeigeraddition",fontsize=10,color=NAVY);phase.set_aspect("equal",adjustable="box");phase.set_xlim(-1.12,1.12);phase.set_ylim(-1.17,1.17);phase.axhline(0,color=GRID);phase.axvline(0,color=GRID)
        z=phasors(p,self.x,n);phase.plot(z.real,z.imag,color=BLUE,lw=1.1,marker="." if n<=20 else None,ms=3)
        if n<=12:
            for a,b in zip(z[:-1],z[1:]):phase.annotate("",xy=(b.real,b.imag),xytext=(a.real,a.imag),arrowprops={"arrowstyle":"->","color":BLUE,"lw":1})
        en=float(factors(p,self.x,n)[1]);target=z[-1]*(float(np.sinc((p.b/p.g)*qvalue(p,self.x))) if p.single else 1);phase.annotate("",xy=(z[-1].real,z[-1].imag),xytext=(0,0),arrowprops={"arrowstyle":"->","color":GREEN,"lw":2.4})
        if p.single:phase.annotate("",xy=(target.real,target.imag),xytext=(0,0),arrowprops={"arrowstyle":"->","color":RED,"lw":2})
        phase.set_xticks([]);phase.set_yticks([])
        phase.text(.5,-.09,rf"$N={n}$ · $|\sum \vec{{E}}_i|/(NE_1)={fmt(abs(z[-1]),3)}$" + ("\nrot: mit Einzelspalt" if p.single else ""),transform=phase.transAxes,ha="center",va="top",fontsize=8)
        phase.text(.5,.02,"grün: Summe",transform=phase.transAxes,ha="center",va="bottom",fontsize=8,color=GREEN)
        a=float(theta(p,self.x));q=float(qvalue(p,self.x))
        try:k=int(self.measure.get())
        except (ValueError,tk.TclError):k=0
        lam=measured_lambda(p,self.x,k) if n>1 and not (p.single and missing(p,np.asarray(k))) else None;lamstr="—" if lam is None or lam<=0 else fmt(lam if p.microwave else lam*1e6,2)+(r"\,\mathrm{mm}" if p.microwave else r"\,\mathrm{nm}")
        small=(self.x/(1000*p.a)) if not p.microwave else a
        error=abs(small-math.sin(a))/abs(math.sin(a))*100 if a else 0
        D=((max(ns)-1)*p.g+(p.b if p.single else 0));F=D*D/(wavelength_mm(p)*1000*p.a)
        caveat=(" · ggf. Fernfeldlinse erforderlich" if not p.microwave and F>.1 else "")
        self.info.set(rf"$\alpha={fmt(math.degrees(a),2)}^\circ$   $\delta/\lambda={fmt(q,3)}$   $I/I(0)={sci_math(float(intensity(p,self.x,n)))}$   |   $\lambda_\mathrm{{Mess}}={lamstr}$ (Ordnung {k})"+"\n"+rf"$g\sin\alpha=k\lambda$   $x=a\tan\alpha$   Kleinwinkelabweichung: {fmt(error,2)} %"+"\n"+r"$\lambda_\mathrm{Mess}$ nur an sichtbarem Hauptmaximum. Fernfeld idealisiert."+caveat)
        self.canvas.draw_idle()
    def draw_geometry(self,p):
        ax=self.geo;ax.set_axis_off();ax.set_xlim(0,1);ax.set_ylim(0,1)
        a=float(theta(p,self.x));y=.5+.38*math.sin(a);origin=(.15,.5)
        ax.plot([.15,.15],[.12,.88],color=MUTED,lw=2)
        n=min(self.ns()[0] if self.compare.get() else p.n,7)
        for yy in np.linspace(.28,.72,n) if n>1 else [.5]:ax.plot([.15,.15],[yy-.025,yy+.025],color=WHITE,lw=4)
        ax.plot([.02,.15],[.5,.5],color=BLUE,lw=1.8);ax.annotate("",(.15,.5),(.04,.5),arrowprops={"arrowstyle":"->","color":BLUE})
        if p.microwave:
            tt=np.linspace(-math.pi/2,math.pi/2,100);xx=.15+.72*np.cos(tt);yy=.5+.39*np.sin(tt);ax.plot(xx,yy,color=MUTED,ls="--")
            endpoint=(.15+.72*math.cos(a),y);ax.scatter(*endpoint,color=PURPLE,s=22)
        else:
            ax.plot([.89,.89],[.06,.94],color=MUTED,lw=3);endpoint=(.89,y);ax.scatter(*endpoint,color=PURPLE,s=22)
            ax.text(.52,.24,r"$a$",ha="center",fontsize=9)
        ax.plot([origin[0],endpoint[0]],[origin[1],endpoint[1]],color=PURPLE,lw=1.5);ax.plot([.15,.89],[.5,.5],color=GRID,ls=":")
        ax.text(.19,.62,r"$\alpha$",fontsize=9,color=PURPLE);ax.text(.01,.83,"Spalte",fontsize=9);ax.text(.59,.94 if p.microwave else .77,"Kreisbogendetektor" if p.microwave else "Schirm",fontsize=9)
        ax.text(.02,.02,"Geometrie schematisch, nicht maßstäblich",fontsize=8,color=MUTED)
def main():
    root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
