#!/usr/bin/env python3
"""IF04 – Gitterspektren und Auflösungsvermögen. Ideales gleichmäßig beleuchtetes Gitter."""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import time
import sys
import unittest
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



from functools import lru_cache
INK="#253946"; BLUE="#246da3"; RED="#ba3b42"; GREEN="#21815e"; PURPLE="#805ca4"; GREY="#7a8791"; GRID="#e0e6ea"; BG="#f2f6f9"; WHITE="#ffffff"
# Hg I: NIST Handbook, Strong Lines of Mercury, table 2 (air wavelengths in Å / 10).
HG_LAMBDA=np.array([404.6563,435.8328,546.0735,576.9598,579.0663])
HG_WEIGHT=np.array([400.,1000.,500.,50.,60.])
SCREEN_ANGLE=70.
@dataclass(frozen=True)
class Params:
    density:float=600. # Linien/mm
    N:int=300
    a:float=1.
    lam:float=577.
    delta:float=2.1
    order:int=1
    exposure:float=1.
    mode:str="white"
    def __post_init__(self):
        for k,lo,hi in (("density",100,1200),("N",2,2000),("a",.25,2),("lam",380,730),("delta",.001,50),("order",1,25),("exposure",.5,4)):
            v=getattr(self,k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError(k)
        if int(self.N)!=self.N or int(self.order)!=self.order or self.mode not in ("white","hg","pair"):raise ValueError("Parameter")
    @property
    def g(self):return 1e6/self.density # nm
    @property
    def g_um(self):return self.g/1000
    @property
    def lam2(self):return self.lam+self.delta
def grating(q,N):
    """Normalized intensity, q=g sin(alpha)/lambda. Stable at every integer."""
    q=np.asarray(q,float);d=q-np.rint(q)
    return (np.sinc(N*d)/np.sinc(d))**2
def position(g,lam,order,a):
    """Finite planar screen position in m; grazing diffraction not on finite screen."""
    s=order*lam/g
    if abs(s)>=1:return None
    alpha=math.asin(s);return math.degrees(alpha),a*math.tan(alpha)
@lru_cache(maxsize=8)
def primitive_grid(N):
    q=np.linspace(0,1,max(8193,128*N+1));v=grating(q,N);integral=np.concatenate(([0.],np.cumsum((v[:-1]+v[1:])*.5*np.diff(q))))
    integral*=1/(N*integral[-1]);return q,integral
def primitive(q,N):
    q=np.asarray(q,float);n=np.floor(q);grid,F=primitive_grid(N)
    return n/N+np.interp(q-n,grid,F)
def bin_average(q0,q1,N):
    q0,q1=np.broadcast_arrays(np.asarray(q0,float),np.asarray(q1,float));delta=q1-q0
    return np.divide(primitive(q1,N)-primitive(q0,N),delta,out=np.array(grating((q0+q1)/2,N)),where=np.abs(delta)>1e-14)
def spectral_rgb(w):
    """Illustrative visible-color mapping, not calibrated CIE colorimetry."""
    w=np.asarray(w,float);r=np.zeros_like(w);g=r.copy();b=r.copy()
    m=(w>=380)&(w<440);r[m]=(440-w[m])/60;b[m]=1
    m=(w>=440)&(w<490);g[m]=(w[m]-440)/50;b[m]=1
    m=(w>=490)&(w<510);g[m]=1;b[m]=(510-w[m])/20
    m=(w>=510)&(w<580);r[m]=(w[m]-510)/70;g[m]=1
    m=(w>=580)&(w<645);r[m]=1;g[m]=(645-w[m])/65
    m=(w>=645)&(w<=780);r[m]=1
    attenuation=np.where(w<420,np.clip(.3+.7*(w-380)/40,0,1),np.where(w>700,np.clip(.3+.7*(780-w)/80,0,1),1))
    return np.stack((r,g,b),axis=-1)*attenuation[...,None]
def source(p):
    if p.mode=="hg":return HG_LAMBDA,HG_WEIGHT/HG_WEIGHT.sum()
    if p.mode=="pair":return np.array([p.lam,p.lam2]),np.array([.5,.5])
    # Equal spectral density, incoherent intensities; trapezoidal spectral quadrature.
    w=np.linspace(380,780,2401);a=np.ones_like(w);a[[0,-1]]=.5;return w,a/a.sum()
def screen(p,nx=1001):
    """Bin-averaged monochromatic intensities summed incoherently.
    Bin average in q rather than exact x average (small pixel-bin approximation).
    This integrates narrow peaks instead of sampling their centers."""
    limit=math.tan(math.radians(SCREEN_ANGLE));edges=np.linspace(-limit,limit,nx+1);sc=edges/np.hypot(1,edges)
    w,weight=source(p);rgb=spectral_rgb(w)
    if p.mode=="white":rgb=rgb/np.sum(rgb*weight[:,None],axis=0)
    out=np.zeros(nx);color=np.zeros((nx,3))
    for j in range(0,len(w),96):
        ws=w[j:j+96];ww=weight[j:j+96];cols=rgb[j:j+96];q=p.g*sc[:,None]/ws
        v=bin_average(q[:-1],q[1:],p.N);out+=v@ww;color+=v@(ww[:,None]*cols)
    centers=(edges[:-1]+edges[1:])/2*p.a
    return centers,out,color
def display_color(color,exposure):
    mid=len(color)//2;gap=max(2,len(color)//100);off=np.concatenate((color[:mid-gap],color[mid+gap+1:]),axis=0);peak=max(1e-15,float(np.max(off)));return np.clip((color/peak*exposure)**.43,0,1)
def resolution(p):
    """Equivalent apparent wavelength λ*=g sin α/k. Local kth order profiles."""
    k=p.order;N=p.N;lo=p.lam-3*p.lam/(k*N);hi=p.lam2+3*p.lam2/(k*N)
    lo=max(0.,lo);hi=min(p.g/k,hi)
    if hi<=lo or p.lam2>=p.g/k:return None
    widths=[p.lam/(k*N),p.lam2/(k*N)]
    # Dense sampling around each line, even at very high N; coarse gap.
    chunks=[np.linspace(lo,hi,701)]
    for w,width in zip((p.lam,p.lam2),widths):
        chunks.append(w+np.linspace(-12,12,1201)*width)
    v=np.unique(np.clip(np.concatenate(chunks),lo,hi))
    # Restrict to local order: do not show unrelated neighboring orders.
    # Within local interval, true grating function; if other order enters span, mask.
    q1=k*v/p.lam;q2=k*v/p.lam2
    i1=np.where(abs(q1-k)<=.5,grating(q1,N),np.nan);i2=np.where(abs(q2-k)<=.5,grating(q2,N),np.nan)
    total=np.nan_to_num(i1)+np.nan_to_num(i2)
    return v,i1,i2,total
def fmt(x,d=3):
    x=float(x)
    if abs(x)<1e-12:return "0"
    if abs(x)<10**(-d) or abs(x)>=1e5:
        exp=math.floor(math.log10(abs(x)));return fmt(x/10**exp,d)+r" $\cdot 10^{"+str(exp)+"}$"
    return (f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}").replace(".",",").replace("-","−")
def parse(v):
    x=float(v.replace("−","-").replace(",","."))
    if not math.isfinite(x):raise ValueError(v)
    return x
class App:
    specs=(("density",r"Linien/mm",100,1200,1,3),("g",r"Gitterkonstante $g$ / µm",1e3/1200,10,.001,4),("N",r"Spaltzahl $N$",2,2000,1,0),("a",r"Schirmabstand $a$ / m",.25,2,.05,2),("lam",r"Wellenlänge $\lambda_1$ / nm",380,730,.1,4),("delta",r"Linienabstand $\Delta\lambda$ / nm",.001,50,.001,4),("order",r"Ordnung $k$",1,25,1,0),("exposure","Bildhelligkeit ×",.5,4,.1,1))
    def __init__(self,root):
        setup_math_typography(root);self.root=root;self.p=Params();self.sync=False;self.pending=None;self.cache=None;self.last_text={}
        root.title("IF04 – Gitterspektren und Auflösungsvermögen");root.geometry("1320x716");root.minsize(1000,645);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam")
        for typ in ("TFrame","TLabel","TButton","TCheckbutton","TRadiobutton","TEntry"):
            sty.configure(typ,background=BG,foreground=INK,font=(UI_FONT,10))
        head=tk.Frame(root,bg="#f5f7fa");head.pack(fill="x")
        tk.Label(head,text="IF04 – Gitterspektren und Auflösungsvermögen",fg="#203248",bg="#f5f7fa",font=(UI_FONT,17,"bold"),padx=10,pady=7).pack(side="left")
        tk.Label(head,text="Kursstufe JG1/JG2",fg="#536477",bg="#f5f7fa",font=(UI_FONT,10),padx=10).pack(side="right")
        ctl=ttk.Frame(root,padding=(10,3));self.vars={};self.entries={};self.scales={}
        for i,(k,label,lo,hi,step,d) in enumerate(self.specs):
            f=ttk.Frame(ctl,padding=(4,0));f.grid(row=i//4,column=i%4,sticky="ew");ctl.columnconfigure(i%4,weight=1);f.columnconfigure(0,weight=1)
            MathLabel(f,text=label,size=9,color=INK).grid(row=0,column=0,columnspan=2,sticky="w")
            v=tk.DoubleVar(value=self.value(k));self.vars[k]=v
            sc=ttk.Scale(f,from_=lo,to=hi,variable=v,command=lambda val,key=k:self.slider(key,val));sc.grid(row=1,column=0,sticky="ew",pady=1);self.scales[k]=sc
            e=ttk.Entry(f,width=8,justify="right",font=(UI_FONT,10));e.insert(0,fmt(self.value(k),d));self.last_text[k]=e.get();e.grid(row=1,column=1,padx=(4,0));self.entries[k]=e
            e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
        options=ttk.Frame(root,padding=(10,2));self.mode=tk.StringVar(value=self.p.mode);self.modebuttons={}
        for label,k in (("Weißlicht","white"),("Hg-Linienspektrum","hg"),("Zwei Linien","pair")):
            b=ttk.Radiobutton(options,text=label,value=k,variable=self.mode,command=lambda:self.change("mode",self.mode.get()));b.pack(side="left",padx=4);self.modebuttons[k]=b
        self.hgpair=ttk.Button(options,text="Hg-Gelbdublett",command=self.yellow);self.hgpair.pack(side="left",padx=4)
        self.ray=ttk.Button(options,text="Rayleigh-Grenze",command=self.rayleigh);self.ray.pack(side="left",padx=4)
        self.resetbut=ttk.Button(options,text="Startwerte",command=self.reset);self.resetbut.pack(side="left",padx=4)
        self.status=ttk.Label(options,text="",foreground=RED);self.status.pack(side="right")
        read=ttk.Frame(root,padding=(10,3));self.readvar=tk.StringVar();MathLabel(read,textvariable=self.readvar,size=9,color=INK).pack(side="left")
        ctl.pack(side="bottom",fill="x");options.pack(side="bottom",fill="x");read.pack(side="bottom",fill="x")
        self.figure=Figure(figsize=(12,5),dpi=100,facecolor=WHITE);gs=self.figure.add_gridspec(2,2,left=.075,right=.96,bottom=.15,top=.89,height_ratios=(.75,1.25),hspace=.65,wspace=.31)
        self.ax=self.figure.add_subplot(gs[0,:]);self.intax=self.figure.add_subplot(gs[1,0]);self.resax=self.figure.add_subplot(gs[1,1]);self.canvas=FigureCanvasTkAgg(self.figure,master=root);self.canvas.get_tk_widget().pack(fill="both",expand=True,padx=8,pady=(4,2))
        self.compute();self.draw()
    def value(self,k):return self.p.g_um if k=="g" else getattr(self.p,k)
    def axes(self,a,title,xlabel,ylabel):
        a.set_title(title,loc="left",fontweight="bold",fontsize=10,color=INK,pad=5);a.set_xlabel(xlabel,fontsize=9,color=INK);a.set_ylabel(ylabel,fontsize=9,color=INK);a.tick_params(labelsize=8);a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,3)));a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
        a.spines[["top","right"]].set_visible(False)
    def compute(self):
        p=self.p;key=(p.density,p.N,p.mode,p.lam if p.mode=="pair" else None,p.delta if p.mode=="pair" else None)
        if key!=self.cache:
            self.x,self.power,self.rgb=screen(replace(p,a=1));self.cache=key
    def draw(self):
        p=self.p;self.compute()
        x=self.x*p.a;lim=p.a*math.tan(math.radians(SCREEN_ANGLE));a=self.ax;a.clear()
        self.axes(a,"Gitterspektrum am Schirm (schematische Farben)",r"Schirmkoordinate $d$ / m","")
        a.imshow(display_color(self.rgb,p.exposure)[None,:,:],extent=(-lim,lim,0,1),aspect="auto",origin="lower",interpolation="nearest");a.set_xlim(-lim,lim);a.set_yticks([]);a.set_ylim(0,1)
        a.axvline(0,color="white",lw=.8,ls=":");a.text(0,.92,"0",color="white",ha="center",va="top",fontsize=9)
        pos=position(p.g,p.lam,p.order,p.a)
        if pos and abs(pos[1])<=lim:
            for d in (-pos[1],pos[1]):
                a.axvline(d,color="#eeeeee",lw=.8,ls="--");a.text(d,.07,("−" if d<0 else "+")+str(p.order),ha="center",va="bottom",color="white",fontsize=8)
        b=self.intax;b.clear();self.axes(b,"Relative spektrale Gesamthelligkeit",r"$d$ / m",r"$I/I_\mathrm{max}$");b.grid(color=GRID,linewidth=.7);b.plot(x,self.power/max(self.power.max(),1e-15),color=INK,lw=1.2);b.set(xlim=(-lim,lim),ylim=(0,1.08));b.axvline(0,color=GREY,ls=":",lw=.8)
        c=self.resax;c.clear();self.axes(c,"Auflösungsdetail – zwei Linien",r"$\lambda^*=g\sin(\alpha)/k$ / nm",r"$I/I_0$")
        z=resolution(p);c.grid(color=GRID,linewidth=.7)
        if z is None:c.text(.5,.5,"Diese Ordnung liegt außerhalb\ndes endlichen Schirms.",transform=c.transAxes,ha="center",color=RED);c.set(xticks=[],yticks=[])
        else:
            v,i1,i2,total=z;c.plot(v,i1,color=BLUE,lw=1.5,ls="--",label=r"$\lambda_1$");c.plot(v,i2,color=RED,lw=1.5,ls="--",label=r"$\lambda_2$");c.plot(v,total,color=INK,lw=2,label="Summe");c.set_xlim(v[0],v[-1]);c.set_ylim(0,max(1.12,float(np.nanmax(total))*1.12));c.legend(fontsize=8,loc="upper right",framealpha=.9)
            # Do not let Matplotlib introduce scientific offset notation.
            c.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,3)))
        R=p.order*p.N;dl=p.lam/R
        state="getrennt nach Rayleigh" if p.delta>=dl*(1-1e-9) else "unter der Rayleigh-Grenze"
        if pos is None:loc="Ordnung nicht endlich abbildbar"
        else:loc=r"$\alpha_k$ = "+fmt(pos[0],2)+r"°   $d_k$ = "+fmt(pos[1])+r" m"+(" (außerhalb Bildausschnitt)" if abs(pos[1])>lim else "")
        if z is None:state="Ordnung für zweite Linie nicht endlich"
        note={"white":"Weißlicht: konstante spektrale Dichte (380–780 nm), inkohärente Intensitätssumme; Überlappungen additiv.","hg":"Hg I (NIST): 404,66 · 435,83 · 546,07 · 576,96 · 579,07 nm; relative Helligkeiten nicht lampenkalibriert.","pair":"Zwei gleich starke Linien; inkohärente Summe. Detail bei gewählter Ordnung."}[p.mode]
        self.readvar.set(r"$g$ = "+fmt(p.g_um,4)+r" µm    $\lambda_2$ = "+fmt(p.lam2,4)+r" nm    "+loc+r"    $R=kN$ = "+fmt(R,0)+r"    $\Delta\lambda_\mathrm{R}=\lambda_1/(kN)$ = "+fmt(dl,4)+" nm ("+state+")\n"+note+"\nIdeal: gleichmäßig beleuchtete schmale Spalte, keine Einzelspalthülle; Schirmausschnitt ±70°, Bildhelligkeit angepasst, Farbabbildung nicht kalibriert.")
        self.canvas.draw_idle()
    def fill(self,k):
        d=next(x[-1] for x in self.specs if x[0]==k);e=self.entries[k];e.delete(0,tk.END);e.insert(0,fmt(self.value(k),d));self.last_text[k]=e.get()
    def syncvals(self):
        self.sync=True
        for k,*_ in self.specs:self.vars[k].set(self.value(k));self.fill(k)
        self.mode.set(self.p.mode);self.sync=False
    def change(self,k,v,defer=False):
        if k=="g":k="density";v=min(1200,max(100,1000/v))
        if k in ("order","N"):v=int(v)
        if getattr(self.p,k)==v:return
        self.p=replace(self.p,**{k:v});self.syncvals()
        if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
        if defer:self.pending=self.root.after(120,self.redraw);return
        self.draw()
    def redraw(self):self.pending=None;self.draw()
    def slider(self,k,val):
        if self.sync:return
        _,_,lo,hi,step,d=next(x for x in self.specs if x[0]==k);v=min(hi,max(lo,round(lo+round((float(val)-lo)/step)*step,6)));self.change(k,v,defer=True);self.fill(k);self.status.configure(text="")
    def commit(self,k):
        if self.entries[k].get()==self.last_text.get(k):return
        try:
            v=parse(self.entries[k].get());_,_,lo,hi,step,d=next(x for x in self.specs if x[0]==k)
            if k=="g" and v>=lo-.00005:v=max(lo,v)
            if not lo<=v<=hi:raise ValueError(k)
            self.change(k,round(v) if k in ("N","order") else v);self.status.configure(text="")
        except ValueError:self.status.configure(text="Ungültiger Wert – vorheriger Wert bleibt.")
        self.fill(k)
    def yellow(self):
        self.p=replace(self.p,lam=float(HG_LAMBDA[-2]),delta=float(HG_LAMBDA[-1]-HG_LAMBDA[-2]),mode="pair");self.syncvals();self.draw()
    def rayleigh(self):
        d=self.p.lam/(self.p.order*self.p.N)
        if not .001<=d<=50:self.status.configure(text="Rayleigh-Abstand liegt außerhalb des einstellbaren Bereichs.");return
        self.p=replace(self.p,delta=d,mode="pair");self.syncvals();self.draw()
    def reset(self):
        if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
        self.p=Params();self.syncvals();self.status.configure(text="");self.draw()
