#!/usr/bin/env python3
"""06 – Wellenoptik, Fermat und Cornu-Spirale, JG1/JG2.
Start: python cornu_fermat.py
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

C0=299792458.;W_REF=12.
MODES=('Direkter Weg durch ein Fenster','Reflexion an ebener Fläche','Brechung an einer Grenzfläche')
LIMITS={'a':(2.,15.,.25),'b':(2.,15.,.25),'yq':(-5.,5.,.1),'yz':(-5.,5.,.1),'center':(-6.,6.,.1),'width':(.2,12.,.1),'lam':(.05,1.,.01),'N':(81,1001,20),'n1':(1.,2.,.05),'n2':(1.,2.5,.05)}
@dataclass(frozen=True)
class Params:
    a:float=6.
    b:float=8.
    yq:float=-2.
    yz:float=3.
    center:float=0.
    width:float=10.
    lam:float=.15
    N:int=501
    n1:float=1.
    n2:float=1.5
    mode:int=0
    def __post_init__(self):
        for k,(lo,hi,_) in LIMITS.items():
            n=getattr(self,k)
            if not math.isfinite(n) or not lo<=n<=hi:raise ValueError(f"{k}: zulässig {fmt(lo)} bis {fmt(hi)}.")
        if self.N!=round(self.N):raise ValueError('Stützstellenzahl muss ganzzahlig sein.')
        if self.mode not in range(3):raise ValueError('Ungültiger Modus.')
    @property
    def media(self):return (self.n1,self.n2) if self.mode==2 else (1.,1.)
    @property
    def left(self):return self.center-self.width/2
    @property
    def right(self):return self.center+self.width/2
    @property
    def zx(self):return -self.b if self.mode==1 else self.b
def lengths(p,y):
    y=np.asarray(y,dtype=float);return np.hypot(p.a,y-p.yq),np.hypot(p.b,y-p.yz)
def optical_length(p,y):
    l1,l2=lengths(p,y);n1,n2=p.media;return n1*l1+n2*l2
def gradient(p,y):
    l1,l2=lengths(p,y);n1,n2=p.media;return n1*(y-p.yq)/l1+n2*(y-p.yz)/l2
def stationary(p):
    if p.mode!=2 or p.n1==p.n2:return p.yq+p.a/(p.a+p.b)*(p.yz-p.yq)
    lo,hi=sorted((p.yq,p.yz))
    if lo==hi:return lo
    for _ in range(65):
        mid=(lo+hi)/2
        if gradient(p,mid)>0:hi=mid
        else:lo=mid
    return (lo+hi)/2
def delta_length(p,y,y0=None):
    """cm; stable difference of optical lengths via rationalized hypot differences."""
    y=np.asarray(y,dtype=float);y0=stationary(p) if y0 is None else y0;n1,n2=p.media
    l1,l2=lengths(p,y);r1,r2=lengths(p,y0)
    d=y-y0
    return np.maximum(0.,d*(n1*(y+y0-2*p.yq)/(l1+r1)+n2*(y+y0-2*p.yz)/(l2+r2)))
def angles(p,y):
    n1,n2=p.media;al=math.atan2(y-p.yq,p.a);be=math.atan2(p.yz-y,p.b)
    return al,be,n1*math.sin(al),n2*math.sin(be)
def paths(p):
    y0=stationary(p);dy=p.width/p.N;y=p.left+(np.arange(p.N)+.5)*dy
    dl=delta_length(p,y,y0);phase=2*PI*dl/p.lam
    weights=np.full(int(p.N),dy/W_REF);z=weights*np.exp(1j*phase)
    cumulative=np.concatenate(([0j],np.cumsum(z)));return y0,y,dl,phase,z,cumulative
def gap_bound(p):
    # derivative monotonic; gives a rigorous upper bound on the phase step on this aperture.
    return 2*PI*p.width/p.N/p.lam*max(abs(float(gradient(p,p.left))),abs(float(gradient(p,p.right))))
def aperture_contains(p,y):return p.left-1e-12<=y<=p.right+1e-12
def phase_delay_ps(dl):return np.asarray(dl)*.01/C0*1e12

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        setup_math_typography(root);self.tk,self.ttk=tk,ttk;self.root=root;self.p=Params();self.updating=False;self.closed=False;self.progress=1.;self.running=False;self.last=time.monotonic();self.lastdraw=0.
        root.title('06 – Wellenoptik, Fermat und Cornu-Spirale | JG1/JG2')
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight();root.geometry(f"{min(1340,sw-32)}x{min(790,sh-46)}+10+10");root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        self.style();h=tk.Frame(root,bg='#f5f7fa',padx=12,pady=8);h.grid(row=0,column=0,sticky='ew')
        tk.Label(h,text='06 – Wellenoptik, Fermat und Cornu-Spirale',font=(UI_FONT,19,'bold'),bg='#f5f7fa',fg='#203248',anchor='w').pack(fill='x')
        tk.Label(h,text='Kursstufe JG1/JG2 · Stationärer optischer Weg und Interferenz vieler Wege',font=(UI_FONT,10),bg='#f5f7fa',fg='#536477',anchor='w').pack(fill='x')
        body=ttk.Frame(root,padding=(8,5));body.grid(row=1,column=0,sticky='nsew');body.rowconfigure(0,weight=1);body.columnconfigure(1,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,7));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        par=ttk.LabelFrame(left,text='Geometrie und Welle (Lehrmodell)',padding=5);par.grid(row=0,column=0,sticky='ew',pady=(0,4));par.columnconfigure(1,weight=1)
        self.mode=tk.StringVar(value=MODES[0]);ttk.Label(par,text='Modus',style='Card.TLabel').grid(row=0,column=0,sticky='w')
        self.modebox=ttk.Combobox(par,textvariable=self.mode,values=MODES,state='readonly',width=27);self.modebox.grid(row=0,column=1,columnspan=2,sticky='ew');self.modebox.bind('<<ComboboxSelected>>',lambda _:self.change('mode',MODES.index(self.mode.get())))
        fields=[('a',r'$a$ / cm'),('b',r'$b$ / cm'),('yq',r'$y_\mathrm{Q}$ / cm'),('yz',r'$y_\mathrm{Z}$ / cm'),('center',r'$y_\mathrm{M}$ / cm'),('width',r'$w$ / cm'),('lam',r'$\lambda_0$ / cm'),('N',r'$N$'),('n1',r'$n_1$'),('n2',r'$n_2$')]
        self.vars={};self.scales={};self.entries={};self.labels={}
        for row,(k,label) in enumerate(fields,1):
            lab=MathLabel(par,text=label,style='Card.TLabel');lab.grid(row=row,column=0,sticky='w',padx=(0,4));self.labels[k]=lab
            v=tk.StringVar();self.vars[k]=v;lo,hi,_=LIMITS[k]
            sc=ttk.Scale(par,from_=lo,to=hi,length=100,command=lambda x,k=k:self.slider(k,x));sc.grid(row=row,column=1,sticky='ew',padx=3,pady=1);self.scales[k]=sc
            ent=ttk.Entry(par,width=8,textvariable=v,justify='right');ent.grid(row=row,column=2,padx=(2,0));self.entries[k]=ent
            ent.bind('<Return>',lambda _e,k=k:self.commit(k));ent.bind('<FocusOut>',lambda _e,k=k:self.commit(k));ent.bind('<Escape>',lambda _e:self.sync())
        self.align=ttk.Button(par,text='Fenster um Fermat-Punkt zentrieren',command=self.center_fermat);self.align.grid(row=11,column=0,columnspan=3,sticky='ew',pady=2)
        act=ttk.LabelFrame(left,text='Zeigeraddition',padding=5);act.grid(row=1,column=0,sticky='ew',pady=(0,4));act.columnconfigure(1,weight=1)
        ttk.Label(act,text='Aufbau / %',style='Card.TLabel').grid(row=0,column=0,sticky='w')
        self.progressvar=tk.StringVar(value='100');self.progressscale=ttk.Scale(act,from_=0,to=100,command=self.change_progress);self.progressscale.grid(row=0,column=1,sticky='ew',padx=3);self.progressentry=ttk.Entry(act,width=8,textvariable=self.progressvar,justify='right');self.progressentry.grid(row=0,column=2);self.progressentry.bind('<Return>',lambda _:self.commit_progress());self.progressentry.bind('<FocusOut>',lambda _:self.commit_progress())
        row=ttk.Frame(act,style='Card.TFrame');row.grid(row=1,column=0,columnspan=3,sticky='ew',pady=3)
        for i in range(3):row.columnconfigure(i,weight=1)
        self.play=ttk.Button(row,text='Aufbauen',command=self.toggle,style='Primary.TButton');self.play.grid(row=0,column=0,sticky='ew',padx=1)
        self.full=ttk.Button(row,text='Vollständig',command=lambda:self.set_progress(1.));self.full.grid(row=0,column=1,sticky='ew',padx=1)
        self.reset_button=ttk.Button(row,text='Startwerte',command=self.reset);self.reset_button.grid(row=0,column=2,sticky='ew',padx=1)
        desc=ttk.LabelFrame(left,text='Modell und Normierung',padding=5);desc.grid(row=2,column=0,sticky='nsew')
        MathLabel(desc,text=r'$\ell=n_1L_1+n_2L_2$'+'\n'+r'$\Delta\varphi=2\pi(\ell-\ell_\mathrm{F})/\lambda_0$'+'\n'+r'$\Delta y=w/N$;  gleiche Zeigergewichte.'+'\n'+r'Norm: $\Delta y/(12\,\mathrm{cm})$ je Zeiger.'+'\nGold: Bereich; keine absolute Helligkeit.',style='Small.TLabel',color=MUTED).pack(anchor='w')
        right=ttk.LabelFrame(body,text='Wege, Laufzeiten und Zeigersumme',padding=4);right.grid(row=0,column=1,sticky='nsew');right.columnconfigure(0,weight=1);right.rowconfigure(2,weight=1)
        self.readout=tk.StringVar();self.law=tk.StringVar();self.note=tk.StringVar();self.status=tk.StringVar(value='Fermat-Punkt ist im Fenster; benachbarte Wege sind nahezu gleichphasig.')
        MathLabel(right,textvariable=self.readout,style='Card.TLabel',anchor='w').grid(row=0,column=0,sticky='ew',padx=3)
        MathLabel(right,textvariable=self.law,style='Small.TLabel',anchor='w',color=MUTED).grid(row=1,column=0,sticky='ew',padx=3)
        self.fig=Figure(figsize=(7,5),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.085,right=.90,bottom=.12,top=.93,wspace=.36,hspace=.48,height_ratios=(1.,1.38))
        self.axG=self.fig.add_subplot(gs[0,0]);self.axP=self.fig.add_subplot(gs[0,1]);self.axC=self.fig.add_subplot(gs[1,:]);self.axTime=self.axP.twinx()
        self.g=FigureCanvasTkAgg(self.fig,master=right);self.g.get_tk_widget().configure(width=400,height=280);self.g.get_tk_widget().grid(row=2,column=0,sticky='nsew')
        self.g.mpl_connect('button_press_event',self.chart_click)
        MathLabel(right,textvariable=self.note,style='Small.TLabel',anchor='w',color=MUTED).grid(row=3,column=0,sticky='ew',padx=3)
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(9,3),anchor='w').grid(row=2,column=0,sticky='ew')
        self.sync();self.draw();root.protocol('WM_DELETE_WINDOW',self.close);self.after_id=root.after(180,self.tick)
    def style(self):
        s=self.ttk.Style(self.root);s.theme_use('clam');s.configure('.',font=(UI_FONT,10),background=BG,foreground=INK)
        s.configure('TFrame',background=BG);s.configure('Card.TFrame',background=WHITE);s.configure('Card.TLabel',background=WHITE,foreground=INK);s.configure('Small.TLabel',background=WHITE,foreground=MUTED);s.configure('Status.TLabel',background='#e6eef4',foreground=MUTED)
        s.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1);s.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12));s.configure('TButton',padding=(4,2),background='#eef4f8',foreground=INK,bordercolor='#afc2d0');s.map('TButton',background=[('active','#dcebf4')]);s.configure('Primary.TButton',background=BLUE,foreground=WHITE);s.map('Primary.TButton',background=[('active','#124a8b')])
    def sync(self):
        self.updating=True
        try:
            self.mode.set(MODES[self.p.mode])
            for k in LIMITS:
                v=getattr(self.p,k);self.vars[k].set(entryfmt(v));self.scales[k].set(v)
                hidden=k in ('n1','n2') and self.p.mode!=2
                for widget in (self.labels[k],self.entries[k],self.scales[k]):
                    if hidden:widget.grid_remove()
                    else:widget.grid()
            self.progressvar.set(fmt(self.progress*100,1));self.progressscale.set(self.progress*100)
        finally:self.updating=False
        self.play.configure(text='Pause' if self.running else 'Aufbauen')
    def change(self,k,v):
        try:
            if k=='N' and v==round(v):v=int(v)
            p=replace(self.p,**{k:v})
        except (ValueError,TypeError,OverflowError) as e:self.status.set(str(e));self.sync();return
        if p!=self.p:self.p=p;self.running=False;self.progress=1.;self.draw()
        self.sync()
    def slider(self,k,x):
        if self.updating:return
        lo,hi,step=LIMITS[k];self.change(k,round(min(hi,max(lo,round((float(x)-lo)/step)*step+lo)),10))
    def commit(self,k):
        if self.updating or self.vars[k].get()==entryfmt(getattr(self.p,k)):return
        try:v=parse_entry(self.vars[k].get())
        except (ValueError,OverflowError):self.status.set('Bitte gültige Zahl eingeben.');self.sync();return
        self.change(k,v)
    def center_fermat(self):self.change('center',stationary(self.p))
    def set_progress(self,v):
        self.running=False;self.progress=max(0.,min(1.,float(v)));self.sync();self.draw()
    def change_progress(self,x):
        if not self.updating:self.set_progress(float(x)/100.)
    def commit_progress(self):
        if self.updating or self.progressvar.get()==fmt(self.progress*100,1):return
        try:v=parse_entry(self.progressvar.get());assert math.isfinite(v) and 0<=v<=100
        except (ValueError,OverflowError,AssertionError):self.status.set('Aufbau: Zahl von 0 bis 100 eingeben.');self.sync();return
        self.set_progress(v/100.)
    def toggle(self):
        if self.running:self.running=False
        else:
            if self.progress>=1:self.progress=0.
            self.running=True;self.last=time.monotonic()
        self.sync();self.draw()
    def reset(self):
        self.p=Params();self.running=False;self.progress=1.;self.sync();self.draw()
    def chart_click(self,event):
        if event.inaxes==self.axG and event.xdata is not None and event.ydata is not None and event.button==1 and abs(event.xdata)<=.45:
            self.change('center',max(-6.,min(6.,event.ydata)))
    def axes(self,ax,xlabel,ylabel):
        ax.set_xlabel(xlabel,labelpad=1,fontsize=9);ax.set_ylabel(ylabel,labelpad=2,fontsize=9);ax.tick_params(labelsize=8);ax.grid(True,color=GRID,lw=.7);ax.set_axisbelow(True)
        ax.xaxis.set_major_locator(MaxNLocator(5));ax.yaxis.set_major_locator(MaxNLocator(5));fo=FuncFormatter(lambda v,_:mathnum(v,2));ax.xaxis.set_major_formatter(fo);ax.yaxis.set_major_formatter(fo)
        for sp in ax.spines.values():sp.set_color(BORDER)
    def draw(self):
        if self.closed:return
        p=self.p;y0,y,dl,ph,z,cum=paths(p);count=min(p.N,max(0,int(round(self.progress*p.N))));result=cum[count];full=cum[-1];inside=aperture_contains(p,y0)
        self.current=(y0,y,dl,ph,z,cum,count)
        # Plan view, same coordinate scale for both axes.
        g=self.axG;g.clear();self.axes(g,r'$x$ / cm',r'$y$ / cm');g.set_title('Geometrie der Wege',fontsize=10,color=NAVY,loc='left')
        ymin=min(p.yq,p.yz,p.left,p.right,y0)-.7;ymax=max(p.yq,p.yz,p.left,p.right,y0)+.7
        xmin=min(-p.a,p.zx,0)-1.;xmax=max(-p.a,p.zx,0)+1.
        if p.mode==1:xmax=max(xmax,2.)
        g.set_xlim(xmin,xmax);g.set_ylim(ymin,ymax);g.set_aspect('equal',adjustable='box')
        if p.mode==2:g.axvspan(xmin,0,color='#dcebf6',alpha=.5);g.axvspan(0,xmax,color='#f5e5ce',alpha=.55)
        g.plot([0,0],[ymin,p.left],color=MUTED,lw=3);g.plot([0,0],[p.right,ymax],color=MUTED,lw=3);g.plot([0,0],[p.left,p.right],color='#e5b24e',lw=3)
        # Uniform selection of paths for legible geometry; sum always includes all N.
        for yi in y[np.linspace(0,len(y)-1,min(17,len(y)),dtype=int)]:
            g.plot([-p.a,0,p.zx],[p.yq,yi,p.yz],color='#8b9daf',lw=.65,alpha=.72)
        g.plot([-p.a,0,p.zx],[p.yq,y0,p.yz],color=GREEN,lw=2.2,ls='-' if inside else '--',label='Fermat-Weg' if inside else 'Fermat-Weg (gesperrt)')
        # Exact same midpoint index as the last included summand of the Cornu chain.
        # At zero contributions no path is selected; at full construction the last remains.
        if count:
            yi=float(y[count-1])
            g.plot([-p.a,0,p.zx],[p.yq,yi,p.yz],color=PURPLE,lw=2.8,zorder=4,label='Aktueller Weg')
            g.plot(0,yi,'D',color=PURPLE,ms=5,zorder=5,label='Aktuelle Stützstelle')
        g.plot([-p.a,p.zx],[p.yq,p.yz],'o',color=NAVY,ms=5,zorder=6);g.annotate('Q',(-p.a,p.yq),xytext=(0,7),textcoords='offset points',ha='center',color=NAVY,fontsize=9);g.annotate('Z',(p.zx,p.yz),xytext=(0,7),textcoords='offset points',ha='center',color=NAVY,fontsize=9);g.plot(0,y0,'o',color=GREEN,ms=5)
        # Relative optical path and equivalent time delay (same ordinate).
        a=self.axP;a.clear();self.axTime.clear();self.axes(a,r'$y$ / cm',r'$\Delta\varphi/(2\pi)$');a.set_title('Laufzeit- und Phasendifferenz',fontsize=10,color=NAVY,loc='left')
        yy=np.linspace(min(p.left,y0),max(p.right,y0),801);rel=delta_length(p,yy,y0)/p.lam;a.plot(yy,rel,color=BLUE,lw=1.65,label='relativer optischer Weg')
        a.axvspan(p.left,p.right,color='#f8edd4',alpha=.7);a.axvline(y0,color=GREEN,ls='--',lw=1);a.plot([y0],[0],'o',color=GREEN,ms=4)
        a.set_xlim(yy[0]-.03*p.width,yy[-1]+.03*p.width);maxy=max(.05,float(rel.max())*1.08);a.set_ylim(0,maxy)
        if count:a.plot(y[count-1],dl[count-1]/p.lam,'D',color=PURPLE,ms=5,zorder=5,label='Aktuelle Stützstelle')
        tmax=phase_delay_ps(maxy*p.lam);self.axTime.set_ylim(0,float(tmax));self.axTime.yaxis.set_label_position('right');self.axTime.yaxis.tick_right();self.axTime.set_ylabel(r'$\Delta t$ / ps',fontsize=9,labelpad=2);self.axTime.yaxis.set_major_locator(MaxNLocator(4));self.axTime.yaxis.set_major_formatter(FuncFormatter(lambda v,_:mathnum(v,2)));self.axTime.tick_params(labelsize=8);self.axTime.patch.set_visible(False);self.axTime.spines['right'].set_color(BORDER)
        c=self.axC;c.clear();self.axes(c,r'$\mathrm{Re}(Z)$',r'$\mathrm{Im}(Z)$');c.set_title('Cornu-artige Zeigerkette (normiert)',fontsize=10,color=NAVY,loc='left')
        # Full trajectory determines equal fixed spatial scale throughout construction.
        pad=max(.008,.1*max(np.ptp(cum.real),np.ptp(cum.imag),abs(full)));rx=float(np.min(cum.real));sx=float(np.max(cum.real));ry=float(np.min(cum.imag));sy=float(np.max(cum.imag))
        # Expand only the displayed axis range to match the available rectangular panel.
        bb=c.get_position(original=True);ratio=(self.fig.get_figwidth()*bb.width)/(self.fig.get_figheight()*bb.height)
        xmid=(rx+sx)/2;ymid=(ry+sy)/2;dx=sx-rx+2*pad;dy=sy-ry+2*pad
        if dx/dy<ratio:dx=dy*ratio
        else:dy=dx/ratio
        c.set_xlim(xmid-dx/2,xmid+dx/2);c.set_ylim(ymid-dy/2,ymid+dy/2);c.set_aspect('equal',adjustable='box')
        c.axhline(0,color=MUTED,lw=.7);c.axvline(0,color=MUTED,lw=.7)
        c.plot(cum[:count+1].real,cum[:count+1].imag,color=PURPLE,lw=1.35,label='Zeigerkette')
        if count:
            fidx=int(np.argmin(abs(y-y0)))
            if inside and fidx<count:c.plot(cum[fidx+1].real,cum[fidx+1].imag,'o',color=GREEN,ms=5,label='Fermat-Nähe')
            # The last individual contribution is also emphasized on the chain.
            # Its length and direction are the actual complex difference, not a rescaled arrow.
            prev=cum[count-1]
            c.plot([prev.real,result.real],[prev.imag,result.imag],color=PURPLE,lw=3.0,zorder=7,label='Aktueller Zeiger')
            c.annotate('',xy=(result.real,result.imag),xytext=(0,0),arrowprops=dict(arrowstyle='->',color=RED,lw=1.8))
            c.plot(result.real,result.imag,'o',color=RED,ms=4,label='Resultierende')
        c.plot(0,0,'o',ms=3,color=NAVY)
        al,be,s1,s2=angles(p,y0);self.readout.set(r'$y_\mathrm{F}$ = '+mathnum(y0,3)+' cm  |  '+r'$\ell_\mathrm{F}$ = '+mathnum(float(optical_length(p,y0)),3)+' cm  |  '+r'$t_\mathrm{F}$ = '+mathnum(float(phase_delay_ps(optical_length(p,y0))),2)+' ps')
        modeword='Reflexion' if p.mode==1 else 'Brechung' if p.mode==2 else 'Geradliniger Weg'
        self.law.set(modeword+r':  $\alpha$ = '+mathnum(math.degrees(abs(al)),2)+'°  |  '+r'$\beta$ = '+mathnum(math.degrees(abs(be)),2)+'°  |  '+r'$n_1\sin\alpha$ = '+mathnum(abs(s1),3)+'  ;  '+r'$n_2\sin\beta$ = '+mathnum(abs(s2),3))
        self.note.set(r'Zeiger: '+str(count)+'/'+str(p.N)+'  |  '+r'$y_i$ = '+(mathnum(float(y[count-1]),3)+' cm' if count else '—')+'  |  '+r'$|Z|$ = '+mathnum(abs(result),4)+'  |  '+r'$|Z|^2$ = '+mathnum(abs(result)**2,5)+' (normiert)\n'+('Grün: Fermat-Weg frei.' if inside else 'Fermat-Weg gesperrt (gestrichelt).')+'  |  Violett: aktueller Weg/Kette; rot: Summe.')
        gap=gap_bound(p)
        if gap>PI/2:self.status.set('Phasenabtastung zu grob: Stützstellenzahl erhöhen oder Fenster verkleinern. Ergebnis nur diskret.')
        else:self.status.set('Fermat: stationärer optischer Weg (hier Minimum). Keine absolute Intensität; gleich gewichtete Wege.')
        self.g.draw_idle()
    def tick(self):
        if self.closed:return
        if self.running:
            now=time.monotonic();self.progress=min(1.,self.progress+min(now-self.last,.25)/3.);self.last=now
            if self.progress>=1:self.running=False
            self.sync();self.draw()
        self.after_id=self.root.after(180,self.tick)
    def close(self):
        self.closed=True
        if self.after_id is not None:
            try:self.root.after_cancel(self.after_id)
            except Exception:pass
        self.root.destroy()

class ModelTests(unittest.TestCase):
    def test_equal_media(self):
        for mode in (0,1,2):
            p=replace(Params(),mode=mode,n2=1)
            self.assertAlmostEqual(stationary(p),p.yq+p.a/(p.a+p.b)*(p.yz-p.yq),12)
            self.assertAlmostEqual(float(optical_length(p,stationary(p))),math.hypot(p.a+p.b,p.yz-p.yq),12)
    def test_snell(self):
        for a,b,n1,n2 in ((3,8,1,1.5),(10,2,2,1),(4,9,1.25,2.4)):
            p=replace(Params(),mode=2,a=a,b=b,n1=n1,n2=n2);y=stationary(p);_,_,s1,s2=angles(p,y);self.assertAlmostEqual(s1,s2,12)
    def test_delta(self):
        for mode in range(3):
            p=replace(Params(),mode=mode);y0=stationary(p);y=np.linspace(-9,9,311)
            np.testing.assert_allclose(delta_length(p,y,y0),optical_length(p,y)-optical_length(p,y0),atol=2e-14)
            self.assertEqual(float(delta_length(p,y0,y0)),0.)
    def test_weights(self):
        p=Params();y0,y,dl,ph,z,c=paths(p);self.assertEqual(len(y),p.N);self.assertEqual(len(c),p.N+1)
        self.assertAlmostEqual(float(abs(z).sum()),p.width/W_REF,13);self.assertLessEqual(abs(c[-1]),p.width/W_REF+1e-13)
    def test_delay(self):self.assertAlmostEqual(float(phase_delay_ps(1)),1e10/C0,12)
    def test_gap(self):
        p=replace(Params(),width=12.,N=81,lam=.05,a=2.,b=2.,center=6.);y0,y,dl,ph,z,c=paths(p);self.assertGreater(gap_bound(p),PI/2);self.assertLessEqual(float(np.max(abs(np.diff(ph)))),gap_bound(p)+1e-12)
def main():
    if '--test' in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
if __name__=='__main__':main()
