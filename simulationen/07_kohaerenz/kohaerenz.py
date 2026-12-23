#!/usr/bin/env python3
"""07 – Räumliche und zeitliche Kohärenz des Lichts.
Python 3, NumPy, Matplotlib, Tkinter, Pillow. Eigenständig, ohne Internet.
"""
from __future__ import annotations
import math,time
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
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


NAVY="#203248";INK="#253946";BG="#f5f7fa";MUTED="#536477";GRID="#dce4ec"
BLUE="#1759a7";RED="#b6383d";GREEN="#16805d";ORANGE="#b56c18";PURPLE="#805ca4"
def fmt(v,n=3):
    v=float(v)
    if abs(v)<0.5*10**(-n):v=0.
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")
def spatial_gamma(lam_nm,d_mm,a_m,s_mm):
    return float(np.sinc(d_mm*s_mm/(lam_nm*1e-3*a_m)))
def patterns(x_mm,source_mm,lam_nm,d_mm,a_m,L_m):
    # x and source have same positive direction. Relative path to upper
    # slit changes by -d*x/L -d*source/a; cos is even.
    return 1+np.cos(2*np.pi*d_mm/(lam_nm*1e-3)*(np.asarray(x_mm)/L_m+np.asarray(source_mm)/a_m))
def spatial_mean(x_mm,lam_nm,d_mm,a_m,s_mm,L_m):
    return 1+spatial_gamma(lam_nm,d_mm,a_m,s_mm)*np.cos(2*np.pi*d_mm*np.asarray(x_mm)/(lam_nm*1e-3*L_m))
def active_source(s_mm,clock):
    """Sample three source points; the analytic mean remains continuous."""
    i=1 if s_mm==0 else int(math.floor(clock))%3
    return i,(-s_mm/2,0.,s_mm/2)[i],clock%1.
def source_phase(lam_nm,d_mm,a_m,q_mm):
    return 2*math.pi*d_mm*q_mm/(lam_nm*1e-3*a_m)
def sample_packet(lc_um,delta_um,clock):
    end=max(lc_um+delta_um,2*lc_um)*1.05
    pos=(clock%1.)*end
    return pos,0<=pos<=lc_um,delta_um<=pos<=delta_um+lc_um
def temporal_gamma(delta_um,lc_um):
    return max(0.,1.-abs(delta_um)/lc_um)
def temporal_mean(phase_rad,delta_um,lc_um,lam_nm):
    return 1+temporal_gamma(delta_um,lc_um)*np.cos(np.asarray(phase_rad)+2*np.pi*delta_um/(lam_nm*1e-3))
SPATIAL=[("lam",r"$\lambda$ / nm",400,750,5,550),("d",r"$d$ / mm",.1,1,.01,.3),("a",r"$a$ / m",.5,3,.05,1),
         ("s",r"$s$ / mm",0,6,.01,.55),("L",r"$L$ / m",.5,3,.05,1.5)]
TEMPORAL=[("lam",r"$\lambda$ / nm",400,750,5,550),("lc",r"$l_\mathrm{c}$ / µm",2,30,.1,10),
          ("delta",r"$\Delta$ / µm",0,60,.01,4)]
