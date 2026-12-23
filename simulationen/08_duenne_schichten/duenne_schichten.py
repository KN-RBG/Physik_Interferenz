#!/usr/bin/env python3
"""IF08 – Interferenz an dünnen Schichten. Python 3, NumPy, Matplotlib, Tkinter.
Verlustfreie isotrope Schicht, s-Polarisation, keine Totalreflexion im Bedienbereich.
"""
import math
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import Rectangle
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans","font.size":10,
                            "axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
NAVY="#16384d";INK="#253946";BLUE="#246da3";RED="#c83d42";GREEN="#21815e";GOLD="#bb751b"
LIGHT="#f1f6fa";BG="#e8eff4";GRID="#d9e3eb"
DEFAULT={"d":.32,"n0":1.,"n1":1.46,"n2":1.,"lam":550.,"theta":20.,"lc":50.,"span":1.}
SPEC=(("d","Schichtdicke","d","µm",0,10,.01),("n0","Umgebung","n₀","",1,1.5,.01),
      ("n1","Schicht","n₁","",1,2.5,.01),("n2","Substrat","n₂","",1,2.5,.01),
      ("lam","Wellenlänge","λ","nm",380,780,1),("theta","Einfallswinkel","θ₀","°",0,40,1),
      ("lc","Kohärenzlänge","L","µm",.05,100,.05),("span","Dickenvariation","Δd","µm",0,5,.05))
PATTERNS=("Gleichmäßige Schicht","Dickenkeil","Dickenringe","Neigungsringe")
LIGHTS=("Weißes Licht","Monochromatisch")
COHERENCE=("Kohärent","Endliche Kohärenz","Inkohärent")
def fmt(v,n=3):
    if not math.isfinite(float(v)):return "–"
    if abs(v)<5e-14:v=0.
    raw=f"{v:.{n}f}";return (raw.rstrip("0").rstrip(".") if n else raw).replace(".",",") or "0"
def tick(v,pos=None):return fmt(v,2)
def mt(v,n=3):return fmt(v,n).replace(",",r"{,}")
def optical(n0,n1,n2,theta):
    """Snell, s Fresnel reflection of electric field, all propagating."""
    u=n0*np.sin(np.radians(theta))
    if np.any(np.abs(u)>=min(n1,n2)):raise ValueError("Totalreflexion außerhalb des Modells")
    c0=np.cos(np.radians(theta));c1=np.sqrt(1-(u/n1)**2);c2=np.sqrt(1-(u/n2)**2)
    a,b,c=n0*c0,n1*c1,n2*c2
    return c1,c2,(a-b)/(a+b),(b-c)/(b+c)
def response(d,n0,n1,n2,lam,theta,lc=50.,mode="Kohärent"):
    """d, lc in µm; vacuum λ in nm. Real external incidence in degrees.
    Finite coherence: phenomenological convex blend of fully coherent Airy
    and incoherent multiple-intensity limits, V=exp[-(OPD/Lc)^2]."""
    c1,c2,r01,r12=optical(n0,n1,n2,theta)
    opd=2*n1*np.asarray(d)*c1
    z=np.exp(2j*np.pi*opd/(np.asarray(lam)*.001))
    r=(r01+r12*z)/(1+r01*r12*z)
    Rcoh=np.abs(r)**2
    a,b=r01*r01,r12*r12
    Rinc=a+(1-a)**2*b/(1-a*b)
    if mode=="Kohärent":V=np.ones_like(opd)
    elif mode=="Inkohärent":V=np.where(opd==0,1.,0.)  # d=0 → direct interface
    else:V=np.exp(-(opd/lc)**2)
    R=np.clip(V*Rcoh+(1-V)*Rinc,0,1)
    return R,1-R,opd,V
def cmf(w):
    # Smooth approximate CIE 1931 2° matching functions, piecewise Gaussian fit.
    w=np.asarray(w)
    def g(mu,l,r):
        x=(w-mu)*np.where(w<mu,l,r)
        return np.exp(-x*x/2)
    x=1.056*g(599.8,.0264,.0323)+.362*g(442.,.0624,.0374)-.065*g(501.1,.049,.0382)
    y=.821*g(568.8,.0213,.0247)+.286*g(530.9,.0613,.0322)
    z=1.217*g(437.,.0845,.0278)+.681*g(459.,.0385,.0725)
    XYZ=np.stack((x,y,z),axis=-1)
    return XYZ
