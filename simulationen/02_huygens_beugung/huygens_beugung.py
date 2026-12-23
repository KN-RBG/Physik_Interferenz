#!/usr/bin/env python3
"""IF02 – Huygenssches Prinzip und Beugung. Idealisierte skalare 2D-Wellenwanne."""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import time
import sys
import unittest
def startup_error(message):
    print(message,file=sys.stderr)
    try:
        import tkinter as _tk_error
        from tkinter import messagebox
        q=_tk_error.Tk();q.withdraw();messagebox.showerror("IF02 – Startfehler",message,parent=q);q.destroy()
    except Exception:pass
try:
    import tkinter as tk
    from tkinter import ttk
    import numpy as np
    from matplotlib.figure import Figure
    from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon, Arc
    from matplotlib.ticker import FuncFormatter, MaxNLocator
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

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
except ImportError as exc:
    startup_error("Python-Bibliothek fehlt: "+str(exc)+"\nBitte NumPy, Matplotlib, Pillow und Tkinter installieren. SciPy wird nicht benötigt.")
    raise SystemExit(1)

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
    lineheight=max(round(size*dpi/72*1.35),max(im.height+3 for im in imgs))
    canvas=_Image.new("RGBA",(max(im.width for im in imgs)+3,lineheight*len(imgs)))
    for i,im in enumerate(imgs):canvas.alpha_composite(im,(1,i*lineheight+(lineheight-im.height)//2))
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



from matplotlib.colors import LinearSegmentedColormap
from matplotlib.collections import LineCollection
from functools import lru_cache

INK="#253946"; BLUE="#246da3"; RED="#ba3b42"; GREEN="#21815e"; PURPLE="#805ca4"; GREY="#7a8791"; GRID="#e0e6ea"; BG="#f2f6f9"; WHITE="#ffffff"
C=12. # cm/s, illustrative nondispersive model
@dataclass(frozen=True)
class Params:
    lam:float=2.
    ratio:float=1.
    cut:float=12.
    tempo:float=1.
    distance:float=2.5 # g/lambda
    mode:str="single"
    def __post_init__(self):
        for k,lo,hi in (("lam",.8,2.5),("ratio",.25,6),("cut",1,19),("tempo",.25,3),("distance",.25,8)):
            v=getattr(self,k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError(k)
        if self.mode not in ("single","double"):raise ValueError("mode")
        if self.mode=="double" and (self.distance<self.ratio-1e-10 or self.lam*(self.distance+self.ratio)>18+1e-10):raise ValueError("Doppelspalt: b≤g, Gesamtbreite ≤18 cm.")
    @property
    def b(self):return self.lam*self.ratio
    @property
    def g(self):return self.lam*self.distance
    @property
    def period(self):return self.lam/C

# Standalone special functions: convergent integer-order Bessel series below
# 12 and optimally short outgoing Hankel asymptotic expansion above 12.
# The displayed field uses positive arguments kr >= 2π·0.18.
def hankel1_order1(x):
    x=np.asarray(x,float);shape=x.shape;z=x.ravel();out=np.empty(z.shape,complex)
    if np.any(~np.isfinite(z)) or np.any(z<=0):raise ValueError("Hankel-Argument muss positiv und endlich sein.")
    mask=z<12
    a=z[mask]
    if a.size:
        # J1 series and Y1 integer-order logarithmic/harmonic-number series.
        term=a/2;J=term.copy();H=0.;Hnext=1.;gamma=0.5772156649015328606
        series=term*(H+Hnext-2*gamma)
        for k in range(1,38):
            term=term*(-a*a/4)/(k*(k+1))
            H+=1/k;Hnext+=1/(k+1)
            J+=term;series+=term*(H+Hnext-2*gamma)
        Y=(2/np.pi)*np.log(a/2)*J-2/(np.pi*a)-series/np.pi
        out[mask]=J+1j*Y
    a=z[~mask]
    if a.size:
        term=np.ones_like(a,dtype=complex);series=term.copy()
        for k in range(1,24):
            term*=1j*(4-(2*k-1)**2)/(8*k*a)
            series+=term
        out[~mask]=np.sqrt(2/(np.pi*a))*np.exp(1j*(a-3*np.pi/4))*series
    return out.reshape(shape)

@lru_cache(maxsize=32)
def nodes(n):
    """Gauss–Legendre nodes/weights, NumPy recurrence and Newton iteration."""
    # Newton roots of P_n; cosine initial approximation.
    x=np.cos(np.pi*(np.arange(n)+.75)/(n+.5))
    def recurrence(z):
        p0=np.ones_like(z);p1=z.copy()
        for k in range(2,n+1):p0,p1=p1,((2*k-1)*z*p1-(k-1)*p0)/k
        return p1,n*(p0-z*p1)/(1-z*z)
    for _ in range(8):
        v,d=recurrence(x);step=v/d;x-=step
        if np.max(np.abs(step))<4e-16:break
    _,d=recurrence(x);w=2/((1-x*x)*d*d)
    return x[::-1],w[::-1]

def field(x,y,lam,b,n=None):
    """Normalized complex scalar 2D half-space field. Aperture has prescribed u=1,
    opaque rest of boundary u=0. Outgoing Rayleigh–Sommerfeld analogue:
    u = ∫ (ik/2)(x/r) H_1^(1)(kr) dη. Physical units consistent in cm.
    For kr≫1 kernel tends to (x/r) exp(i(kr−π/4))/sqrt(λr).
    x>0 only. No reflected field or real water-wave hydrodynamics.
    """
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    if np.any(x<=0) or not (lam>0 and b>0):raise ValueError("Nur positive Abstände hinter dem Spalt.")
    n=n or max(48,int(math.ceil(24*b/lam)))
    q,w=nodes(n);q=q*b/2;w=w*b/2;k=2*np.pi/lam
    X=x.ravel();Y=y.ravel();out=np.empty(X.size,complex)
    for start in range(0,len(X),1024):
        xx=X[start:start+1024,None];yy=Y[start:start+1024,None];r=np.hypot(xx,yy-q)
        out[start:start+1024]=np.sum((1j*k/2)*(xx/r)*hankel1_order1(k*r)*w,axis=1)
    return out.reshape(x.shape)
def aperture_intervals(p):
    """Actual transmitting intervals. Touching slits become one opening."""
    b=p.b
    if p.mode=="single":return [(-b/2,b/2)]
    g=p.g
    if abs(g-b)<1e-9:return [(-b,b)]
    return [(-g/2-b/2,-g/2+b/2),(g/2-b/2,g/2+b/2)]
def field_apertures(x,y,p):
    """Coherent complex amplitude sum over the aperture intervals."""
    return sum(field(x,np.asarray(y)-(lo+hi)/2,p.lam,hi-lo) for lo,hi in aperture_intervals(p))
def barrier_intervals(p):
    openings=aperture_intervals(p);edges=[-10.]+[v for pair in openings for v in pair]+[10.]
    return [(lo,hi) for lo,hi in zip(edges[::2],edges[1::2]) if hi-lo>1e-9]
def all_element_arcs(p,tau):
    return [arc+np.array([0.,(lo+hi)/2]) for lo,hi in aperture_intervals(p) for arc in element_arcs(p.lam,hi-lo,tau)]
def incident(x,lam,tau):return np.cos(2*np.pi*(np.asarray(x)/lam-tau))
def instantaneous(u,tau):return np.real(np.asarray(u)*np.exp(-2j*np.pi*tau))
def element_arcs(lam,b,tau):
    """Selected elementary-wave crests: schematic forward semicircles."""
    centers=np.linspace(-b/2,b/2,min(9,max(1,int(round(1+2*b/lam))))) if b/lam>.35 else [0.]
    a=np.linspace(-np.pi/2,np.pi/2,120)
    out=[]
    for yc in centers:
        for i in range(0,int(13/lam)+1):
            r=lam*(i+tau%1)
            if r>.06:out.append(np.column_stack((r*np.cos(a),yc+r*np.sin(a))))
    return out
def fmt(v,n=3):
    v=float(v)
    if abs(v)<1e-12:return "0"
    if abs(v)<10**(-n) or abs(v)>=1e5:
        exp=math.floor(math.log10(abs(v)));return fmt(v/10**exp,n)+r" $\cdot 10^{"+str(exp)+"}$"
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")
def parse(v):
    x=float(v.replace("−","-").replace(",","."))
    if not math.isfinite(x):raise ValueError(v)
    return x
class App:
    specs=(("lam",r"Wellenlänge $\lambda$ / cm",.8,2.5,.05,2),("ratio",r"Spaltbreite $b/\lambda$",.25,6,.05,2),("distance",r"Mittenabstand $g/\lambda$",.25,8,.05,2),("cut",r"Messschnitt $x$ / cm",1,19,.1,1),("tempo","Tempo ×",.25,3,.25,2))
    def __init__(self,root):
        setup_math_typography(root);self.root=root;self.p=Params();self.tau=0.;self.running=False;self.last=0.;self.sync=False;self.pending=None;self.last_text={}
        root.title("IF02 – Huygenssches Prinzip und Beugung");root.geometry("1320x716");root.minsize(1000,645);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam")
        for typ in ("TFrame","TLabel","TButton","TCheckbutton","TRadiobutton","TEntry"):
            sty.configure(typ,background=BG,foreground=INK,font=(UI_FONT,10))
        head=tk.Frame(root,bg="#f5f7fa");head.pack(fill="x")
        tk.Label(head,text="IF02 – Huygenssches Prinzip und Beugung",fg="#203248",bg="#f5f7fa",font=(UI_FONT,17,"bold"),padx=10,pady=7).pack(side="left")
        tk.Label(head,text="Kursstufe JG1/JG2",fg="#536477",bg="#f5f7fa",font=(UI_FONT,10),padx=10).pack(side="right")
        ctl=ttk.Frame(root,padding=(10,3));self.vars={};self.entries={};self.scales={}
        for i,(k,label,lo,hi,step,d) in enumerate(self.specs):
            f=ttk.Frame(ctl,padding=(4,0));f.grid(row=0,column=i,sticky="ew");ctl.columnconfigure(i,weight=1);f.columnconfigure(0,weight=1)
            MathLabel(f,text=label,size=10,color=INK).grid(row=0,column=0,columnspan=2,sticky="w")
            v=tk.DoubleVar(value=getattr(self.p,k));self.vars[k]=v
            sc=ttk.Scale(f,from_=lo,to=hi,variable=v,command=lambda val,key=k:self.slider(key,val));sc.grid(row=1,column=0,sticky="ew",pady=3);self.scales[k]=sc
            e=ttk.Entry(f,width=7,justify="right",font=(UI_FONT,10));e.insert(0,fmt(getattr(self.p,k),d));self.last_text[k]=e.get();e.grid(row=1,column=1,padx=(4,0));self.entries[k]=e
            e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
        options=ttk.Frame(root,padding=(10,2));views=ttk.Frame(options);views.pack(fill="x");modes=ttk.Frame(options);modes.pack(fill="x")
        self.elem=tk.BooleanVar(value=False);self.result=tk.BooleanVar(value=True);self.front=tk.BooleanVar(value=True)
        self.checks=[]
        for label,var in (("Elementarwellen",self.elem),("Resultierende Welle",self.result),("Wellenfronten (Wellenberge)",self.front)):
            b=ttk.Checkbutton(views,text=label,variable=var,command=self.render);b.pack(side="left",padx=4);self.checks.append(b)
        self.status=ttk.Label(views,text="",foreground=RED);self.status.pack(side="right")
        self.mode=tk.StringVar(value=self.p.mode);self.modebuttons={}
        for label,k in (("Einzelspalt","single"),("Doppelspalt","double")):
            b=ttk.Radiobutton(modes,text=label,variable=self.mode,value=k,command=lambda:self.change("mode",self.mode.get()));b.pack(side="left",padx=4);self.modebuttons[k]=b
        for label,ratio in (("Enger Spalt",.25),("Breiter Spalt",6)):
            b=ttk.Button(modes,text=label,command=lambda v=ratio:self.change("ratio",v));b.pack(side="left",padx=4)
            if ratio==.25:self.narrow=b
            else:self.wide=b
        self.interference=ttk.Button(modes,text="Zwei enge Spalte",command=self.interference_preset);self.interference.pack(side="left",padx=4)
        bar=ttk.Frame(root,padding=(10,3));self.play=ttk.Button(bar,text="Start",command=self.toggle,width=9);self.play.pack(side="left",padx=4)
        self.begin=ttk.Button(bar,text="Anfang",command=self.rewind,width=10);self.begin.pack(side="left",padx=4)
        self.resetbut=ttk.Button(bar,text="Startwerte",command=self.reset,width=12);self.resetbut.pack(side="left",padx=4)
        self.timevar=tk.DoubleVar(value=0.);self.timescale=ttk.Scale(bar,from_=0,to=3,variable=self.timevar,command=self.scrub);self.timescale.pack(side="left",fill="x",expand=True,padx=8)
        self.time_text=tk.StringVar();MathLabel(bar,textvariable=self.time_text,size=10,color=INK).pack(side="right",padx=4)
        read=ttk.Frame(root,padding=(12,3));self.readvar=tk.StringVar();MathLabel(read,textvariable=self.readvar,size=9,color=INK).pack(side="left")
        bar.pack(side="bottom",fill="x");ctl.pack(side="bottom",fill="x");options.pack(side="bottom",fill="x");read.pack(side="bottom",fill="x")
        self.figure=Figure(figsize=(12,5),dpi=100,facecolor=WHITE);gs=self.figure.add_gridspec(1,2,width_ratios=(1.9,1),left=.065,right=.95,bottom=.15,top=.89,wspace=.16)
        self.ax=self.figure.add_subplot(gs[0]);self.cutax=self.figure.add_subplot(gs[1]);self.canvas=FigureCanvasTkAgg(self.figure,master=root);self.canvas.get_tk_widget().pack(fill="both",expand=True,padx=8,pady=(4,2))
        self.canvas.mpl_connect("button_press_event",self.plot_click)
        self.cmap=LinearSegmentedColormap.from_list("wasser",[BLUE,"#ffffff",RED])
        self.syncvals();self.compute();self.build();self.render();root.after(50,self.tick)
    def compute(self):
        p=self.p;self.x=np.linspace(.18*p.lam,20,190);self.y=np.linspace(-10,10,151);self.leftx=np.linspace(-8,0,85)
        self.u=field_apertures(self.x[None,:],self.y[:,None],p)
        self.cutu=field_apertures(np.full_like(self.y,p.cut),self.y,p)
    def axes(self,a,title,xlabel,ylabel):
        a.set_title(title,loc="left",fontweight="bold",fontsize=11,color=INK,pad=6);a.set_xlabel(xlabel,fontsize=10,color=INK);a.set_ylabel(ylabel,fontsize=10,color=INK)
        a.tick_params(labelsize=9);a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
    def build(self):
        a=self.ax;a.clear();self.cutax.clear();p=self.p
        self.axes(a,"Wellenwanne – Momentaufnahme",r"Ort $x$ / cm",r"Ort $y$ / cm");a.set(xlim=(-8,20),ylim=(-10,10));a.set_aspect("equal",adjustable="box")
        self.left=a.imshow(np.zeros((len(self.y),len(self.leftx))),extent=(-8,0,-10,10),origin="lower",aspect="equal",vmin=-1.1,vmax=1.1,cmap=self.cmap,interpolation="bilinear")
        self.right=a.imshow(np.zeros_like(self.u.real),extent=(self.x[0],20,-10,10),origin="lower",aspect="equal",vmin=-1.1,vmax=1.1,cmap=self.cmap,interpolation="bilinear")
        self.barriers=[]
        for lo,hi in barrier_intervals(p):
            self.barriers.extend(a.plot([0,0],[lo,hi],color=INK,lw=5,solid_capstyle="butt",zorder=6))
        for lo,hi in aperture_intervals(p):
            for edge in (lo,hi):a.plot([0,20],[edge,edge],color=GREY,ls=":",lw=.9,zorder=3)
        self.cutline=a.axvline(p.cut,color=PURPLE,lw=1.5,ls="--",zorder=5);a.text(-7.6,9.3,"Einfall →",fontsize=9,color=INK,ha="left",bbox=dict(facecolor="white",alpha=.85,edgecolor="none"));a.text(19.5,9.3,"Beugung und Interferenz" if p.mode=="double" else "Beugung",fontsize=9,color=INK,ha="right",bbox=dict(facecolor="white",alpha=.85,edgecolor="none"))
        self.element=LineCollection([],colors=GREEN,linewidths=.65,linestyles="--",alpha=.65,zorder=4);a.add_collection(self.element);self.incfront=LineCollection([],colors=RED,linewidths=.55,alpha=.8,zorder=3);a.add_collection(self.incfront);self.crest=None
        
        b=self.cutax;self.axes(b,"Messschnitt hinter Spalt",r"$s/s_0$ (normiert)",r"Ort $y$ / cm");b.set_ylim(-10,10);m=max(1.1,float(np.max(abs(self.cutu)))*1.12);b.set_xlim(-m,m);b.grid(color=GRID,linewidth=.7)
        b.axvline(0,color=GREY,lw=.8);self.cutmoment,=b.plot([],[],color=RED,lw=2,label="Momentanwert");self.envplus,=b.plot([],[],color=BLUE,ls="--",lw=1.3,label="± Amplitude");self.envminus,=b.plot([],[],color=BLUE,ls="--",lw=1.3);b.legend(loc="upper center",fontsize=9,framealpha=.9)
    def update_cut(self):
        p=self.p;self.cutu=field_apertures(np.full_like(self.y,p.cut),self.y,p);m=max(1.1,float(np.max(abs(self.cutu)))*1.12);self.cutax.set_xlim(-m,m)
    def render(self,draw=True):
        if self.pending is not None:return
        p=self.p;self.left.set_data(np.broadcast_to(incident(self.leftx,p.lam,self.tau),(len(self.y),len(self.leftx))))
        u=self.u*np.exp(-2j*np.pi*self.tau);self.right.set_data(u.real);self.right.set_visible(self.result.get())
        self.incfront.set_segments([[(xx,-10),(xx,10)] for xx in [(i+self.tau%1)*p.lam for i in range(-12,1)] if -8<=xx<=0] if self.front.get() else [])
        self.element.set_segments(all_element_arcs(p,self.tau) if self.elem.get() else [])
        if self.crest is not None:
            if hasattr(self.crest,"remove"):self.crest.remove()
            else:
                for artist in self.crest.collections:artist.remove()
            self.crest=None
        if self.front.get() and self.result.get():
            # Phase-zero contour, restricted to positive real field and appreciable amplitude.
            v=np.ma.masked_where((u.real<=0)|(np.abs(u)<.015),u.imag)
            self.crest=self.ax.contour(self.x,self.y,v,levels=[0],colors=[RED],linewidths=.55,alpha=.8,zorder=3)
        self.cutline.set_xdata([p.cut,p.cut]);m=instantaneous(self.cutu,self.tau);self.cutmoment.set_data(m,self.y);self.envplus.set_data(abs(self.cutu),self.y);self.envminus.set_data(-abs(self.cutu),self.y)
        self.readvar.set(r"$b$ = "+fmt(p.b)+r" cm"+(r"    $g$ = "+fmt(p.g)+" cm" if p.mode=="double" else "")+r"    $\lambda$ = "+fmt(p.lam)+r" cm    $c$ = 12 cm/s    $T$ = "+fmt(p.period)+r" s    $x$ = "+fmt(p.cut,1)+r" cm" +"\nRot: Berg · Blau: Tal · Grün gestrichelt: Elementarwellen · Violett: Messschnitt · Grau gepunktet: geometrischer Schatten"+"\nNormierte Auslenkung; vor Blende nur Einfall. Skalares 2D-Modell; keine exakte Wasserwelle."+(r"  Doppelspalt: kohärente Summe, $b\leq g$." if p.mode=="double" else ""))
        self.sync=True;self.timevar.set(self.tau);self.time_text.set(r"$t/T$ = "+fmt(self.tau,2)+r"   (Zeitlupe)");self.sync=False
        if draw:self.canvas.draw_idle()
    def fill(self,k):
        d=next(x[-1] for x in self.specs if x[0]==k);e=self.entries[k];e.delete(0,tk.END);e.insert(0,fmt(getattr(self.p,k),d));self.last_text[k]=e.get()
    def bounds(self,k):
        _,_,lo,hi,step,d=next(x for x in self.specs if x[0]==k)
        if self.p.mode=="double":
            if k=="ratio":hi=min(hi,9/self.p.lam)
            if k=="distance":lo=self.p.ratio;hi=min(hi,18/self.p.lam-self.p.ratio)
        return lo,hi,step,d
    def syncvals(self):
        self.sync=True;self.mode.set(self.p.mode)
        for k,*_ in self.specs:
            lo,hi,_,_=self.bounds(k)
            if k=="distance":self.entries[k].state(["!disabled"])
            self.scales[k].configure(from_=lo,to=hi);self.vars[k].set(getattr(self.p,k));self.fill(k)
            if k=="distance":
                for w in (self.scales[k],self.entries[k]):w.state(["!disabled"] if self.p.mode=="double" else ["disabled"])
        self.sync=False
    def change(self,k,v,defer=False):
        if getattr(self.p,k)==v:return
        vals=dict(self.p.__dict__);vals[k]=v
        if vals["mode"]=="double":
            # Maintain b≤g and fit the complete pair inside y=±9 cm.
            lam=vals["lam"];vals["ratio"]=min(vals["ratio"],9/lam)
            vals["distance"]=min(8,max(vals["ratio"],min(vals["distance"],18/lam-vals["ratio"])))
        self.p=Params(**vals);self.syncvals()
        if k in ("lam","ratio","distance","mode"):
            self.stop()
            if self.pending is not None:self.root.after_cancel(self.pending)
            if defer:self.pending=self.root.after(150,self.recompute);return
            self.recompute()
        elif k=="cut":
            if self.pending is None:self.update_cut();self.render()
        else:self.render()
    def interference_preset(self):
        self.stop()
        if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
        self.p=replace(self.p,mode="double",ratio=.25,distance=2.5);self.syncvals();self.status.configure(text="");self.recompute()
    def recompute(self):
        self.pending=None;self.compute();self.build();self.render()
    def slider(self,k,val):
        if self.sync or k=="distance" and self.p.mode!="double":return
        lo,hi,step,d=self.bounds(k);v=min(hi,max(lo,round(lo+round((float(val)-lo)/step)*step,5)))
        self.change(k,v,defer=True);self.fill(k);self.status.configure(text="")
    def commit(self,k):
        if self.sync or k=="distance" and self.p.mode!="double" or self.entries[k].get()==self.last_text.get(k):return
        try:
            v=parse(self.entries[k].get());lo,hi,step,d=self.bounds(k)
            if not lo<=v<=hi:raise ValueError(k)
            self.change(k,min(hi,max(lo,round(lo+round((v-lo)/step)*step,5))));self.status.configure(text="")
        except ValueError:self.status.configure(text="Ungültiger Wert – vorheriger Wert bleibt.")
        self.fill(k)
    def plot_click(self,e):
        if e.button==1 and e.inaxes is self.ax and e.xdata is not None and e.xdata>0:self.slider("cut",e.xdata)
    def scrub(self,v):
        if self.sync:return
        self.stop();self.tau=max(0,min(3,float(v)))
        if self.pending is None:self.render()
    def toggle(self):
        if self.running:self.stop();return
        if self.pending is not None:return
        if self.tau>=3:self.tau=0
        self.last=time.monotonic();self.running=True;self.play.configure(text="Pause")
    def stop(self):self.running=False;self.play.configure(text="Start")
    def rewind(self):self.stop();self.tau=0.;self.render()
    def reset(self):
        self.stop()
        if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
        self.p=Params();self.tau=0.;self.elem.set(False);self.result.set(True);self.front.set(True);self.syncvals();self.status.configure(text="");self.recompute()
    def tick(self):
        now=time.monotonic();dt=max(0,now-self.last);self.last=now
        if self.running:
            self.tau=min(3,self.tau+dt*self.p.tempo)
            if self.tau>=3:self.stop()
            self.render(draw=False);self.canvas.draw()
        self.root.after(65,self.tick)
def main():
    if "--test" in sys.argv:
        suite=unittest.defaultTestLoader.loadTestsFromTestCase(ModelTests);result=unittest.TextTestRunner(verbosity=2).run(suite);sys.exit(not result.wasSuccessful())
    root=tk.Tk();App(root);root.mainloop()
class ModelTests(unittest.TestCase):
    def test_symmetry(self):
        p=Params();x=np.array([.5,2,12]);y=np.array([.32,2,5]);np.testing.assert_allclose(field(x,y,p.lam,p.b),field(x,-y,p.lam,p.b),atol=1e-12)
    def test_scaling(self):
        np.testing.assert_allclose(field(2,3,1,2),field(4,6,2,4),atol=1e-12)
    def test_phase(self):
        u=field(8,3,2,2);self.assertAlmostEqual(instantaneous(u,.5),-instantaneous(u,0));self.assertAlmostEqual(instantaneous(u,1),instantaneous(u,0))
    def test_convergence(self):
        p=Params(ratio=6);x=np.array([.18*p.lam,2,10]);y=np.array([p.b/2-.13,0,5]);np.testing.assert_allclose(field(x,y,p.lam,p.b),field(x,y,p.lam,p.b,360),atol=5e-5)
    def test_limits(self):
        with self.assertRaises(ValueError):field(0,0,1,1)
        with self.assertRaises(ValueError):Params(ratio=0)
        self.assertAlmostEqual(Params().period,1/6)
    def test_plane_limit(self):
        u=field(1.0,0,1,80,2400);self.assertLess(abs(u-np.exp(2j*np.pi)),.005)
    def test_double_symmetry(self):
        p=Params(mode="double",ratio=.5,distance=2.5)
        x=np.array([.5,2,12]);y=np.array([.3,1,5]);np.testing.assert_allclose(field_apertures(x,y,p),field_apertures(x,-y,p),atol=2e-12)
    def test_touching(self):
        p=Params(mode="double",ratio=1,distance=1)
        self.assertEqual(len(aperture_intervals(p)),1);self.assertEqual(len(barrier_intervals(p)),2)
        np.testing.assert_allclose(field_apertures(5,np.array([-2,0,2]),p),field(5,np.array([-2,0,2]),p.lam,2*p.b),atol=2e-12)
    def test_double_geometry(self):
        p=Params(mode="double",ratio=.25,distance=2.5)
        self.assertEqual(len(barrier_intervals(p)),3)
        self.assertEqual(aperture_intervals(p),[(-2.75,-2.25),(2.25,2.75)])
        with self.assertRaises(ValueError):Params(mode="double",ratio=2,distance=1)
        with self.assertRaises(ValueError):Params(mode="double",ratio=6,distance=8,lam=2.5)
if __name__=="__main__":
    try:main()
    except Exception as exc:
        import traceback
        traceback.print_exc()
        startup_error("Simulation konnte nicht geöffnet werden.\n"+str(exc)+"\nBitte die vollständige Fehlermeldung im Terminal prüfen.")
        raise SystemExit(1)
