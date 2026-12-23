#!/usr/bin/env python3
"""10 – Dispersion am Prisma im Vergleich zum Gitter, JG1/JG2.
Start: python dispersion.py
Python 3, Tkinter, NumPy, Matplotlib (Pillow).
--test: analytical model tests.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import sys
import time
import unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator, FixedLocator
import re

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



INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"
PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
SUPERS=str.maketrans("-+0123456789","⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹")
PI=math.pi
def fmt(x,digits=3,scientific=True):
    x=float(x)
    if math.isnan(x): return "—"
    if math.isinf(x): return "∞" if x>0 else "−∞"
    if scientific and x and (abs(x)<10**(-digits) or abs(x)>=1e5):
        e=math.floor(math.log10(abs(x)))
        return fmt(x/10**e,digits,False)+" · 10"+str(e).translate(SUPERS)
    if abs(x)<.5*10**(-digits):x=0.
    return f"{x:.{digits}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if digits else str(round(x)).replace("-","−")

def parse_entry(text):
    text=text.strip().replace(",",".").replace("−","-").replace(" ","")
    if "·10" in text:
        mant,exponent=text.split("·10",1)
        normal=str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789")
        e=int(exponent.translate(normal))
        if abs(e)>300:raise ValueError('Exponent außerhalb des zulässigen Bereichs.')
        return float(mant)*10.**e
    return float(text)

def mathnum(x,digits=3):
    text=fmt(x,digits)
    if " · 10" in text:
        mant,e=text.split(" · 10",1)
        e=e.translate(str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789"))
        mant=mant.replace(",", "{,}").replace("−","-")
        return r"$"+mant+r"\cdot 10^{"+e+"}$"
    return text

def math_wrap(text, max_chars):
    """Wrap plain words while preserving each complete MathText span."""
    chunks=re.findall(r"\$[^$]*\$|[^$\s]+|\s+",text)
    lines=[];line="";width=0
    for part in chunks:
        estimate=(len(re.sub(r"\\(?:mathrm|varphi|pi|Delta|hat|zeta)|[{}_^\$]","",part))+1
                  if part.startswith("$") else len(part))
        if not part.isspace() and width+estimate>max_chars and line.strip():
            lines.append(line.rstrip());line="";width=0
        if not line and part.isspace():continue
        line+=part;width+=estimate
    if line:lines.append(line.rstrip())
    return "\n".join(lines)

def entryfmt(value):
    return fmt(value,4,True)

C0=299792458.;REF_LAM=.55;H=1.2
LIMITS={'lam':(380.,750.,5.),'nref':(1.3,1.8,.01),'B':(0.,.020,.001),'A':(20.,65.,1.),'inc':(0.,75.,1.),'g':(.5,4.,.05),'m':(-3.,3.,1.)}
@dataclass(frozen=True)
class Params:
    lam:float=550.
    nref:float=1.52
    B:float=.012
    A:float=50.
    inc:float=40.
    g:float=1.8
    m:int=1
    disperse:bool=True
    def __post_init__(self):
        for k,(lo,hi,_) in LIMITS.items():
            n=getattr(self,k)
            if not math.isfinite(n) or not lo<=n<=hi:raise ValueError(f"{k}: zulässig {fmt(lo)} bis {fmt(hi)}.")
        if self.m!=round(self.m):raise ValueError('Ordnung muss ganzzahlig sein.')
def n_of(p,lam):
    x=np.asarray(lam,float)*1e-3
    return p.nref+(p.B if p.disperse else 0.)*(1/x**2-1/REF_LAM**2)
def medium(p,lam):
    n=n_of(p,lam);return n,C0/n,np.asarray(lam,float)/n,C0/(np.asarray(lam,float)*1e-9)
def radians(x):return np.deg2rad(x)
def degrees(x):return np.rad2deg(x)
def prism_angles(p,lam):
    """Signed angles, radians; positive delta towards prism base. NaN for no transmission.
    Air/vacuum index = 1. Incidence i relative to +x (inward normal at entrance),
    signed angle at the exit is r1-A; outward normal there is tilted +A."""
    n=n_of(p,lam);i=radians(p.inc);A=radians(p.A);r=np.arcsin(np.sin(i)/n);r2=A-r
    q=n*np.sin(r2);ok=np.abs(q)<=1+1e-12
    e=np.where(ok,np.arcsin(np.clip(q,-1,1)),np.nan);delta=i+e-A
    return r,r2,e,delta,ok
def grating_angle(p,lam):
    s=p.m*np.asarray(lam,float)/(1000*p.g);ok=np.abs(s)<=1+1e-12
    return np.where(ok,np.arcsin(np.clip(s,-1,1)),np.nan),ok
def vec(theta):return np.array([math.cos(theta),math.sin(theta)],float)
def geometry(p,lam):
    """Physical ray/plane intersections in a dimensionless prism cross-section.
    The ray enters through origin, exits or totally reflects at the inclined face.
    Return first reflected segment up to next boundary, no further bounces modeled."""
    A=math.radians(p.A);i=math.radians(p.inc);r,r2,e,delta,ok=prism_angles(p,lam);r=float(r);normal=vec(A);d=vec(r)
    q=np.array([0.,0.]);P=d*(H*math.sin(A)/float(np.dot(normal,d)))
    inc=q-1.6*vec(i);vertices=np.array([[0,H],[0,-H],[2*H*math.tan(A),-H]])
    if ok:
        out=vec(A-float(e));end=P+2.2*out;return dict(vertices=vertices,entry=q,start=inc,exit=P,end=end,transmitted=True,dir_in=d,dir_out=out,normal=normal)
    ref=d-2*np.dot(d,normal)*normal;ts=[]
    if ref[0]<-1e-12:
        t=-P[0]/ref[0];hit=P+t*ref
        if t>0 and -H-1e-10<=hit[1]<=H+1e-10:ts.append(t)
    if ref[1]<-1e-12:
        t=(-H-P[1])/ref[1];hit=P+t*ref
        if t>0 and -1e-10<=hit[0]<=vertices[2,0]+1e-10:ts.append(t)
    # Convex triangle: next boundary is entrance or base.
    end=P+min(ts)*ref if ts else P.copy()
    return dict(vertices=vertices,entry=q,start=inc,exit=P,end=end,transmitted=False,dir_in=d,dir_out=ref,normal=normal)
def wave_color(lam):
    """Approximate visible color, deliberately not photometric weighting."""
    w=float(lam)
    if w<440:r,b=(440-w)/60,1;g=0
    elif w<490:r,g,b=0,(w-440)/50,1
    elif w<510:r,g,b=0,1,(510-w)/20
    elif w<580:r,g,b=(w-510)/70,1,0
    elif w<645:r,g,b=1,(645-w)/65,0
    else:r,g,b=1,0,0
    factor=.55+.45*(w-380)/40 if w<420 else .55+.45*(750-w)/50 if w>700 else 1
    return tuple(max(0,min(1,(v*factor)**.8*.83)) for v in (r,g,b))
WAVES=np.array([380,410,440,470,500,530,560,590,620,660,700,750],float)
PURPLE="#805ca4";ORANGE="#b97527"

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        setup_math_typography(root);self.tk,self.ttk=tk,ttk;self.root=root;self.p=Params();self.updating=False;self.closed=False
        root.title('10 – Dispersion am Prisma im Vergleich zum Gitter | JG1/JG2')
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight();root.geometry(f"{min(1340,sw-32)}x{min(790,sh-46)}+10+10");root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1);self.style()
        h=tk.Frame(root,bg='#f5f7fa',padx=12,pady=8);h.grid(row=0,column=0,sticky='ew')
        tk.Label(h,text='10 – Dispersion am Prisma im Vergleich zum Gitter',font=(UI_FONT,19,'bold'),bg='#f5f7fa',fg='#203248',anchor='w').pack(fill='x')
        tk.Label(h,text='Kursstufe JG1/JG2 · Normale Dispersion und Beugung bei senkrechtem Gittereinfall',font=(UI_FONT,10),bg='#f5f7fa',fg='#536477',anchor='w').pack(fill='x')
        body=ttk.Frame(root,padding=(8,5));body.grid(row=1,column=0,sticky='nsew');body.rowconfigure(0,weight=1);body.columnconfigure(1,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,7));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        par=ttk.LabelFrame(left,text='Licht und Prisma',padding=5);par.grid(row=0,column=0,sticky='ew',pady=(0,4));par.columnconfigure(1,weight=1)
        self.vars={};self.scales={};self.entries={}
        fields=[('lam',r'$\lambda_0$ / nm'),('nref',r'$n_{550}$'),('B',r'$B$ / µm²'),('A',r'$A$ / °'),('inc',r'$i$ / °')]
        for row,(k,label) in enumerate(fields):self.field(par,row,k,label)
        self.disperse=tk.BooleanVar(value=True);self.dispcheck=ttk.Checkbutton(par,text='Dispersion einschalten',variable=self.disperse,style='Card.TCheckbutton',command=lambda:self.change('disperse',self.disperse.get()));self.dispcheck.grid(row=5,column=0,columnspan=3,sticky='w',pady=(2,0))
        MathLabel(par,text=r'$n(\lambda_0)=n_{550}+B\left(\lambda_0^{-2}-(0{,}55\,\mathrm{\mu m})^{-2}\right)$'+'\n'+r'$\lambda_0$ in µm; Cauchy-Lehrmodell, kein reales Glas.',style='Small.TLabel',color=MUTED).grid(row=6,column=0,columnspan=3,sticky='w')
        gt=ttk.LabelFrame(left,text='Gitter (senkrechter Einfall)',padding=5);gt.grid(row=1,column=0,sticky='ew',pady=(0,4));gt.columnconfigure(1,weight=1)
        self.field(gt,0,'g',r'$g$ / µm');self.field(gt,1,'m',r'$m$')
        MathLabel(gt,text=r'$g\sin\theta=m\lambda_0$'+'\nNur vorhandene Ordnungen.',style='Small.TLabel',color=MUTED).grid(row=2,column=0,columnspan=3,sticky='w')
        act=ttk.Frame(gt,style='Card.TFrame');act.grid(row=3,column=0,columnspan=3,sticky='ew',pady=2);act.columnconfigure(0,weight=1);act.columnconfigure(1,weight=1)
        self.reset_button=ttk.Button(act,text='Startwerte',command=self.reset,style='Primary.TButton');self.reset_button.grid(row=0,column=0,sticky='ew',padx=1)
        self.min_dev=ttk.Button(act,text='Prisma: Minimum (550 nm)',command=self.minimum);self.min_dev.grid(row=0,column=1,sticky='ew',padx=1)
        data=ttk.LabelFrame(left,text='Ausgewählte Wellenlänge',padding=5);data.grid(row=2,column=0,sticky='nsew',pady=(0,4));self.readout=tk.StringVar();self.angledata=tk.StringVar()
        MathLabel(data,textvariable=self.readout,style='Card.TLabel',color=NAVY).pack(anchor='w');MathLabel(data,textvariable=self.angledata,style='Small.TLabel',color=MUTED).pack(anchor='w')
        right=ttk.LabelFrame(body,text='Strahlen und Spektren im Vergleich',padding=4);right.grid(row=0,column=1,sticky='nsew');right.columnconfigure(0,weight=1);right.rowconfigure(1,weight=1)
        self.summary=tk.StringVar();self.note=tk.StringVar();self.status=tk.StringVar()
        MathLabel(right,textvariable=self.summary,style='Card.TLabel',anchor='w').grid(row=0,column=0,sticky='ew',padx=3)
        self.fig=Figure(figsize=(7,5),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.09,right=.96,bottom=.13,top=.93,wspace=.31,hspace=.50,height_ratios=(1.04,1.))
        self.axP=self.fig.add_subplot(gs[0,0]);self.axG=self.fig.add_subplot(gs[0,1]);self.axA=self.fig.add_subplot(gs[1,0]);self.axS=self.fig.add_subplot(gs[1,1])
        self.g=FigureCanvasTkAgg(self.fig,master=right);self.g.get_tk_widget().configure(width=400,height=280);self.g.get_tk_widget().grid(row=1,column=0,sticky='nsew')
        self.g.mpl_connect('button_press_event',self.chart_click)
        MathLabel(right,textvariable=self.note,style='Small.TLabel',anchor='w',color=MUTED).grid(row=2,column=0,sticky='ew',padx=3)
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(9,3),anchor='w').grid(row=2,column=0,sticky='ew')
        self.sync();self.draw();root.protocol('WM_DELETE_WINDOW',self.close)
    def style(self):
        s=self.ttk.Style(self.root);s.theme_use('clam');s.configure('.',font=(UI_FONT,10),background=BG,foreground=INK);s.configure('TFrame',background=BG);s.configure('Card.TFrame',background=WHITE);s.configure('Card.TLabel',background=WHITE,foreground=INK);s.configure('Small.TLabel',background=WHITE,foreground=MUTED);s.configure('Status.TLabel',background='#e6eef4',foreground=MUTED);s.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1);s.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12));s.configure('TButton',padding=(4,2),background='#eef4f8',foreground=INK,bordercolor='#afc2d0');s.map('TButton',background=[('active','#dcebf4')]);s.configure('Primary.TButton',background=BLUE,foreground=WHITE);s.map('Primary.TButton',background=[('active','#124a8b')]);s.configure('Card.TCheckbutton',background=WHITE,foreground=INK)
    def field(self,par,row,k,label):
        MathLabel(par,text=label,style='Card.TLabel').grid(row=row,column=0,sticky='w',padx=(0,4));v=self.tk.StringVar();self.vars[k]=v;lo,hi,_=LIMITS[k]
        sc=self.ttk.Scale(par,from_=lo,to=hi,length=100,command=lambda x,k=k:self.slider(k,x));sc.grid(row=row,column=1,sticky='ew',padx=3,pady=1);self.scales[k]=sc
        ent=self.ttk.Entry(par,width=8,textvariable=v,justify='right');ent.grid(row=row,column=2,padx=(2,0));self.entries[k]=ent
        ent.bind('<Return>',lambda _e,k=k:self.commit(k));ent.bind('<FocusOut>',lambda _e,k=k:self.commit(k));ent.bind('<Escape>',lambda _e:self.sync())
    def sync(self):
        self.updating=True
        try:
            self.disperse.set(self.p.disperse)
            for k in LIMITS:
                v=getattr(self.p,k);self.vars[k].set(entryfmt(v));self.scales[k].set(v)
            for widget in (self.scales['B'],self.entries['B']):widget.state(['!disabled'] if self.p.disperse else ['disabled'])
        finally:self.updating=False
    def change(self,k,v):
        try:
            if k=='m' and v==round(v):v=int(v)
            p=replace(self.p,**{k:v})
        except (ValueError,TypeError,OverflowError) as e:self.status.set(str(e));self.sync();return
        if p!=self.p:self.p=p;self.draw()
        self.sync()
    def slider(self,k,x):
        if self.updating:return
        lo,hi,step=LIMITS[k];self.change(k,round(min(hi,max(lo,round((float(x)-lo)/step)*step+lo)),10))
    def commit(self,k):
        if self.updating or self.entries[k].instate(['disabled']) or self.vars[k].get()==entryfmt(getattr(self.p,k)):return
        try:v=parse_entry(self.vars[k].get())
        except (ValueError,OverflowError):self.status.set('Bitte gültige Zahl eingeben.');self.sync();return
        self.change(k,v)
    def reset(self):
        self.p=Params();self.sync();self.draw()
    def minimum(self):
        x=self.p.nref*math.sin(math.radians(self.p.A)/2)
        if x>math.sin(math.radians(75))+1e-12:self.status.set('Minimum bei 550 nm liegt außerhalb des Einfallswinkelbereichs.');return
        self.change('inc',math.degrees(math.asin(min(1.,x))))
    def chart_click(self,event):
        if event.inaxes==self.axA and event.xdata is not None and event.button==1:self.change('lam',max(380.,min(750.,event.xdata)))
    def axes(self,ax,xlabel,ylabel):
        ax.set_xlabel(xlabel,labelpad=1,fontsize=9);ax.set_ylabel(ylabel,labelpad=2,fontsize=9);ax.tick_params(labelsize=8);ax.grid(True,color=GRID,lw=.7);ax.set_axisbelow(True);ax.xaxis.set_major_locator(MaxNLocator(5));ax.yaxis.set_major_locator(MaxNLocator(5));fo=FuncFormatter(lambda v,_:mathnum(v,2));ax.xaxis.set_major_formatter(fo);ax.yaxis.set_major_formatter(fo)
        for sp in ax.spines.values():sp.set_color(BORDER)
    def ray_axes(self,ax,title):
        ax.clear();ax.set_title(title,fontsize=10,color=NAVY,loc='left');ax.set_aspect('equal',adjustable='box');ax.axis('off')
    def draw(self):
        if self.closed:return
        p=self.p;n,c,lam_med,f=map(float,medium(p,p.lam));r,r2,e,delta,ok=prism_angles(p,p.lam);ga,gok=grating_angle(p,p.lam);ok=bool(ok);gok=bool(gok);color=wave_color(p.lam)
        self.current=(n,c,lam_med,f,float(r),float(r2),float(e),float(delta),ok,float(ga),gok)
        # Exact ray geometry; physical direction angles are never exaggerated.
        ax=self.axP;self.ray_axes(ax,'Prisma: zweifache Brechung')
        chosen=geometry(p,p.lam);verts=chosen['vertices'];ax.fill(verts[:,0],verts[:,1],color='#e2eef7',edgecolor=NAVY,lw=1.25,zorder=1)
        ax.plot([chosen['start'][0],0],[chosen['start'][1],0],color=MUTED,lw=3,zorder=2)
        ax.annotate('',xy=(0,0),xytext=tuple(chosen['start']),arrowprops={'arrowstyle':'->','color':MUTED,'lw':1.0},zorder=3)
        allpts=[verts,chosen['start'][None,:]]
        waves=WAVES if p.disperse and p.B>0 else np.array([p.lam])
        for w in waves:
            tr=geometry(p,w);col=wave_color(w) if p.disperse and p.B>0 else MUTED
            ax.plot([0,tr['exit'][0]],[0,tr['exit'][1]],color=col,lw=1.0,alpha=.7,zorder=3)
            ax.plot([tr['exit'][0],tr['end'][0]],[tr['exit'][1],tr['end'][1]],color=col,lw=1.1,ls='-' if tr['transmitted'] else '--',alpha=.8,zorder=3)
            allpts.append(np.array([tr['exit'],tr['end']]))
        tr=chosen
        ax.plot([0,tr['exit'][0]],[0,tr['exit'][1]],color=color,lw=2.2,zorder=4)
        ax.plot([tr['exit'][0],tr['end'][0]],[tr['exit'][1],tr['end'][1]],color=color,lw=2.2,ls='-' if ok else '--',zorder=4)
        ax.plot(*tr['exit'],'o',ms=4,color=color,zorder=5);ax.plot(0,0,'o',ms=3,color=NAVY,zorder=5)
        v=tr['normal']*.45;ax.plot([tr['exit'][0]-v[0],tr['exit'][0]+v[0]],[tr['exit'][1]-v[1],tr['exit'][1]+v[1]],color=MUTED,lw=.8,ls=':');ax.plot([-.45,.45],[0,0],color=MUTED,ls=':',lw=.8)
        ax.text(.02,.95,r'$A$ = '+mathnum(p.A,1)+'°',transform=ax.transAxes,va='top',fontsize=9,color=NAVY)
        if not ok:ax.text(.02,.05,'Totalreflexion (gestrichelt)',transform=ax.transAxes,fontsize=8,color=RED)
        allpts.append(np.array([tr['exit'],tr['end']]));arr=np.vstack(allpts);ax.set_xlim(float(arr[:,0].min())-.18,float(arr[:,0].max())+.18);ax.set_ylim(float(arr[:,1].min())-.24,float(arr[:,1].max())+.24)
        # Grating normal incidence; signed order colored, other sign faint and dashed; zero order white.
        ax=self.axG;self.ray_axes(ax,'Gitter: Normaleneinfall')
        ax.plot([0,0],[-1.45,1.45],color=NAVY,lw=3);ax.plot([-1.5,0],[0,0],color=MUTED,lw=3);ax.annotate('',xy=(0,0),xytext=(-1.5,0),arrowprops={'arrowstyle':'->','color':MUTED,'lw':1.0})
        ax.plot([0,2.1],[0,0],color='#687580',lw=3,zorder=2);ax.plot([0,2.1],[0,0],color='white',lw=1.5,zorder=3)
        ax.text(2.03,-.12,'0',fontsize=8,ha='right',color=MUTED)
        if p.m!=0:
            for w in WAVES:
                th,valid=grating_angle(p,w)
                if valid:
                    q=2.1*vec(float(th));qm=2.1*vec(-float(th));col=wave_color(w)
                    ax.plot([0,q[0]],[0,q[1]],color=col,lw=1.25,alpha=.9)
                    ax.plot([0,qm[0]],[0,qm[1]],color=col,lw=.8,ls='--',alpha=.45)
            if gok:
                q=2.1*vec(float(ga));ax.plot([0,q[0]],[0,q[1]],color=color,lw=2.2);ax.plot(*q,'o',color=color,ms=4)
            ax.text(.02,.95,r'$m$ = '+str(p.m),transform=ax.transAxes,va='top',fontsize=9,color=NAVY)
            ax.text(.02,.05,'Gegenordnung gestrichelt',transform=ax.transAxes,fontsize=8,color=MUTED)
        else:ax.text(.02,.95,'0. Ordnung: unzerlegt',transform=ax.transAxes,va='top',fontsize=9,color=NAVY)
        ax.set_xlim(-1.6,2.3);ax.set_ylim(-2.2,2.2)
        # Angular comparison over common wavelength scale.
        ax=self.axA;ax.clear();self.axes(ax,r'$\lambda_0$ / nm','Ablenkwinkel / °');ax.set_title('Ablenkwinkel über Wellenlänge',fontsize=10,color=NAVY,loc='left')
        ls=np.linspace(380,750,741);pr=prism_angles(p,ls);gtheta,gv=grating_angle(p,ls);pd=np.abs(degrees(pr[3]));gd=np.abs(degrees(gtheta))
        ax.plot(ls,pd,color=PURPLE,lw=1.9,label='Prisma');ax.plot(ls,gd,color=BLUE,lw=1.9,label='Gitter');ax.axvline(p.lam,color=MUTED,lw=.8,ls=':')
        if ok:ax.plot(p.lam,abs(degrees(delta)),'o',color=color,ms=5,mec=PURPLE)
        if gok:ax.plot(p.lam,abs(degrees(ga)),'s',color=color,ms=4,mec=BLUE)
        ax.set_xlim(380,750);finite=np.concatenate((pd[np.isfinite(pd)],gd[np.isfinite(gd)]));upper=max(5.,float(finite.max())*1.1 if finite.size else 5.);ax.set_ylim(0,upper)
        ax.legend(loc='best',fontsize=8,framealpha=.9)
        # Color order on same angle scale; wavelength colors are equally weighted symbols, not intensity.
        ax=self.axS;ax.clear();self.axes(ax,'Ablenkwinkel / °','');ax.set_title('Spektren · gleiche Winkelskala',fontsize=10,color=NAVY,loc='left')
        ax.set_ylim(-.45,1.45);ax.set_yticks([0,1],['Gitter','Prisma']);ax.set_xlim(0,upper)
        l_dense=np.linspace(380,750,100);pr_dense=prism_angles(p,l_dense);g_dense,gg=grating_angle(p,l_dense)
        if p.disperse and p.B>0:
            for w,x,v in zip(l_dense,abs(degrees(pr_dense[3])),pr_dense[4]):
                if v:ax.plot(x,1,'|',color=wave_color(w),ms=19,mew=1.4)
        elif np.any(pr_dense[4]):ax.plot(abs(degrees(pr_dense[3][pr_dense[4]][0])),1,'o',mfc='white',mec=MUTED,ms=8)
        if p.m==0:ax.plot(0,0,'o',mfc='white',mec=MUTED,ms=8)
        else:
            for w,x,v in zip(l_dense,abs(degrees(g_dense)),gg):
                if v:ax.plot(x,0,'|',color=wave_color(w),ms=19,mew=1.4)
        if ok:ax.plot(abs(degrees(delta)),1.18,'v',color=color,ms=5)
        if gok:ax.plot(abs(degrees(ga)),.18,'v',color=color,ms=5)
        self.readout.set(r'$n$ = '+mathnum(n,4)+'  |  '+r'$\lambda_\mathrm{Glas}$ = '+mathnum(lam_med,2)+' nm\n'+r'$f$ = '+mathnum(f/1e12,2)+' THz (unverändert)\n'+r'$c_\mathrm{Glas}$ = '+mathnum(c/1e6,2)+' · '+r'$10^6$'+' m/s')
        self.angledata.set(r'$r_1$ = '+mathnum(float(degrees(r)),2)+'°  |  '+r'$r_2$ = '+mathnum(float(degrees(r2)),2)+'°  |  '+(r'$e$ = '+mathnum(float(degrees(e)),2)+'°' if ok else 'Totalreflexion')+'\n'+(r'$\delta$ = '+mathnum(float(degrees(delta)),2)+'°  |  ' if ok else '')+(r'$\theta$ = '+mathnum(float(degrees(ga)),2)+'°' if gok else 'Gitterordnung nicht vorhanden'))
        prspan=float(np.ptp(pd[np.isfinite(pd)])) if np.any(np.isfinite(pd)) else float('nan');gspan=float(np.ptp(gd[np.isfinite(gd)])) if np.any(np.isfinite(gd)) else float('nan')
        self.summary.set(r'$\Delta|\delta|$ = '+mathnum(prspan,2)+'° (Prisma)  |  '+r'$\Delta|\theta|$ = '+mathnum(gspan,2)+'° (Gitter); vorhandene Farben')
        prnote='Prisma: blau stärker, falls Austritt.' if p.disperse and p.B>0 else 'Prisma: keine spektrale Trennung.'
        gnote='Gitter: rot stärker, falls Ordnung vorhanden.' if p.m!=0 else 'Gitter: 0. Ordnung unzerlegt.'
        self.note.set(prnote+' '+gnote+'\nDreieck: ausgewählte Wellenlänge. Winkelbetrag, keine Helligkeit.')
        if not ok:self.status.set('Totalreflexion am ersten Austrittsversuch; kein austretender Strahl an dieser Fläche.')
        elif not gok:self.status.set('Ausgewählte Farbe: Gitterordnung nicht vorhanden; kein reeller Winkel.')
        elif not p.disperse or p.B==0:self.status.set('Konstante Brechzahl: Prisma lenkt ab, zerlegt weißes Licht aber nicht.')
        elif p.m==0:self.status.set('Gitter: 0. Ordnung bleibt unzerlegt (weißes einfallendes Licht).')
        else:self.status.set('Prisma und Gitter: unterschiedliche physikalische Ursachen der spektralen Trennung.')
        self.g.draw_idle()
    def close(self):self.closed=True;self.root.destroy()

class ModelTests(unittest.TestCase):
    def test_dispersion(self):
        p=Params();self.assertAlmostEqual(float(n_of(p,550)),p.nref,13);self.assertGreater(float(n_of(p,400)),float(n_of(p,700)));self.assertGreater(float(prism_angles(p,400)[3]),float(prism_angles(p,700)[3]))
    def test_const(self):
        p=replace(Params(),disperse=False);np.testing.assert_allclose(n_of(p,[380,550,750]),p.nref);np.testing.assert_allclose(prism_angles(p,[380,550,750])[3],prism_angles(p,550)[3])
    def test_snell(self):
        p=Params();r,r2,e,delta,ok=prism_angles(p,550);n=n_of(p,550);self.assertTrue(ok);self.assertAlmostEqual(math.sin(math.radians(p.inc)),n*math.sin(r),12);self.assertAlmostEqual(n*math.sin(r2),math.sin(e),12)
    def test_tir(self):
        p=replace(Params(),A=65,inc=0);r,r2,e,delta,ok=prism_angles(p,550);self.assertFalse(ok);self.assertTrue(math.isnan(e));tr=geometry(p,550);self.assertFalse(tr['transmitted'])
    def test_grating(self):
        p=Params();a,ok=grating_angle(p,[400,700]);self.assertTrue(np.all(ok));self.assertGreater(a[1],a[0]);np.testing.assert_allclose(grating_angle(replace(p,m=-1),[400,700])[0],-a);self.assertEqual(float(grating_angle(replace(p,m=0),750)[0]),0.)
    def test_medium(self):
        p=Params();n,c,w,f=medium(p,550);self.assertAlmostEqual(c*n,C0,6);self.assertAlmostEqual(w*n,550,12);self.assertAlmostEqual(c/(w*1e-9)/f,1,12)
def main():
    if '--test' in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
if __name__=='__main__':main()
