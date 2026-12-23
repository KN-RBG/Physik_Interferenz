#!/usr/bin/env python3
"""09 – Polarisation des Lichts | JG1/JG2.
Ideale absorbierende Polarisatoren, optische Drehung in Saccharoselösung.
Python 3, NumPy, Matplotlib, Tkinter, Pillow. Kein Internet.
"""
from __future__ import annotations
import math,time
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import Polygon,Circle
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


NAVY="#203248";INK="#253946";BG="#f5f7fa";MUTED="#536477";GRID="#dce4ec";BLUE="#1759a7";GREEN="#16805d";ORANGE="#b56c18";PURPLE="#805ca4";RED="#b6383d"
SPEC_ROT=66.5 # Grad dm^-1 (g/mL)^-1; gerundeter Richtwert für Saccharose, Na-D, 20 °C
def fmt(v,n=3):
    v=float(v)
    if abs(v)<.5*10**(-n):v=0.
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")
def malus(I,angle):
    return float(I)*np.cos(np.deg2rad(angle))**2
def rotation(length_dm,concentration_g_ml):
    return SPEC_ROT*length_dm*concentration_g_ml
def chain(count,p,m,a):
    angles=[p]+([m] if count==3 else [])+([a] if count>=2 else [])
    powers=[1.,.5]
    for q,r in zip(angles,angles[1:]):powers.append(float(malus(powers[-1],r-q)))
    return angles,powers
def sugar_chain(p,a,length_dm,concentration_g_ml):
    rot=rotation(length_dm,concentration_g_ml)
    return [p,p+rot,a],[1.,.5,.5,float(malus(.5,a-p-rot))]
def signed_fields(angles,sugar=False):
    amplitudes=[math.sqrt(.5)]
    for i,(before,after) in enumerate(zip(angles,angles[1:])):
        amplitudes.append(amplitudes[-1]*(1. if sugar and i==0 else math.cos(math.radians(after-before))))
    return amplitudes
def vec(a):
    t=np.deg2rad(a);return np.array([np.cos(t),np.sin(t)])
def project(x,y,z):
    return np.asarray(x)+.43*np.asarray(z),np.asarray(y)-.28*np.asarray(z)
def angle_at(dx,dy):
    z=dx/.43;y=dy+.28*z
    return math.degrees(math.atan2(z,y))%180 if math.hypot(y,z)>.06 else None
def segments(beta):
    w=vec(beta);n=np.array([-w[1],w[0]])
    for d in np.linspace(-1.3,1.3,12):
        b=d*n;low,high=-9.,9.
        for x,v in zip(b,w):
            if abs(v)<1e-12:
                if abs(x)>1:low,high=1,0
            else:
                q,r=sorted(((-1-x)/v,(1-x)/v));low=max(low,q);high=min(high,r)
        if low<=high:yield b+low*w,b+high*w