class ModelTests(unittest.TestCase):
    def test_integer(self):
        np.testing.assert_allclose(grating(np.arange(-10,11),2000),1)
    def test_zero(self):
        for N in (2,33,2000):
            np.testing.assert_allclose(grating(np.arange(1,N)/N,N),0,atol=1e-20)
    def test_primitive(self):
        for N in (2,10,2000):
            self.assertAlmostEqual(primitive(3,N)-primitive(-2,N),5/N,places=12)
    def test_position(self):
        self.assertAlmostEqual(position(1000,500,1,1)[1],1/math.sqrt(3));self.assertIsNone(position(1000,500,2,1))
    def test_rayleigh(self):
        p=Params();self.assertAlmostEqual(grating(p.order*(p.lam+p.lam/(p.order*p.N))/p.lam,p.N),0,places=12)
    def test_symmetry(self):
        p=Params(N=2000,mode="hg");x,I,rgb=screen(p,201);np.testing.assert_allclose(I,I[::-1],atol=2e-12);np.testing.assert_allclose(rgb,rgb[::-1],atol=2e-12)
    def test_resolution(self):
        p=Params(N=2000,delta=.003);x,a,b,t=resolution(p);self.assertAlmostEqual(np.nanmax(a),1);self.assertAlmostEqual(np.nanmax(b),1);self.assertTrue(np.all(np.isfinite(t)))
if __name__=="__main__":
    if "--test" in sys.argv:
        r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ModelTests));sys.exit(not r.wasSuccessful())
    root=tk.Tk();App(root);root.mainloop()