WL=np.linspace(380,780,801);CMF=cmf(WL);M=np.array([[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.2040,1.0570]])
WHITE=np.sum(CMF,axis=0)@M.T
def rgb_from_spectrum(R):
    """Relative spectral irradiance → approximate sRGB, equal-energy illuminant.
    White-balanced to equal energy, fixed reference brightness; no per-pixel normalization."""
    lin=(np.asarray(R)@CMF)@M.T/WHITE
    return gamma(lin)
def gamma(lin):
    lin=np.clip(lin,0,1)
    return np.where(lin<=.0031308,12.92*lin,1.055*lin**(1/2.4)-.055)
def mono_rgb(lam,R):
    raw=cmf(lam)@M.T
    lin=np.clip(raw,0,None);lin=lin/max(float(np.max(lin)),1e-12)
    return gamma(np.asarray(R)[...,None]*lin)
def pattern_field(d,theta,span,pattern,size=181):
    xx,yy=np.meshgrid(np.linspace(-1,1,size),np.linspace(-1,1,size))
    rad=np.minimum(1,np.hypot(xx,yy))
    if pattern=="Dickenkeil":D=d+span*(xx+1)/2;A=np.full_like(D,theta)
    elif pattern=="Dickenringe":D=d+span*rad**2;A=np.full_like(D,theta)
    elif pattern=="Neigungsringe":D=np.full_like(xx,d);A=theta*rad
    else:D=np.full_like(xx,d);A=np.full_like(xx,theta)
    return D,A
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("08 – Interferenz an dünnen Schichten");root.geometry("1280x800");root.minsize(910,650)
        root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        st=ttk.Style(root);st.theme_use("clam")
        for cl in ("TFrame","TLabel","TCheckbutton","TRadiobutton"):st.configure(cl,background=LIGHT,foreground=INK)
        st.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19)
        st.configure("TButton",padding=(5,3));st.configure("Primary.TButton",background=BLUE,foreground="white")
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="08 – Interferenz an dünnen Schichten",bg=NAVY,fg="white",font=("DejaVu Sans",15,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Interferenz · Reflexion und Transmission (s-Polarisation)",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,padding=4,width=260);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(2,2,height_ratios=[1,1]);self.sketch=self.fig.add_subplot(gs[0,0]);self.spec=self.fig.add_subplot(gs[0,1]);self.thick=self.fig.add_subplot(gs[1,0]);self.screen=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.resize),add="+")
        self.p=dict(DEFAULT);self.pending=None;self.syncing=False
        self.pattern=tk.StringVar(value=PATTERNS[0]);self.light=tk.StringVar(value=LIGHTS[0]);self.coherence=tk.StringVar(value=COHERENCE[0])
        self.msg=tk.StringVar(value="")
        for label,var,options,key in [("Schirmmuster",self.pattern,PATTERNS,"pattern"),("Lichtquelle",self.light,LIGHTS,"light"),("Kohärenzmodell",self.coherence,COHERENCE,"coherence")]:
            row=ttk.Frame(self.left);row.pack(fill="x",pady=(1,1))
            ttk.Label(row,text=label,font=("DejaVu Sans",9)).pack(anchor="w")
            cb=ttk.Combobox(row,textvariable=var,values=options,state="readonly");cb.pack(fill="x");cb.bind("<<ComboboxSelected>>",lambda e:self.mode_change());setattr(self,key+"_box",cb)
        self.values={};self.fields={};self.sliders={};self.entries={}
        for spec in SPEC:self.add_row(*spec)
        self.reset_btn=ttk.Button(self.left,text="Startwerte",command=self.reset,style="Primary.TButton");self.reset_btn.pack(fill="x",pady=(4,0))
        ttk.Label(self.left,textvariable=self.msg,foreground=RED,wraplength=246,font=("DejaVu Sans",9)).pack(anchor="w")
        self.mode_change();self.draw()
    def resize(self):
        w=self.canvas.get_tk_widget();ww,hh=w.winfo_width(),w.winfo_height()
        if ww>30 and hh>30 and (abs(self.fig.bbox.width-ww)>1 or abs(self.fig.bbox.height-hh)>1):
            self.fig.set_size_inches(ww/self.fig.dpi,hh/self.fig.dpi,forward=False);self.canvas.draw_idle()
    def add_row(self,key,description,symbol,unit,lo,hi,step):
        ttk,tk=self.ttk,self.tk
        f=ttk.Frame(self.left);f.pack(fill="x",pady=(1,0));row=ttk.Frame(f);row.pack(fill="x")
        ttk.Label(row,text=description).pack(side="left")
        if symbol:tk.Label(row,text="  "+symbol,font=("DejaVu Sans",10,"italic"),bg=LIGHT,fg=INK).pack(side="left")
        if unit:ttk.Label(row,text=" / "+unit).pack(side="left")
        r=ttk.Frame(f);r.pack(fill="x");v=self.p[key]
        dv=tk.DoubleVar(value=v);sv=tk.StringVar(value=fmt(v));self.values[key]=dv;self.fields[key]=sv
        slider=ttk.Scale(r,from_=lo,to=hi,variable=dv,command=lambda raw:self.slide(key,float(raw),lo,hi,step));slider.pack(side="left",fill="x",expand=True,padx=(0,5));self.sliders[key]=slider
        e=ttk.Entry(r,width=7,justify="right",textvariable=sv);e.pack(side="left");self.entries[key]=e
        e.bind("<Return>",lambda ev:self.entry(key,lo,hi));e.bind("<FocusOut>",lambda ev:self.entry(key,lo,hi))
    def slide(self,k,v,lo,hi,s):
        if not self.syncing:self.change(k,min(hi,max(lo,lo+round((v-lo)/s)*s)))
    def entry(self,k,lo,hi):
        try:
            v=float(self.fields[k].get().replace(",","."))
            if not math.isfinite(v):raise ValueError()
        except ValueError:
            self.fields[k].set(fmt(self.values[k].get()));self.msg.set("Ungültige Eingabe.");return
        self.change(k,min(hi,max(lo,v)))
    def sync(self,k,v):
        self.syncing=True;self.values[k].set(v);self.fields[k].set(fmt(v));self.syncing=False
    def change(self,k,v):
        self.msg.set("");self.p[k]=v;self.sync(k,v);self.request_draw()
    def mode_change(self):
        for k,active in (("span",self.pattern.get() in PATTERNS[1:3]),("lc",self.coherence.get()==COHERENCE[1])):
            s="normal" if active else "disabled";self.sliders[k].configure(state=s);self.entries[k].configure(state=s)
        self.request_draw()
    def reset(self):
        self.p=dict(DEFAULT)
        for k,v in self.p.items():self.sync(k,v)
        self.pattern.set(PATTERNS[0]);self.light.set(LIGHTS[0]);self.coherence.set(COHERENCE[0]);self.msg.set("");self.mode_change()
    def request_draw(self):
        if self.pending is None:self.pending=self.root.after_idle(self.draw)
    def common(self,ax,xlabel=None,ylabel=None):
        ax.clear();ax.set_facecolor("white");ax.tick_params(colors=INK,labelsize=9)
        for s in ax.spines.values():s.set_color(GRID)
        ax.xaxis.set_major_formatter(FuncFormatter(tick));ax.yaxis.set_major_formatter(FuncFormatter(tick))
        ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(5))
        if xlabel:ax.set_xlabel(xlabel,color=INK)
        if ylabel:ax.set_ylabel(ylabel,color=INK)
    def draw(self):
        self.pending=None
        d,n0,n1,n2,lam,theta,lc,span=(self.p[k] for k in ("d","n0","n1","n2","lam","theta","lc","span"))
        mode=self.coherence.get()
        R,T,opd,V=(float(v) for v in response(d,n0,n1,n2,lam,theta,lc,mode))
        c1,c2,r01,r12=optical(n0,n1,n2,theta);theta1=math.degrees(math.acos(c1));theta2=math.degrees(math.acos(c2))
        ax=self.sketch;self.common(ax);ax.set_axis_off();ax.set(xlim=(-2.5,5.6),ylim=(-2.4,2.6));ax.set_aspect("equal",adjustable="box")
        t0=math.tan(math.radians(theta));t1=math.tan(math.radians(theta1));t2=math.tan(math.radians(theta2))
        H=min(1.,2.2/max(2*t1,.001)) if d>0 else 0.
        if H>0:ax.add_patch(Rectangle((-2.5,-H),8.1,H,facecolor="#dcecf2",edgecolor=GRID))
        ax.add_patch(Rectangle((-2.5,-2.4),8.1,2.4-H,facecolor="#eef1f3",edgecolor=GRID))
        ax.plot([-2.5,5.6],[0,0],c=INK,lw=.9)
        if H>0:ax.plot([-2.5,5.6],[-H,-H],c=INK,lw=.9)
        x0=-.6;x1=x0+H*t1;x2=x0+2*H*t1;sep=.10 if theta==0 and H>0 else 0
        def ray(a,b,c,lw=1.8):
            ax.annotate("",xy=b,xytext=a,arrowprops=dict(arrowstyle="->",color=c,lw=lw,shrinkA=0,shrinkB=0))
        ray((x0-1.6*t0,1.6),(x0,0),INK)
        rdirect=(n0*math.cos(math.radians(theta))-n2*c2)/(n0*math.cos(math.radians(theta))+n2*c2)
        sr01=r01 if H>0 else rdirect
        if abs(sr01)>1e-12:ray((x0-sep,0),(x0+1.2*t0-sep,1.2),BLUE)
        if H>0:
            ray((x0,0),(x1,-H),GOLD)
            if abs(r12)>1e-12:
                ray((x1,-H),(x2,0),RED);ray((x2+sep,0),(x2+1.2*t0+sep,1.2),RED)
        ext2=min(1.05,1.8/max(t2,.1))
        ray((x1,-H),(x1+ext2*t2,-H-ext2),GREEN)
        ax.plot([x0,x0],[0,1.45],ls=":",color="#7c8f99")
        if H>0:
            ax.annotate("",xy=(4.8,0),xytext=(4.8,-H),arrowprops=dict(arrowstyle="<->",color=INK))
            ax.text(4.95,-H/2,r"$d$",va="center",color=INK)
        layers=[(2.1,0,n0),(-1.85,2,n2)]
        if H>0:layers.insert(1,(-H/2,1,n1))
        for yy,num,val in layers:
            ax.text(-2.2,yy,rf"$n_{num}={mt(val)}$",ha="left",va="center",color=INK,fontsize=9)
        def jump(r):
            return "—" if abs(r)<1e-12 else ("π" if r<0 else "0")
        ax.text(3,1.95,("Sprung 1: " if H>0 else "Sprung: ")+jump(sr01),color=BLUE,fontsize=9)
        if H>0:
            ax.text(3,1.50,"Sprung 2: "+jump(r12),color=RED,fontsize=9)
            ax.text(3,1.05,rf"$\theta_1={mt(theta1,1)}^\circ$",color=GOLD,fontsize=9)
        ax.text(3,-1.85,"Transmission",color=GREEN,fontsize=9)
        ax.set_title("Strahlskizze · nicht maßstäblich" if H>0 else "Strahlskizze · direkte Grenzfläche",fontsize=10,color=INK)
        phase_delta=(int(r12<0)-int(r01<0))*180 if H>0 and abs(r01*r12)>1e-14 else None
        formula=rf"$\Delta s_\mathrm{{opt}}=2 n_1d\cos\theta_1={mt(opd)}\,\mathrm{{\mu m}}$"
        if phase_delta is not None:formula+=rf"\n$\Delta\varphi={mt(360*opd/(lam*.001)+phase_delta,1)}^\circ$"
        else:formula+="\nKein wirksames Zweistrahlpaar"
        ax.text(.5,-.025,formula.replace(r"\n","\n"),ha="center",va="top",transform=ax.transAxes,color=INK,fontsize=9)
        ax=self.spec;self.common(ax,r"$\lambda\,/\,\mathrm{nm}$",r"$R,\,T\,/\,\%$")
        sr,st,_,_=response(d,n0,n1,n2,WL,theta,lc,mode)
        ax.plot(WL,sr*100,color=BLUE,lw=2,label="Reflexion");ax.plot(WL,st*100,color=GREEN,lw=1.5,label="Transmission")
        ax.axvline(lam,color=RED,ls="--",lw=1);ax.scatter([lam],[100*R],color=RED,zorder=4)
        ax.set(xlim=(380,780),ylim=(0,103));ax.grid(color=GRID,alpha=.7);ax.legend(loc="center right",fontsize=8)
        ax.set_title(r"Spektrum · $R="+mt(100*R,2)+r"\,\%$ · $T="+mt(100*T,2)+r"\,\%$",fontsize=10,color=INK)
        ax=self.thick;self.common(ax,r"$d\,/\,\mathrm{\mu m}$",r"$R,\,T\,/\,\%$")
        dmax=max(1.0,d*1.15,d+span if self.pattern.get() in PATTERNS[1:3] else 0)
        dd=np.linspace(0,dmax,1600)
        dr,dt,_,dv=response(dd,n0,n1,n2,lam,theta,lc,mode)
        ax.plot(dd,dr*100,c=BLUE,lw=1.7,label="R");ax.plot(dd,dt*100,c=GREEN,lw=1.4,label="T")
        if mode==COHERENCE[1]:ax.plot(dd,dv*100,c=GOLD,ls="--",lw=1.2,label="Kohärenzgewicht")
        ax.axvline(d,c=RED,ls="--",lw=1);ax.scatter([d],[100*R],c=RED,zorder=4)
        ax.set(xlim=(0,dmax),ylim=(0,103));ax.grid(color=GRID,alpha=.7);ax.legend(loc="center right",fontsize=8)
        ax.set_title(r"Intensitätsanteile bei $\lambda="+fmt(lam,0)+r"\,\mathrm{nm}$",fontsize=10,color=INK)
        ax=self.screen;self.common(ax);ax.set_axis_off()
        # compute radial/stripe lookup table instead of allocating spectral tensor at full image size
        p=self.pattern.get()
        xx,yy=np.meshgrid(np.linspace(-1,1,181),np.linspace(-1,1,181));rad=np.minimum(1,np.hypot(xx,yy))
        q=(xx+1)/2 if p==PATTERNS[1] else rad**2 if p==PATTERNS[2] else rad if p==PATTERNS[3] else np.zeros_like(xx)
        t=np.linspace(0,1,512);D=d+span*t if p in PATTERNS[1:3] else np.full_like(t,d)
        A=theta*t if p==PATTERNS[3] else np.full_like(t,theta)
        if self.light.get()==LIGHTS[0]:
            rr,_,_,_=response(D[:,None],n0,n1,n2,WL[None,:],A[:,None],lc,mode);rgb=rgb_from_spectrum(rr)
        else:
            rr,_,_,_=response(D,n0,n1,n2,lam,A,lc,mode);rgb=mono_rgb(lam,rr)
        rgbimg=rgb[np.minimum(511,np.round(q*511).astype(int))]
        if p in PATTERNS[2:]:rgbimg=np.where((np.hypot(xx,yy)>1)[...,None],0,rgbimg)
        ax.imshow(rgbimg,extent=(-1,1,-1,1),origin="lower",interpolation="bilinear");ax.set_aspect("equal",adjustable="box")
        ax.set_title("Reflexionsfarbe · "+p,fontsize=10,color=INK)
        if p==PATTERNS[3]:note="Mitte: 0° · Rand: "+fmt(theta)+"°"
        elif p in PATTERNS[1:3]:note="Dicke "+fmt(d)+"…"+fmt(d+span)+" µm"
        else:note="Gleichmäßige Dicke "+fmt(d)+" µm"
        ax.text(.5,-.025,note+" · idealisiert",ha="center",va="top",transform=ax.transAxes,fontsize=9,color=INK)
        self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();app=App(root);root.mainloop()