BASE=[("p",r"$\beta_1$ / °",0,180,1,0),("m",r"$\beta_2$ / °",0,180,1,45),("a",r"$\beta_3$ / °",0,180,1,90)]
SUGAR=[BASE[0],("a",r"$\beta_\mathrm{A}$ / °",0,180,1,90),("l",r"$l$ / dm",.1,2,.05,1),("c",r"$c$ / (g/mL)",0,.5,.005,.2)]
SPEED=("speed","Tempo / ×",.25,3,.25,1)
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.tk=tk;self.ttk=ttk;setup_math_typography(root)
        root.title("09 – Polarisation des Lichts");root.geometry("1326x722");root.minsize(1000,690);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam");sty.configure(".",font=(UI_FONT,10),foreground=INK)
        for k in ("TFrame","TLabel","TLabelframe","TRadiobutton","TCheckbutton"):sty.configure(k,background=BG)
        sty.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground=NAVY,background=BG);sty.configure("Sub.TLabel",font=(UI_FONT,10),foreground=MUTED)
        ttk.Label(root,text="09 – Polarisation des Lichts",font=(UI_FONT,19,"bold"),foreground=NAVY).pack(anchor="w",padx=12,pady=(5,0))
        self.subtitle=tk.StringVar();ttk.Label(root,textvariable=self.subtitle,style="Sub.TLabel").pack(anchor="w",padx=12,pady=(0,5))
        self.status=tk.StringVar();ttk.Label(root,textvariable=self.status,style="Sub.TLabel").pack(side="bottom",fill="x",padx=10,pady=2)
        body=ttk.Frame(root);body.pack(fill="both",expand=True,padx=7,pady=2)
        left=ttk.Frame(body,width=340);left.pack(side="left",fill="y",padx=(0,7));left.pack_propagate(False)
        mode=ttk.LabelFrame(left,text="Versuch",padding=4);mode.pack(fill="x")
        self.mode=tk.StringVar(value="film");self.radio={}
        for k,t in [("film","Polarisationsfolien"),("sugar","Optische Drehung: Zuckerlösung")]:
            w=ttk.Radiobutton(mode,text=t,value=k,variable=self.mode,command=self.change_mode);w.pack(anchor="w");self.radio[k]=w
        self.count=tk.IntVar(value=2);self.countframe=ttk.Frame(mode);self.countframe.pack(fill="x");self.countbuttons={}
        for k in (1,2,3):
            w=ttk.Radiobutton(self.countframe,text=f"{k} Folie"+("n" if k>1 else ""),variable=self.count,value=k,command=self.change_mode);w.pack(side="left",expand=True);self.countbuttons[k]=w
        self.par=ttk.LabelFrame(left,text="Versuchsparameter",padding=4);self.par.pack(fill="x");self.par.columnconfigure(1,weight=1)
        self.pres=ttk.LabelFrame(left,text="Beispiele",padding=4);self.pres.pack(fill="x")
        self.anim=ttk.LabelFrame(left,text="Feldanimation (Zeitlupe)",padding=4);self.anim.pack(fill="x")
        bar=ttk.Frame(self.anim);bar.pack(fill="x")
        for i in range(3):bar.columnconfigure(i,weight=1,uniform="bar")
        self.playbtn=ttk.Button(bar,text="Start",width=1,command=self.play);self.playbtn.grid(row=0,column=0,sticky="ew")
        self.rewindbtn=ttk.Button(bar,text="Anfang",width=1,command=self.rewind);self.rewindbtn.grid(row=0,column=1,sticky="ew",padx=3)
        self.resetbtn=ttk.Button(bar,text="Startwerte",width=1,command=self.reset);self.resetbtn.grid(row=0,column=2,sticky="ew")
        self.speedframe=ttk.Frame(self.anim);self.speedframe.pack(fill="x",pady=2);self.speedframe.columnconfigure(1,weight=1)
        self.read=tk.StringVar();lf=ttk.LabelFrame(left,text="Auswertung",padding=4);lf.pack(fill="x")
        MathLabel(lf,textvariable=self.read,size=10).pack(anchor="w")
        self.fig=Figure(figsize=(8,6),dpi=100,facecolor="white");self.fig.subplots_adjust(left=.09,right=.96,top=.93,bottom=.12,wspace=.32,hspace=.46)
        gs=self.fig.add_gridspec(2,2,height_ratios=[1.17,1]);self.scene=self.fig.add_subplot(gs[0,:]);self.intax=self.fig.add_subplot(gs[1,0]);self.malax=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().pack(side="left",fill="both",expand=True)
        self.canvas.mpl_connect("button_press_event",self.press);self.canvas.mpl_connect("motion_notify_event",self.drag);self.canvas.mpl_connect("button_release_event",self.release)
        self.params={"film":{z[0]:z[-1] for z in BASE},"sugar":{z[0]:z[-1] for z in SUGAR}};self.dragging=None;self.positions={}
        self.running=False;self.job=None;self.busy=False;self.speed=1.;self.tau=0.;self.vars={};self.entries={};self.scales={};self.specs={};self.presets={}
        self.change_mode();root.protocol("WM_DELETE_WINDOW",self.close)
    @property
    def p(self):return self.params[self.mode.get()]
    def buildrow(self,parent,i,z):
        k,l,lo,hi,step,default=z;self.specs[k]=z;MathLabel(parent,text=l).grid(row=i,column=0,sticky="w")
        v=self.tk.StringVar(value=fmt(self.speed if k=="speed" else self.p[k]));self.vars[k]=v
        sc=self.ttk.Scale(parent,from_=lo,to=hi,length=100,command=lambda raw,k=k:self.slider(k,raw));sc.grid(row=i,column=1,sticky="ew",padx=3);self.scales[k]=sc
        e=self.ttk.Entry(parent,width=8,justify="right",textvariable=v);e.grid(row=i,column=2);self.entries[k]=e
        e.bind("<Return>",lambda ev,k=k:self.commit(k));e.bind("<FocusOut>",lambda ev,k=k:self.commit(k))
    def change_mode(self):
        self.stop();self.busy=True
        for parent in (self.par,self.pres,self.speedframe):
            for w in parent.winfo_children():w.destroy()
        self.vars={};self.entries={};self.scales={};self.specs={};self.presets={}
        film=self.mode.get()=="film";n=self.count.get()
        for w in self.countbuttons.values():w.state(["!disabled"] if film else ["disabled"])
        specs=([BASE[0]]+([BASE[1]] if n==3 else [])+([("a",r"$\beta_\mathrm{A}$ / °",0,180,1,90)] if n>=2 else [])) if film else SUGAR
        for i,z in enumerate(specs):self.buildrow(self.par,i,z)
        self.buildrow(self.speedframe,0,SPEED)
        for i,(tag,label) in enumerate([("parallel","Parallel"),("cross","Gekreuzt"),("third","45° dazwischen")] if film else [("cross","Gekreuzt"),("dark","Auf dunkel"),("clear","Keine Lösung")]):
            self.pres.columnconfigure(i,weight=1,uniform="pres");w=self.ttk.Button(self.pres,text=label,width=1,command=lambda tag=tag:self.preset(tag));w.grid(row=0,column=i,sticky="ew",padx=1);self.presets[tag]=w
        self.subtitle.set("Kursstufe JG1/JG2 · Ideale absorbierende Folien · Transmission entlang der markierten Achse" if film else "Kursstufe JG1/JG2 · Saccharose, idealisiert: Natrium-D-Licht bei 20 °C, gerundeter Richtwert")
        self.busy=False;self.sync();self.render()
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
    def set(self,k,v):
        if k=="speed":self.speed=v;self.sync();return
        self.p[k]=v;self.status.set("");self.sync();self.render()
    def preset(self,tag):
        p=self.p
        if self.mode.get()=="film":
            if tag=="parallel":p.update(p=0,m=0,a=0)
            elif tag=="cross":p.update(p=0,m=0,a=90)
            else:
                self.count.set(3);p.update(p=0,m=45,a=90);self.change_mode();return
        else:
            if tag=="cross":p["a"]=(p["p"]+90)%180
            elif tag=="dark":p["a"]=(p["p"]+rotation(p["l"],p["c"])+90)%180
            else:p["c"]=0
        self.sync();self.render()
    def stop(self):
        self.running=False
        if self.job is not None:self.root.after_cancel(self.job);self.job=None
        self.playbtn.configure(text="Start")
    def play(self):
        if self.running:self.stop();return
        self.running=True;self.last=time.monotonic();self.playbtn.configure(text="Pause");self.tick()
    def tick(self):
        self.job=None
        if not self.running:return
        now=time.monotonic();self.tau=(self.tau+(now-self.last)*self.speed)%1;self.last=now;self.update_waves();self.canvas.draw_idle();self.job=self.root.after(70,self.tick)
    def rewind(self):self.stop();self.tau=0.;self.update_waves();self.canvas.draw_idle()
    def reset(self):
        self.stop();self.params={"film":{z[0]:z[-1] for z in BASE},"sugar":{z[0]:z[-1] for z in SUGAR}};self.speed=1;self.tau=0;self.mode.set("film");self.count.set(2);self.change_mode()
    def close(self):self.stop();self.root.destroy()
    def press(self,event):
        if event.button!=1 or event.inaxes is not self.scene or event.xdata is None:return
        for k,x in self.positions.items():
            z=(event.xdata-x)/.43;y=event.ydata+.28*z
            if abs(z)<=1.1 and abs(y)<=1.1:self.dragging=k;self.drag(event);break
    def drag(self,event):
        if self.dragging is None or event.inaxes is not self.scene or event.xdata is None:return
        a=angle_at(event.xdata-self.positions[self.dragging],event.ydata)
        if a is not None:self.set(self.dragging,float(round(a)%180))
    def release(self,event):self.dragging=None
    def axes(self,a,title,xlab,ylab):
        a.clear();a.set_title(title,fontsize=11,color=NAVY,pad=7);a.set_xlabel(xlab,fontsize=10);a.set_ylabel(ylab,fontsize=10);a.tick_params(labelsize=9)
        for axis in (a.xaxis,a.yaxis):
            axis.set_major_locator(MaxNLocator(5));axis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
        a.grid(True,color=GRID,linewidth=.7);a.set_axisbelow(True)
    def film(self,x,k,name):
        a=self.scene;b=self.p[k];self.positions[k]=x
        corners=np.array([project(x,y,z) for y,z in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        a.add_patch(Polygon(corners,closed=True,facecolor="#c5dae0",edgecolor=NAVY,alpha=.76,lw=1.6,zorder=2))
        
        d=vec(b);xx,yy=project(x,[-.93*d[0],.93*d[0]],[-.93*d[1],.93*d[1]])
        a.plot(xx,yy,color=NAVY,lw=2.3,zorder=4);a.plot(*project(x,.86*d[0],.86*d[1]),"o",mfc="white",mec=NAVY,ms=6,zorder=6)
        a.text(x,1.48,name,fontsize=10,color=NAVY,ha="center",weight="bold");a.text(x,-1.47,fmt(b,1)+"° · drehen",fontsize=9,color=MUTED,ha="center")
    def render(self):
        film=self.mode.get()=="film";p=self.p;n=self.count.get()
        if film:
            angles,powers=chain(n,p["p"],p["m"],p["a"])
            elems=[("p","Polarisator")]+([("m","Zwischenfolie")] if n==3 else [])+([("a","Analysator")] if n>=2 else [])
            end=2.25*len(elems);xs=[2.25*j for j in range(len(elems))]
            labels=["Lampe"]+["Folie 1"]+(["Folie 2"] if n==3 else [])+(["Analysator"] if n>=2 else [])
        else:
            angles,powers=sugar_chain(p["p"],p["a"],p["l"],p["c"]);elems=[("p","Polarisator"),("s","Zuckerlösung"),("a","Analysator")]
            xs=[0,2.25,4.5];end=6.75;labels=["Lampe","Polarisator","Lösung","Analysator"]
        a=self.scene;a.clear();a.set_title("Schrägansicht (E-Feld) · Folien mit Maus drehen",fontsize=11,color=NAVY,pad=7);a.set_xlim(-2.2,end+.75);a.set_ylim(-1.7,1.8);a.axis("off")
        a.plot([-2,end],[0,0],c=MUTED,lw=.8,zorder=1);a.annotate("",xy=(end-.7,-1.15),xytext=(end-1.6,-1.15),arrowprops={"arrowstyle":"->","color":MUTED})
        a.text(end-1.15,-1.39,r"$+x$",ha="center",fontsize=9,color=MUTED)
        # Coordinate triad: +y upwards; +z projected towards lower right.
        x0=-1.85;y0=-1.12
        for dx,dy,l in [(0,.46,r"$+y$"),(.25,-.16,r"$+z$")]:a.annotate("",xy=(x0+dx,y0+dy),xytext=(x0,y0),arrowprops={"arrowstyle":"->","color":MUTED});a.text(x0+dx+.02,y0+dy+.02,l,fontsize=8,color=MUTED)
        a.add_patch(Circle((-1.95,0),.15,facecolor="#f4c45c",edgecolor=ORANGE,zorder=5));a.text(-1.55,1.47,"Lampe",fontsize=9,ha="center",color=NAVY,weight="bold")
        # A representative ensemble, not simultaneous coherent components.
        for j,b in enumerate((16,84,135,43,108)):
            x=-1.5+j*.29;v=.49*vec(b);xx,yy=project(x,[-v[0],v[0]],[-v[1],v[1]])
            a.plot(xx,yy,c=ORANGE,lw=1.5,zorder=4)
        a.text(-1.55,1.15,"unpolarisiert",ha="center",fontsize=9,color=MUTED)
        self.positions={}
        for x,(k,label) in zip(xs,elems):
            if k!="s":self.film(x,k,label)
            else:
                for xx in (x-.48,x+.48):
                    corners=np.array([project(xx,y,z) for y,z in [(-.72,-.72),(.72,-.72),(.72,.72),(-.72,.72)]])
                    a.add_patch(Polygon(corners,closed=True,facecolor="#b6e0e8",edgecolor="#37818f",alpha=.55,zorder=2))
                for y,z in [(-.72,-.72),(.72,-.72),(.72,.72),(-.72,.72)]:
                    a.plot(*np.array([project(x-.48,y,z),project(x+.48,y,z)]).T,color="#37818f",lw=1)
                a.text(x,1.48,label,fontsize=10,color=NAVY,ha="center",weight="bold")
                a.text(x,-1.47,"Drehung "+fmt(rotation(p["l"],p["c"]),2)+"°",fontsize=9,color=MUTED,ha="center")
        self.waves=[];amplitudes=signed_fields(angles,not film)
        for j,x in enumerate(xs):
            left=x+.06;right=xs[j+1]-.06 if j+1<len(xs) else end-.1
            color=[GREEN,BLUE,PURPLE][j];a.text((left+right)/2,1.05,fmt(100*powers[j+1],2)+" %",ha="center",fontsize=10,color=color,weight="bold")
            line,=a.plot([],[],c=color,lw=2.2,zorder=5)
            if not film and j==0:right=xs[1]-.48
            if not film and j==1:left=xs[1]+.48
            self.waves.append((line,left,right,angles[j],angles[j],amplitudes[j]))
        if not film:
            wave,=a.plot([],[],c="#23878e",lw=2.2,zorder=5);self.waves.append((wave,xs[1]-.48,xs[1]+.48,angles[0],angles[1],amplitudes[0]))
        # Display physical intensity on dark screen, perceptual brightness approximated.
        corners=np.array([project(end,y,z) for y,z in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        a.add_patch(Polygon(corners,closed=True,facecolor="#202a34",edgecolor=NAVY,lw=1.2,zorder=2))
        t=np.linspace(0,2*np.pi,100);brightness=powers[-1]**(1/2.2);a.fill(*project(end,.74*np.cos(t),.74*np.sin(t)),color=(brightness,brightness,brightness),zorder=3)
        a.text(end,1.48,"Schirm",ha="center",fontsize=10,color=NAVY,weight="bold");a.text(end,-1.47,fmt(100*powers[-1],3)+" %",ha="center",fontsize=10,color=NAVY,weight="bold")
        self.update_waves()
        ax=self.intax;self.axes(ax,"Intensität entlang des Lichtwegs","Position",r"$I/I_0$ / %")
        bars=ax.bar(range(len(powers)),100*np.array(powers),color=[ORANGE,GREEN,BLUE,PURPLE][:len(powers)],width=.62)
        ax.set_xticks(range(len(labels)),labels,rotation=12 if len(labels)>3 else 0);ax.set_ylim(0,113)
        for j,v in enumerate(powers):ax.text(j,100*v+3,fmt(100*v,2)+" %",ha="center",fontsize=9)
        ax=self.malax;self.axes(ax,"Malus: letzte Folie drehen",r"$\beta$ / °",r"$I/I_0$ / %")
        xx=np.linspace(0,180,361)
        if film and n==1:yy=np.full_like(xx,50.);current=p["p"]
        else:yy=100*malus(powers[-2],xx-angles[-2]);current=p["a"]
        ax.plot(xx,yy,c=BLUE,lw=2);ax.scatter(current,100*powers[-1],color=RED,zorder=5);ax.set(xlim=(0,180),ylim=(0,53));ax.set_xticks([0,45,90,135,180]);ax.set_yticks([0,10,20,30,40,50])
        if film:
            msg="Schirm:  $I/I_0$ = "+fmt(100*powers[-1],3)+" %\nAbsorbiert: "+fmt(100*(1-powers[-1]),3)+" %"
            if n==3:msg+="\nZwischenfolie  $I/I_0$ = "+fmt(100*powers[2],3)+" %"
            msg+="\nErste Folie:  50 % unabhängig vom Winkel"
        else:
            rot=rotation(p["l"],p["c"]);dark=(p["p"]+rot+90)%180;err=((p["a"]-dark+90)%180)-90
            msg="Drehwinkel  $\\alpha$ = "+fmt(rot,3)+"°\n$[\\alpha]$ = 66,5 °·mL/(dm·g)\nDunkel bei  "+fmt(dark,3)+"° (mod 180°)\nAbweichung: "+fmt(err,3)+"°\nSchirm: "+fmt(100*powers[-1],3)+" %"
        if not film and abs(err)<.05:
            msg+="\nBestimmt: "+fmt((((p["a"]-p["p"])%180)-90)/(SPEC_ROT*p["l"]),4)+" g/mL" if rot>1e-9 else "\nBestimmt: 0 g/mL"
        self.read.set(msg);self.canvas.draw_idle()
    def update_waves(self):
        for line,left,right,b0,b1,amp in getattr(self,"waves",[]):
            x=np.linspace(left,right,220);v=np.deg2rad(np.linspace(b0,b1,220));f=.72*amp*np.cos(2*np.pi*(x-self.tau))
            xx,yy=project(x,np.cos(v)*f,np.sin(v)*f);line.set_data(xx,yy);line.set_visible(abs(amp)>1e-6)
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()
