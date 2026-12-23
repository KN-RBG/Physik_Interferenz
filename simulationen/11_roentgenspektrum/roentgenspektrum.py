#!/usr/bin/env python3
"""11 – Röntgenspektrum. Didaktisches Emissionsmodell, kein Gerätemodell."""
from __future__ import annotations
import math
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import FuncFormatter, MaxNLocator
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
# Exact SI constants; E in keV, wavelength in pm, f in 10^18 Hz.
H=6.62607015e-34
C=299792458.
Q=1.602176634e-19
HC=H*C/Q*1e9
HF=H/Q*1e15
# NIST SRD 128 experimental direct (solid K edges).
MATERIALS={"Kupfer (Cu)":(8.9805,8.0478227,8.905413),"Molybdän (Mo)":(20.0005,17.479372,19.60834)}
AXES=("Photonenenergie","Wellenlänge","Frequenz")
DEFAULT_AXIS=AXES[1]
DEFAULT_E=25.
DEFAULT_MATERIAL="Molybdän (Mo)"
def limits(Emax):return HC/Emax,Emax/HF
def line_positions(material,Emax):
    edge,a,b=MATERIALS[material]
    return (a,b) if Emax>edge else ()
def energy_density(E,Emax):
    E=np.asarray(E,dtype=float)
    return np.where((E>=0)&(E<=Emax),2*np.maximum(Emax-E,0)/Emax**2,0.)
def to_energy(x,axis):
    x=np.asarray(x,dtype=float)
    if axis==AXES[0]:return x
    if axis==AXES[1]:return np.divide(HC,x,out=np.full_like(x,np.inf),where=x>0)
    return HF*x
def from_energy(E,axis):
    E=np.asarray(E,dtype=float)
    if axis==AXES[0]:return E
    if axis==AXES[1]:return np.divide(HC,E,out=np.full_like(E,np.inf),where=E>0)
    return E/HF
def density(x,Emax,axis):
    x=np.asarray(x,dtype=float);y=energy_density(to_energy(x,axis),Emax)
    if axis==AXES[1]:return y*np.divide(HC,x*x,out=np.zeros_like(x),where=x>0)
    if axis==AXES[2]:return y*HF
    return y
def sample_grid(axis,Emax,comparison=None):
    hi={AXES[0]:45,AXES[1]:min(1000,max(300,4*HC/min(Emax,comparison if comparison is not None else Emax))),AXES[2]:45/HF}[axis]
    cut=[float(from_energy(E,axis)) for E in (Emax,comparison) if E is not None]
    return np.unique(np.r_[np.linspace(0,hi,2201),[x for x in cut if 0<=x<=hi]])
def fmt(v,d=3):
    return f"{v:.{d}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if d else str(round(v)).replace("-","−")
def displayed_fraction(Emax,axis,hi=1000):
    if axis!=AXES[1]:return 1.
    t=min(1.,HC/(hi*Emax));return (1-t)**2
def shell_levels(material):
    edge,a,b=MATERIALS[material];return -edge,a-edge,b-edge