SPEED=("speed","Tempo / ×",.25,3,.25,1)
COLORS=[BLUE,ORANGE,PURPLE]
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.tk=tk;self.ttk=ttk;setup_math_typography(root)
        root.title("07 – Räumliche und zeitliche Kohärenz des Lichts");root.geometry("1326x722");root.minsize(1000,690);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam");sty.configure(".",font=(UI_FONT,10),foreground=INK)
        for k in ("TFrame","TLabel","TLabelframe","TCheckbutton","TRadiobutton"):sty.configure(k,background=BG)
        sty.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground=NAVY,background=BG)
        sty.configure("Sub.TLabel",font=(UI_FONT,10),foreground=MUTED)
        ttk.Label(root,text="07 – Räumliche und zeitliche Kohärenz des Lichts",font=(UI_FONT,19,"bold"),foreground=NAVY).pack(anchor="w",padx=12,pady=(5,0))
        self.explain=tk.StringVar();ttk.Label(root,textvariable=self.explain,style="Sub.TLabel").pack(anchor="w",padx=12,pady=(0,5))
        self.status=tk.StringVar(value="");ttk.Label(root,textvariable=self.status,style="Sub.TLabel").pack(side="bottom",fill="x",padx=10,pady=2)
        body=ttk.Frame(root);body.pack(fill="both",expand=True,padx=7,pady=2)
        left=ttk.Frame(body,width=325);left.pack(side="left",fill="y",padx=(0,7));left.pack_propagate(False)
        mode=ttk.LabelFrame(left,text="Versuch",padding=5);mode.pack(fill="x")
        self.mode=tk.StringVar(value="spatial")
        self.radio={}
        for k,t in [("spatial","Räumlich: Beleuchtungsspalt"),("temporal","Zeitlich: Wellenzüge")]:
            self.radio[k]=ttk.Radiobutton(mode,text=t,value=k,variable=self.mode,command=self.change_mode);self.radio[k].pack(anchor="w")
        self.par=ttk.LabelFrame(left,text="Versuchsparameter",padding=5);self.par.pack(fill="x");self.par.columnconfigure(1,weight=1)
        self.pres=ttk.LabelFrame(left,text="Grenzfälle",padding=5);self.pres.pack(fill="x");[self.pres.columnconfigure(i,weight=1,uniform="pres") for i in range(3)]
        self.anim=ttk.LabelFrame(left,text="Animation und Parameterscan",padding=5);self.anim.pack(fill="x")
        bar=ttk.Frame(self.anim);bar.pack(fill="x")
        self.playbtn=ttk.Button(bar,text="Start",width=1,command=self.play);self.playbtn.grid(row=0,column=0,sticky="ew")
        self.rewindbtn=ttk.Button(bar,text="Anfang",width=1,command=self.rewind);self.rewindbtn.grid(row=0,column=1,sticky="ew",padx=3)
        self.resetbtn=ttk.Button(bar,text="Startwerte",width=1,command=self.reset);self.resetbtn.grid(row=0,column=2,sticky="ew");[bar.columnconfigure(i,weight=1,uniform="bar") for i in range(3)]
        self.info=tk.StringVar();MathLabel(self.anim,textvariable=self.info,size=9).pack(anchor="w",pady=2)
        self.scanvar=tk.BooleanVar(value=True);self.scancheck=ttk.Checkbutton(self.anim,text="Parameter automatisch mitführen",variable=self.scanvar,command=self.change_scan);self.scancheck.pack(anchor="w")
        self.speedframe=ttk.Frame(self.anim); self.speedframe.pack(fill="x");self.speedframe.columnconfigure(1,weight=1)
        self.read=tk.StringVar();lf=ttk.LabelFrame(left,text="Auswertung",padding=5);lf.pack(fill="x")
        MathLabel(lf,textvariable=self.read,size=10).pack(anchor="w")
        
        self.fig=Figure(figsize=(8,6),dpi=100,facecolor="white");self.fig.subplots_adjust(left=.095,right=.965,top=.92,bottom=.115,wspace=.36,hspace=.48)
        gs=self.fig.add_gridspec(2,2,height_ratios=[1,1]);self.ax0=self.fig.add_subplot(gs[0,0]);self.ax1=self.fig.add_subplot(gs[0,1]);self.ax2=self.fig.add_subplot(gs[1,0]);self.ax3=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().pack(side="left",fill="both",expand=True)
        self.params={"spatial":{z[0]:z[-1] for z in SPATIAL},"temporal":{z[0]:z[-1] for z in TEMPORAL}}
        self.running=False;self.job=None;self.busy=False;self.speed=1.;self.clock=0.;self.vars={};self.entries={};self.scales={};self.specs={};self.presets={}
        self.change_mode();root.protocol("WM_DELETE_WINDOW",self.close)
    @property
    def p(self):return self.params[self.mode.get()]
    def buildrow(self,parent,i,z):
        k,l,lo,hi,step,default=z;self.specs[k]=z
        MathLabel(parent,text=l).grid(row=i,column=0,sticky="w")
        v=self.tk.StringVar(value=fmt(self.speed if k=="speed" else self.p[k]));self.vars[k]=v
        sc=self.ttk.Scale(parent,from_=lo,to=hi,length=100,command=lambda raw,k=k:self.slider(k,raw));sc.grid(row=i,column=1,sticky="ew",padx=3);self.scales[k]=sc
        e=self.ttk.Entry(parent,width=8,justify="right",textvariable=v);e.grid(row=i,column=2);self.entries[k]=e
        e.bind("<Return>",lambda ev,k=k:self.commit(k));e.bind("<FocusOut>",lambda ev,k=k:self.commit(k))
    def change_mode(self):
        self.stop();self.clock=0.;self.busy=True
        for parent in (self.par,self.pres,self.speedframe):
            for w in parent.winfo_children():w.destroy()
        self.vars={};self.entries={};self.scales={};self.specs={};self.presets={}
        spatial=self.mode.get()=="spatial"
        for i,z in enumerate(SPATIAL if spatial else TEMPORAL):self.buildrow(self.par,i,z)
        self.buildrow(self.speedframe,0,SPEED)
        for i,(tag,label) in enumerate(([("zero","Punktquelle"),("one","Nullstelle"),("wide","Breit")] if spatial else [("zero","Kein Versatz"),("one","Grenzfall"),("wide","Getrennt")])):
            w=self.ttk.Button(self.pres,text=label,width=1,command=lambda tag=tag:self.preset(tag));w.grid(row=0,column=i,sticky="ew",padx=1,pady=1);self.presets[tag]=w
        self.update_scan_label()
        self.explain.set("Kursstufe JG1/JG2 · Inkohärente Quellpunkte: Intensitäten mitteln, nicht Feldamplituden." if spatial else "Kursstufe JG1/JG2 · Rechteckige Wellenzüge: Nur ihre Überlappung trägt zur Interferenz bei.")
        self.busy=False;self.sync();self.render()
    def update_scan_label(self):
        spatial=self.mode.get()=="spatial"
        if self.scanvar.get():self.info.set(r"Quellpunkte + Breite $s$" if spatial else r"Abtastung + Gangunterschied $\Delta$")
        else:self.info.set("Quellpunkte bei fester Breite" if spatial else "Abtastung bei festem Gangunterschied")
    def change_scan(self):
        self.update_scan_label()
    def sync(self):
        self.busy=True
        for k,v in self.vars.items():
            val=self.speed if k=="speed" else self.p[k];v.set(fmt(val,5));self.scales[k].set(val)
        self.busy=False
    def commit(self,k):
        if self.busy or k not in self.vars:return
        try:
            v=float(self.vars[k].get().replace(",",".").replace("−","-"));lo,hi=self.specs[k][2:4]
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError
        except ValueError:
            self.sync();self.status.set("Ungültige Eingabe – zulässigen Bereich beachten.");return
        self.set(k,v)
    def slider(self,k,raw):
        if self.busy or k not in self.vars:return
        lo,hi,step=self.specs[k][2:5];self.set(k,min(hi,max(lo,lo+round((float(raw)-lo)/step)*step)))
    def set(self,k,v,scan=False):
        if k=="speed":self.speed=v;self.sync();return
        if not scan:self.stop()
        self.p[k]=v;self.status.set("");self.sync();self.render()
    def preset(self,tag):
        if self.mode.get()=="spatial":
            p=self.p;one=p["lam"]*1e-3*p["a"]/p["d"]
            if one>6 and tag!="zero":
                self.status.set("Grenzfall außerhalb des Reglerbereichs – d erhöhen oder a verkleinern.");return
            self.set("s",0 if tag=="zero" else one if tag=="one" else min(6,3*one))
        else:self.set("delta",0 if tag=="zero" else self.p["lc"] if tag=="one" else 2*self.p["lc"])
    def stop(self):
        self.running=False
        if self.job is not None:self.root.after_cancel(self.job);self.job=None
        self.playbtn.configure(text="Start")
    def play(self):
        if self.running:self.stop();return
        self.running=True;self.playbtn.configure(text="Pause");self.last=time.monotonic();self.tick()
    def tick(self):
        self.job=None
        if not self.running:return
        now=time.monotonic();dt=now-self.last;self.last=now;k="s" if self.mode.get()=="spatial" else "delta";hi=self.specs[k][3]
        self.clock+=dt*.65*self.speed
        if self.scanvar.get():
            val=min(hi,self.p[k]+dt*hi/10*self.speed);self.set(k,val,True)
            if val>=hi:self.stop();return
        else:self.render()
        # Complete pending Tk drawing before scheduling the next frame, so the
        # event queue remains responsive even on slower classroom PCs.
        self.root.update_idletasks()
        self.job=self.root.after(70,self.tick)
    def rewind(self):
        self.clock=0.
        if self.scanvar.get():self.set("s" if self.mode.get()=="spatial" else "delta",0)
        else:self.stop();self.render()
    def reset(self):
        self.stop();self.params={"spatial":{z[0]:z[-1] for z in SPATIAL},"temporal":{z[0]:z[-1] for z in TEMPORAL}};self.speed=1;self.clock=0.;self.scanvar.set(True);self.mode.set("spatial");self.change_mode()
    def close(self):self.stop();self.root.destroy()
    def axes(self,a,title,xlab,ylab,grid=True):
        a.clear();a.set_title(title,fontsize=11,color=NAVY,pad=8);a.set_xlabel(xlab,fontsize=10);a.set_ylabel(ylab,fontsize=10)
        a.tick_params(labelsize=9)
        for axis in (a.xaxis,a.yaxis):
            axis.set_major_locator(MaxNLocator(5));axis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
        if grid:a.grid(True,color=GRID,linewidth=.7)
    def render(self):
        if self.mode.get()=="spatial":self.render_spatial()
        else:self.render_temporal()
        self.canvas.draw_idle()
    def render_spatial(self):
        p=self.p;lam,d,a,s,L=(p[k] for k in ("lam","d","a","s","L"));g=spatial_gamma(lam,d,a,s);one=lam*1e-3*a/d;period=lam*1e-3*L/d
        x=np.linspace(-2.2*period,2.2*period,701);sources=[-s/2,0,s/2];idx,q,frac=active_source(s,self.clock);active=COLORS[idx];phase=source_phase(lam,d,a,q);self.active_index=idx;self.active_q=q;self.active_phase=phase
        ax=self.ax0;ax.clear();ax.set_title("Beleuchtung und Doppelspalt (Schema)",fontsize=11,color=NAVY,pad=8);ax.set_xlim(-.20,2.18);ax.set_ylim(-1.48,1.52);ax.axis("off")
        height=.22+.58*min(1,s/max(one,1e-12)) if s>0 else 0.
        src_y=[-height,0,height]
        ax.plot([0,0],[-1.2,1.2],color=INK,lw=3);ax.plot([0,0],[src_y[0],src_y[-1]],color="white",lw=5)
        for i,(sy,c,name) in enumerate(zip(src_y,COLORS,("A","M","B"))):
            if s>0 or i==idx:
                ax.scatter([0],[sy],c=c,s=65 if i==idx else 24,zorder=5,alpha=1 if i==idx else .65)
                ax.text(-.04,sy,name if s>0 else "M",ha="right",va="center",color=c,fontsize=9,weight="bold" if i==idx else "normal")
            for sl in [-.35,.35]:ax.plot([0,1],[sy,sl],c=c,alpha=.18 if i!=idx else .95,lw=1 if i!=idx else 2.4)
        for y0,y1 in [(-1.2,-.44),(-.26,.26),(.44,1.2)]:ax.plot([1,1],[y0,y1],color=INK,lw=4)
        for sl in [-.35,.35]:
            ax.plot([1,2],[sl,-.65],c=MUTED,alpha=.16);ax.plot([1,2],[sl,.65],c=MUTED,alpha=.16)
            ax.plot([1,2],[sl,0],c=active,lw=2.4,alpha=.95)
            # Moving markers follow the selected schematic paths, not a light-speed scale.
            f=2*frac
            px,py=(f,src_y[idx]+f*(sl-src_y[idx])) if f<1 else (f,sl*(2-f))
            ax.scatter([px],[py],s=44,facecolor="white",edgecolor=active,linewidth=1.5,zorder=7)
        ax.scatter([2],[0],s=45,c=active,zorder=7);ax.text(2.04,0,"P",color=active,fontsize=9,va="center")
        ax.text(1,1.31,("Aktiv: "+("A","M","B")[idx] if s>0 else "Punktquelle")+"  ·  "+r"$\varphi_P$ = "+fmt(phase,2)+" rad",ha="center",color=active,fontsize=9,weight="bold")
        ax.plot([2,2],[-1.1,1.1],color=INK,lw=2);ax.text(0,-1.26,"Quelle",ha="center",va="top",fontsize=9);ax.text(1,-1.26,"Doppelspalt",ha="center",va="top",fontsize=9);ax.text(2,-1.26,"Schirm",ha="center",va="top",fontsize=9)
        ax.text(.5,1.05,r"$a$",ha="center",fontsize=10);ax.text(1.5,1.05,r"$L$",ha="center",fontsize=10);ax.text(1.03,0,r"$d$",fontsize=9,va="center");ax.text(.04,.99,r"$s$",fontsize=9)
        ax=self.ax1;self.axes(ax,"Einzelne Quellpunkte",r"$x$ / mm",r"$I/I_\mathrm{m}$")
        for j,(source,c,i) in enumerate(zip(sources,COLORS,["A","M","B"])):
            ax.plot(x,patterns(x,source,lam,d,a,L),c=c,label=i,lw=1.1 if j!=idx else 2.7,alpha=.35 if j!=idx else 1,zorder=3 if j==idx else 2)
        ax.scatter(0,patterns(0,q,lam,d,a,L),c=active,s=33,zorder=5);ax.axvline(0,c=MUTED,lw=.8,ls=":");ax.legend(loc="upper right",fontsize=8,ncol=3);ax.set_ylim(-.05,2.25)
        ax=self.ax2;self.axes(ax,"Zeitlich gemitteltes Schirmbild",r"$x$ / mm",r"$I/I_\mathrm{m}$")
        mean=spatial_mean(x,lam,d,a,s,L);ax.imshow(np.tile(mean,(10,1)),extent=[x.min(),x.max(),0,.2],aspect="auto",cmap="gray",vmin=0,vmax=2);ax.plot(x,mean,c=GREEN,lw=2);ax.set_ylim(0,2.2);ax.axhline(1,c=MUTED,lw=.8,ls=":")
        ax=self.ax3;self.axes(ax,"Sichtbarkeit",r"$s$ / mm",r"$V$")
        end=max(6,one*1.1);z=np.linspace(0,end,601);ax.plot(z,np.abs(np.sinc(z/one)),c=GREEN);ax.scatter(s,abs(g),c=RED,zorder=3);ax.axvline(one,c=MUTED,ls=":",lw=1);ax.set(xlim=(0,end),ylim=(-.03,1.06))
        self.read.set("Sichtbarkeit  $V$ = "+fmt(abs(g),4)+"\n1. Nullstelle  $s_1$ = "+fmt(one,4)+" mm\nStreifenabstand  $\\Delta x$ = "+fmt(period,4)+" mm\n$ I_\\mathrm{max}/I_\\mathrm{m}$ = "+fmt(1+abs(g),3)+";  $ I_\\mathrm{min}/I_\\mathrm{m}$ = "+fmt(1-abs(g),3))
    def render_temporal(self):
        p=self.p;lam,lc,delta=(p[k] for k in ("lam","lc","delta"));g=temporal_gamma(delta,lc);wave=lam*1e-3;pos,in1,in2=sample_packet(lc,delta,self.clock);self.packet_cursor=pos;self.packet_overlap=in1 and in2 and delta<lc
        ax=self.ax0;self.axes(ax,"Wellenzüge am Beobachtungspunkt",r"$ct$ / µm","Feld (versetzt, normiert)")
        t=np.linspace(0,max(lc+delta,2*lc)*1.05,9000);u=np.where((t>=0)&(t<=lc),np.cos(2*np.pi*t/wave),np.nan);v=np.where((t>=delta)&(t<=delta+lc),np.cos(2*np.pi*(t-delta)/wave),np.nan)
        ax.plot(t,u+1.5,c=BLUE,lw=.8,label="Zug 1");ax.plot(t,v-1.5,c=ORANGE,lw=.8,label="Zug 2")
        if delta<lc:ax.axvspan(delta,lc,color=GREEN,alpha=.18,label="Überlappung")
        ax.axvline(pos,color=RED,lw=1.5,ls="--",label="Abtastung")
        if in1:ax.scatter(pos,1.5+np.cos(2*np.pi*pos/wave),c=BLUE,s=30,zorder=5)
        if in2:ax.scatter(pos,-1.5+np.cos(2*np.pi*(pos-delta)/wave),c=ORANGE,s=30,zorder=5)
        ax.set_xlim(0,max(lc+delta,2*lc)*1.05);ax.set_ylim(-2.7,2.7);ax.set_yticks([-1.5,1.5],["2","1"]);ax.legend(loc="upper right",fontsize=7)
        ax=self.ax1;self.axes(ax,"Überlappung (Weglängenskala)",r"$ct$ / µm","Wellenzug")
        ax.barh([1,0],[lc,lc],left=[0,delta],height=.3,color=[BLUE,ORANGE]);ax.set_yticks([0,1],["2","1"]);ax.set_ylim(-.55,1.55)
        if delta<lc:ax.axvspan(delta,lc,color=GREEN,alpha=.22)
        ax.axvline(pos,c=RED,lw=1.5,ls="--");ax.set_xlim(0,max(lc+delta,2*lc)*1.05)
        ax.set_title("Abtastung: "+("beide Züge" if self.packet_overlap else "Grenze" if in1 and in2 else "ein Zug" if in1 or in2 else "kein Zug"),fontsize=11,color=NAVY,pad=8)
        ax=self.ax2;self.axes(ax,"Interferenz bei zusätzlicher Phase",r"$\varphi$ / rad",r"$I/I_\mathrm{m}$")
        ph=np.linspace(-2*np.pi,2*np.pi,601);ax.plot(ph,temporal_mean(ph,delta,lc,lam),c=GREEN,lw=2);ax.axhline(1,c=MUTED,ls=":",lw=.8);ax.set_ylim(0,2.15)
        ax=self.ax3;self.axes(ax,"Sichtbarkeit",r"$|\Delta|/l_\mathrm{c}$",r"$V$")
        r=np.linspace(0,max(2.1,delta/lc*1.05),401);ax.plot(r,np.maximum(0,1-r),c=GREEN,lw=2);ax.scatter(delta/lc,g,c=RED,zorder=3);ax.set_ylim(-.03,1.06)
        self.read.set("Sichtbarkeit  $V$ = "+fmt(g,4)+"\nVerhältnis  $|\\Delta|/l_\\mathrm{c}$ = "+fmt(delta/lc,4)+"\nÜberlappung  "+fmt(100*g,2)+" %\n$ I_\\mathrm{max}/I_\\mathrm{m}$ = "+fmt(1+g,3)+";  $ I_\\mathrm{min}/I_\\mathrm{m}$ = "+fmt(1-g,3))
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()