class App:
    def __init__(self,root):
        self.root=root;setup_math_typography(root);root.title("11 – Röntgenspektrum")
        root.geometry("1366x768");root.minsize(1000,645);root.configure(bg=BG)
        s=ttk.Style(root);s.theme_use("clam");s.configure(".",font=(UI_FONT,10),foreground=INK,background=BG);s.configure("TButton",padding=3)
        self.E=DEFAULT_E;self.saved=None;self.guard=True
        top=ttk.Frame(root,padding=(12,8));top.pack(fill="x")
        ttk.Label(top,text="11 – Röntgenspektrum",font=(UI_FONT,16,"bold"),foreground=NAVY).pack(anchor="w")
        ttk.Label(top,text="Emissionsphysik: Bremsstrahlung und charakteristische Linien · virtuelles, idealisiertes Unterrichtsmodell").pack(anchor="w")
        body=ttk.Frame(root,padding=(10,0,10,8));body.pack(fill="both",expand=True)
        left=ttk.Frame(body,width=300,padding=(5,4,8,4));left.pack(side="left",fill="y");left.pack_propagate(False);self.left=left
        self.energyvar=tk.StringVar(value=fmt(self.E));r=ttk.Frame(left);r.pack(fill="x",pady=4)
        MathLabel(r,text=r"Virtuelle Energie $E_\mathrm{B}=eU_\mathrm{B}$ in keV",size=10).pack(anchor="w")
        self.entry=ttk.Entry(r,textvariable=self.energyvar,width=9);self.entry.pack(anchor="e",pady=(1,3));self.entry.bind("<Return>",self.commit);self.entry.bind("<FocusOut>",self.commit)
        self.scale=ttk.Scale(r,from_=5,to=45,command=self.slide);self.scale.pack(fill="x");self.scale.set(self.E)
        ttk.Separator(left).pack(fill="x",pady=4)
        ttk.Label(left,text="Material (atomare Energien)").pack(anchor="w")
        self.material=tk.StringVar(value=DEFAULT_MATERIAL);self.matbox=ttk.Combobox(left,textvariable=self.material,values=tuple(MATERIALS),state="readonly");self.matbox.pack(fill="x",pady=3);self.matbox.bind("<<ComboboxSelected>>",lambda e:self.draw())
        ttk.Label(left,text="Spektrale Achse").pack(anchor="w",pady=(7,0))
        self.axis=tk.StringVar(value=DEFAULT_AXIS);self.axisbox=ttk.Combobox(left,textvariable=self.axis,values=AXES,state="readonly");self.axisbox.pack(fill="x",pady=3);self.axisbox.bind("<<ComboboxSelected>>",lambda e:self.draw())
        self.cont=tk.BooleanVar(value=True);self.lines=tk.BooleanVar(value=True);self.cut=tk.BooleanVar(value=True)
        self.contbtn=ttk.Checkbutton(left,text="Bremskontinuum anzeigen",variable=self.cont,command=self.draw);self.contbtn.pack(anchor="w",pady=(8,0))
        self.linebtn=ttk.Checkbutton(left,text="Charakteristische Linien anzeigen",variable=self.lines,command=self.draw);self.linebtn.pack(anchor="w")
        self.cutbtn=ttk.Checkbutton(left,text="Grenzmarke anzeigen",variable=self.cut,command=self.draw);self.cutbtn.pack(anchor="w")
        ttk.Separator(left).pack(fill="x",pady=4)
        self.pinbtn=ttk.Button(left,text="Vergleichswert festhalten",command=self.pin);self.pinbtn.pack(fill="x",pady=2)
        self.clearbtn=ttk.Button(left,text="Vergleich entfernen",command=self.clear);self.clearbtn.pack(fill="x",pady=2)
        self.resetbtn=ttk.Button(left,text="Standardwerte",command=self.reset);self.resetbtn.pack(fill="x",pady=(6,3))
        self.status=tk.StringVar();ttk.Label(left,textvariable=self.status,foreground=RED,wraplength=270).pack(fill="x")
        ttk.Separator(left).pack(fill="x",pady=4)
        ttk.Label(left,text="Was wird verglichen?",foreground=NAVY,font=(UI_FONT,11,"bold")).pack(anchor="w")
        ttk.Label(left,text="Kontinuum: relative Energie, Fläche 1 (keine Photonenzahl). Linienmarken: nur Lage. Die virtuelle Energie verschiebt die Grenze, nicht die Linien.",wraplength=270,justify="left").pack(anchor="w",pady=(3,5))
        self.bragg_note=ttk.Label(left,text="Bragg-Reflexion analysiert Linien; sie erzeugt sie nicht.",wraplength=270,justify="left",foreground=NAVY);self.bragg_note.pack(anchor="w")
        right=ttk.Frame(body,padding=(8,0,0,0));right.pack(side="left",fill="both",expand=True)
        self.info=tk.StringVar();MathLabel(right,textvariable=self.info,size=10,color=NAVY).pack(fill="x",anchor="w",pady=4)
        self.fig=Figure(figsize=(9,6),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,width_ratios=[2.5,1.1],height_ratios=[3.9,1.05],left=.15,right=.94,top=.88,bottom=.16,wspace=.30,hspace=.27)
        self.ax=self.fig.add_subplot(gs[0,0]);self.ruler=self.fig.add_subplot(gs[1,0],sharex=self.ax);self.shell=self.fig.add_subplot(gs[:,1]);self.canvas=FigureCanvasTkAgg(self.fig,master=right);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.guard=False;self.draw()
    def commit(self,event=None):
        if self.guard:return
        try:
            v=float(self.energyvar.get().replace(",","."))
            if not math.isfinite(v) or not 5<=v<=45:raise ValueError
        except ValueError:
            self.status.set("Bitte eine gültige virtuelle Energie von 5 bis 45 keV eingeben.");self.energyvar.set(fmt(self.E));return
        if abs(v-self.E)<.00051:return
        self.set_energy(v)
    def slide(self,v):
        if self.guard:return
        v=float(v)
        if abs(v-self.E)<1e-8:return
        self.set_energy(round(v,1))
    def set_energy(self,v):
        self.E=v;self.guard=True;self.energyvar.set(fmt(v));self.scale.set(v);self.guard=False;self.status.set("");self.draw()
    def pin(self):self.saved=self.E;self.draw()
    def clear(self):self.saved=None;self.draw()
    def reset(self):
        self.saved=None;self.material.set(DEFAULT_MATERIAL);self.axis.set(DEFAULT_AXIS);self.cont.set(True);self.lines.set(True);self.cut.set(True);self.set_energy(DEFAULT_E)
    def draw(self):
        E=self.E;axis=self.axis.get();material=self.material.get();edge,la,lb=MATERIALS[material];lmin,fmax=limits(E)
        active=bool(line_positions(material,E));pos=from_energy(np.array([la,lb]),axis)
        x=sample_grid(axis,E,self.saved);cur=density(x,E,axis)
        labels={AXES[0]:(r"Photonenenergie $E_\gamma$ in keV",r"$p_E$ in keV$^{-1}$"),AXES[1]:(r"Wellenlänge $\lambda$ in pm",r"$p_\lambda$ in pm$^{-1}$"),AXES[2]:(r"Frequenz $f$ in $10^{18}$ Hz",r"$p_f$ je $10^{18}$ Hz")}
        linex,ylab=labels[axis];ax=self.ax;ru=self.ruler;sh=self.shell
        for a in (ax,ru,sh):a.clear()
        ax.set_xlim(x[0],x[-1]);ax.set_ylim(0,max(float(cur.max()),float(density(x,self.saved,axis).max()) if self.saved is not None else 0)*1.12)
        ax.grid(color=GRID,linewidth=.7);ax.set_ylabel(ylab);ax.set_title("Bremskontinuum: relative Energiedichte",color=NAVY,fontsize=11)
        if self.cont.get():
            ax.plot(x,cur,color=BLUE,linewidth=2,label=rf"$E_\mathrm{{B}}={fmt(E,1)}\,\mathrm{{keV}}$")
            ax.fill_between(x,0,cur,color=BLUE,alpha=.12)
            if self.saved is not None:ax.plot(x,density(x,self.saved,axis),color=MUTED,linestyle="--",lw=1.8,label="Vergleich: "+fmt(self.saved,1)+" keV")
            ax.legend(loc="upper right",fontsize=9)
        else:ax.text(.5,.55,"Bremskontinuum ausgeblendet",transform=ax.transAxes,ha="center",color=MUTED)
        if self.cut.get():
            cutoff=float(from_energy(E,axis));ax.axvline(cutoff,color=PURPLE,lw=1.6,ls="--")
            ax.text(cutoff,ax.get_ylim()[1]*.03,r" $\lambda_\mathrm{min}$" if axis==AXES[1] else (r" $f_\mathrm{max}$" if axis==AXES[2] else r" $E_\mathrm{max}$"),color=PURPLE,ha="left" if cutoff<x[-1]*.83 else "right",va="bottom",fontsize=9)
        ax.tick_params(labelbottom=False);ax.yaxis.set_major_locator(MaxNLocator(5));ax.yaxis.set_major_formatter(FuncFormatter(lambda y,_:fmt(y,4)))
        ru.set_ylim(0,1.15);ru.set_yticks([]);ru.set_xlabel(linex);ru.set_title("Charakteristische Linien – Lage, keine Intensität",fontsize=10,color=NAVY)
        if self.lines.get() and active:
            for j,(xx,name,col) in enumerate(zip(pos,(r"$K_{\alpha1}$",r"$K_{\beta1}$"),(GREEN,RED))):
                ru.plot([xx,xx],[0,.8],color=col,lw=3);ru.scatter([xx],[.8],color=col,s=15,zorder=3)
                onleft=(pos[0]<pos[1] and j==0 or pos[0]>pos[1] and j==1)
                ru.annotate(name,xy=(xx,.8),xytext=(-7 if onleft else 7,7),textcoords="offset points",ha="right" if onleft else "left",fontsize=9,color=col)
        elif self.lines.get():ru.text(.5,.48,"K-Schalen-Schwelle nicht überschritten",ha="center",va="center",transform=ru.transAxes,color=MUTED,fontsize=9)
        else:ru.text(.5,.48,"Linien ausgeblendet",ha="center",va="center",transform=ru.transAxes,color=MUTED,fontsize=9)
        if self.cut.get():ru.axvline(float(from_energy(E,axis)),color=PURPLE,ls="--",lw=1)
        ru.xaxis.set_major_locator(MaxNLocator(6));ru.xaxis.set_major_formatter(FuncFormatter(lambda v,_:fmt(v,2)))
        self.draw_shell(sh,material,active)
        first=rf"$E_\mathrm{{max}}={fmt(E)}\,\mathrm{{keV}}$   $\lambda_\mathrm{{min}}={fmt(lmin,2)}\,\mathrm{{pm}}$   $f_\mathrm{{max}}={fmt(fmax,3)}\cdot 10^{{18}}\,\mathrm{{Hz}}$"
        second=rf"$E_\mathrm{{K}}={fmt(edge,3)}\,\mathrm{{keV}}$   "+("K-Linien möglich" if active else "K-Linien im Modell nicht angeregt")
        if axis==AXES[1]:second+=f" · sichtbarer Kontinuumsanteil: {fmt(displayed_fraction(E,axis,x[-1])*100,1)} %"
        self.info.set(first+"\n"+second)
        self.clearbtn.configure(state="normal" if self.saved is not None else "disabled")
        self.canvas.draw_idle()
    def draw_shell(self,ax,material,active):
        edge,ea,eb=MATERIALS[material]
        ax.set_axis_off();ax.set_xlim(0,1);ax.set_ylim(0,1)
        ax.text(.5,.99,"Atomare Übergänge",ha="center",va="top",color=NAVY,fontsize=11)
        levels=(("Kontinuum",.85),("M-Schale",.68),("L-Schale",.51),("K-Schale",.16))
        for name,y in levels:
            ax.plot([.11,.92],[y,y],color=MUTED,lw=1.3,ls="--" if name=="Kontinuum" else "-")
            ax.text(.11,y+.022,name,ha="left",va="bottom",fontsize=9)
        ax.annotate("",(.055,.85),(.055,.16),arrowprops={"arrowstyle":"<->","color":PURPLE,"lw":1.7})
        ax.text(.13,.43,rf"$E_\mathrm{{K}}$"+"\n"+fmt(edge,3)+" keV",ha="left",va="center",fontsize=9,color=PURPLE)
        if self.lines.get() and active:
            ax.annotate("",(.57,.16),(.57,.51),arrowprops={"arrowstyle":"->","color":GREEN,"lw":2.2})
            ax.annotate("",(.78,.16),(.78,.68),arrowprops={"arrowstyle":"->","color":RED,"lw":2.2})
            ax.text(.55,.335,r"$K_{\alpha1}$",rotation=90,color=GREEN,fontsize=10,va="center",ha="right")
            ax.text(.76,.42,r"$K_{\beta1}$",rotation=90,color=RED,fontsize=10,va="center",ha="right")
            ax.text(.5,.135,rf"$K_{{\alpha1}}$: {fmt(ea,3)} keV"+"\n"+rf"$K_{{\beta1}}$: {fmt(eb,3)} keV",ha="center",va="top",fontsize=9)
        else:ax.text(.63,.39,"Keine K-Linien\nangezeigt",ha="center",va="center",fontsize=9,color=MUTED)
        ax.text(.5,-.015,"Schematisch, nicht maßstäblich",ha="center",va="bottom",fontsize=8,color=MUTED,clip_on=False)

def main():
    root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
