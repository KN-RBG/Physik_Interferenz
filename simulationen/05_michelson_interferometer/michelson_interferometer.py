#!/usr/bin/env python3
"""IF05 – Michelson-Interferometer, selbstständiges Python/Tk/NumPy/Matplotlib."""
import math
import sys
import time
import unittest
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
from matplotlib.ticker import FuncFormatter, MaxNLocator
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans",
                            "font.size":10,"axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
NAVY="#16384d"; BG="#e8eff4"; LIGHT="#f1f6fa"; INK="#253946"; GRID="#d9e3eb"
BLUE="#246da3"; RED="#c83d42"; GREEN="#21815e"; GOLD="#c58b30"
MODES=("1 · Ultraschall – Mitte","2 · Laser – Interferenzringe")
# wavelength and displacement in displayed units, conversion to SI by unit scale.
SCALE=(1e-3,1e-6)
C_SOUND=343.
def fmt(x,n=3):
    return f"{float(x):.{n}f}".rstrip("0").rstrip(".").replace(".",",") or "0"
def tick(x,pos=None): return fmt(x,3)
def entry_fmt(x): return fmt(x,5)
def path_difference(rho,a,d):
    """Signed exact path difference for sources at axial distances a±d.
    d is mirror displacement, hence on-axis optical path difference 2*d.
    Rationalized difference prevents catastrophic cancellation when d << a.
    """
    if a<=abs(d): raise ValueError("Both virtual sources must lie before screen")
    rho=np.asarray(rho,dtype=float)
    return 4*a*d/(np.hypot(a+d,rho)+np.hypot(a-d,rho))
def intensity(delta,wavelength,phase_deg=0):
    """Equal coherent arm fields; normalized detected intensity in [0,1].
    Phase offset includes beam splitter/reflection phase, zero = bright equal arms.
    """
    if wavelength<=0: raise ValueError("Wavelength must be positive")
    q=np.remainder(np.asarray(delta,dtype=float)/wavelength+phase_deg/360,1.)
    return np.cos(np.pi*q)**2
def ring_curve(rho,a,d,wavelength,phase_deg=0): return intensity(path_difference(rho,a,d),wavelength,phase_deg)
def fringes(d,d0,wavelength):
    """Signed number of full displacement periods relative to an arbitrary marker."""
    cycles=2*(d-d0)/wavelength
    return (1 if cycles>=0 else -1)*math.floor(abs(cycles)+1e-10)
def last_equal_phase(d,d0,wavelength):
    n=fringes(d,d0,wavelength)
    return n,d0+n*wavelength/2
def spectrum_axis(mode):
    # All interactive controls store lengths in display units.
    if mode==0:return (("w","Wellenlänge",r"\lambda","mm",4,15,.025,8.575),
                       ("d","Spiegelverschiebung",r"\Delta s","mm",-60,60,.025,0),
                       ("p","Bezugsphase",r"\varphi_0","°",-180,180,5,0))
    return (("w","Wellenlänge",r"\lambda","nm",380,780,1,633),
            ("d","Spiegelverschiebung",r"\Delta s","µm",-120,120,.025,25),
            ("a","Schirmabstand",r"a","cm",20,80,1,35),
            ("r","Schirmradius",r"\rho_{\max}","cm",5,15,.5,12),
            ("p","Bezugsphase",r"\varphi_0","°",-180,180,5,0))
def defaults(mode):return {x[0]:x[-1] for x in spectrum_axis(mode)}
def wavelength(mode,p):return p["w"]*(1e-3 if mode==0 else 1e-9)
def displacement(mode,p):return p["d"]*SCALE[mode]

class MathLabel:
    """Small vector-math label rasterized with MathText at the Tk device density."""
    def __init__(self,parent,formula):
        import tkinter as tk
        from PIL import Image,ImageTk
        from matplotlib.mathtext import math_to_image
        from io import BytesIO
        from matplotlib.font_manager import FontProperties
        dpi=max(90,float(parent.winfo_fpixels("1i")))
        b=BytesIO();math_to_image("$"+formula+"$",b,prop=FontProperties(size=10),dpi=dpi,format="png",color=INK)
        b.seek(0)
        self.img=ImageTk.PhotoImage(Image.open(b).convert("RGBA"),master=parent)
        self.label=tk.Label(parent,image=self.img,bg=LIGHT,bd=0,padx=0)
        self.label.pack(side="left",padx=3)
        self.label.image=self.img
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("05 – Michelson-Interferometer")
        root.geometry("1280x760");root.minsize(1000,650);root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        st=ttk.Style(root);st.theme_use("clam");st.configure("TFrame",background=LIGHT);st.configure("TLabel",background=LIGHT,foreground=INK)
        st.configure("TButton",padding=(4,3));st.configure("Primary.TButton",background=BLUE,foreground="white")
        st.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19)
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="05 – Michelson-Interferometer",bg=NAVY,fg="white",font=("DejaVu Sans",16,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Interferenzphänomene · Doppelter Spiegelweg und Interferenzringe",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,width=270,padding=5);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(2,2,height_ratios=[1.17,1],wspace=.04,hspace=.04)
        self.ax=[self.fig.add_subplot(gs[i,j]) for i in range(2) for j in range(2)]
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:self.root.after_idle(self.sync_canvas_size),add="+")
        ttk.Label(self.left,text="Versuch",font=("DejaVu Sans",11,"bold")).pack(anchor="w")
        self.mode=0;self.mode_var=tk.StringVar(value=MODES[0]);self.mode_box=ttk.Combobox(self.left,state="readonly",values=MODES,textvariable=self.mode_var)
        self.mode_box.pack(fill="x",pady=(2,4));self.mode_box.bind("<<ComboboxSelected>>",self.change_mode)
        self.controls=ttk.Frame(self.left);self.controls.pack(fill="both",expand=True)
        self.p=defaults(0);self.marker=0.;self.running=False;self.speed=1.;self.last=time.monotonic();self.syncing=False;self.pending=None;self.message=""
        self.build_controls();self.draw()
        self.timer_id=root.after(90,self.timer);root.protocol("WM_DELETE_WINDOW",self.close)
    def sync_canvas_size(self):
        widget=self.canvas.get_tk_widget();w,h=widget.winfo_width(),widget.winfo_height()
        if w>30 and h>30 and (abs(self.fig.bbox.width-w)>1 or abs(self.fig.bbox.height-h)>1):
            self.fig.set_size_inches(w/self.fig.dpi,h/self.fig.dpi,forward=False)
            self.canvas.draw_idle()
    def close(self):
        self.running=False
        if self.pending:self.root.after_cancel(self.pending)
        self.root.after_cancel(self.timer_id);self.root.destroy()
    def change_mode(self,event=None):
        self.mode=MODES.index(self.mode_var.get());self.reset()
    def reset(self):
        self.running=False;self.p=defaults(self.mode);self.marker=self.p["d"];self.speed=1.;self.message=""
        self.build_controls();self.request_draw()
    def rewind(self):
        self.running=False;self.marker=0.;self.change_value("d",0.);self.play.configure(text="Start")
    def set_marker(self):
        self.marker=self.p["d"];self.message="Messnullpunkt gesetzt.";self.request_draw()
    def toggle(self):
        if self.p["d"]>=self.limits["d"][1]:self.rewind()
        self.running=not self.running;self.last=time.monotonic();self.play.configure(text="Pause" if self.running else "Start")
    def build_controls(self):
        tk,ttk=self.tk,self.ttk
        for c in self.controls.winfo_children():c.destroy()
        self.fields={};self.values={};self.sliders={};self.entries={};self.limits={}
        ttk.Label(self.controls,text="Versuchsparameter",font=("DejaVu Sans",11,"bold")).pack(anchor="w")
        for spec in spectrum_axis(self.mode):self.row(*spec[:-1],self.p[spec[0]])
        ttk.Label(self.controls,text="Animation und Messung",font=("DejaVu Sans",11,"bold")).pack(anchor="w",pady=(5,0))
        self.row("speed","Wiedergabetempo","","×",.25,2,.25,self.speed)
        bar=ttk.Frame(self.controls);bar.pack(fill="x",pady=4)
        self.play=ttk.Button(bar,text="Start",command=self.toggle,style="Primary.TButton",width=5);self.play.pack(side="left",expand=True,fill="x")
        self.begin=ttk.Button(bar,text="Anfang",command=self.rewind,width=6);self.begin.pack(side="left",expand=True,fill="x",padx=3)
        self.reset_button=ttk.Button(bar,text="Startwerte",command=self.reset,width=9);self.reset_button.pack(side="left",expand=True,fill="x")
        self.mark_button=ttk.Button(self.controls,text="Messnullpunkt setzen",command=self.set_marker);self.mark_button.pack(fill="x")
        hint="Tempo 1: ein Intensitätszyklus je Sekunde. Direktes Verschieben auch zurück.\nGleiche kohärente Armamplituden."
        ttk.Label(self.controls,text=hint,wraplength=255,justify="left",font=("DejaVu Sans",9)).pack(fill="x",pady=(5,0))
        self.info=tk.StringVar();ttk.Label(self.controls,textvariable=self.info,wraplength=255,foreground=GREEN,font=("DejaVu Sans",9)).pack(fill="x",pady=3)
    def row(self,key,description,symbol,unit,lo,hi,step,current):
        tk,ttk=self.tk,self.ttk
        self.limits[key]=(lo,hi,step)
        row=ttk.Frame(self.controls);row.pack(fill="x",pady=(1,0));label=ttk.Frame(row);label.pack(fill="x")
        ttk.Label(label,text=description).pack(side="left")
        if symbol:MathLabel(label,symbol)
        ttk.Label(label,text=" / "+unit).pack(side="left")
        bar=ttk.Frame(row);bar.pack(fill="x")
        v=tk.DoubleVar(value=current);sv=tk.StringVar(value=entry_fmt(current));self.values[key]=v;self.fields[key]=sv
        slider=ttk.Scale(bar,from_=lo,to=hi,variable=v,command=lambda val,k=key:self.from_slider(k,float(val)))
        slider.pack(side="left",expand=True,fill="x",padx=(0,5));self.sliders[key]=slider
        e=ttk.Entry(bar,textvariable=sv,width=10,justify="right");e.pack(side="right");self.entries[key]=e
        e.bind("<Return>",lambda ev,k=key:self.from_entry(k));e.bind("<FocusOut>",lambda ev,k=key:self.from_entry(k))
    def from_slider(self,k,v):
        if self.syncing:return
        lo,hi,step=self.limits[k];self.change_value(k,min(hi,max(lo,lo+round((v-lo)/step)*step)))
    def from_entry(self,k):
        if k not in self.fields:return
        if self.fields[k].get()==entry_fmt(self.values[k].get()):return
        try:v=float(self.fields[k].get().strip().replace(",","."));assert math.isfinite(v)
        except (ValueError,AssertionError):self.fields[k].set(entry_fmt(self.values[k].get()));self.message="Ungültige Eingabe – letzter gültiger Wert bleibt.";self.request_draw();return
        lo,hi,_=self.limits[k];v=min(hi,max(lo,v))
        if abs(v-self.values[k].get())<1e-11:self.fields[k].set(entry_fmt(v));return
        self.change_value(k,v)
    def change_value(self,k,v,automatic=False):
        self.syncing=True;self.values[k].set(v);self.fields[k].set(entry_fmt(v));self.syncing=False
        if k=="speed":self.speed=v
        else:
            self.p[k]=v
            if k=="d" and not automatic:self.running=False;self.play.configure(text="Start")
            if k in ("w","p"):self.marker=self.p["d"];self.message="Messnullpunkt wegen Parameteränderung neu gesetzt."
        self.request_draw()
    def timer(self):
        now=time.monotonic()
        if self.running:
            step=wavelength(self.mode,self.p)/2/SCALE[self.mode]*self.speed*(now-self.last)
            val=min(self.limits["d"][1],self.p["d"]+step);self.change_value("d",val,True)
            if val>=self.limits["d"][1]:self.running=False;self.play.configure(text="Start")
        self.last=now;self.timer_id=self.root.after(90,self.timer)
    def request_draw(self):
        if self.pending is None:self.pending=self.root.after_idle(self.draw)
    def common(self,ax,xlabel=None,ylabel=None):
        ax.clear();ax.set_facecolor("white");ax.tick_params(colors=INK,labelsize=9)
        for sp in ax.spines.values():sp.set_color(GRID)
        ax.xaxis.set_major_formatter(FuncFormatter(tick));ax.yaxis.set_major_formatter(FuncFormatter(tick))
        ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(5))
        if xlabel:ax.set_xlabel(xlabel,color=INK)
        if ylabel:ax.set_ylabel(ylabel,color=INK)
        ax.grid(color=GRID,linewidth=.7,alpha=.8)
    def schematic(self,ax):
        ax.clear();ax.set(xlim=(0,10),ylim=(0,7));ax.set_aspect("equal");ax.axis("off");ax.set_title("Strahlengang – schematisch",loc="left",color=INK)
        # Input left, beam splitter central, two orthogonal reflected arms and detector below.
        ax.add_patch(Rectangle((.45,3.2),1.25,.6,facecolor="#ecd08b",edgecolor=GOLD,lw=1.3));ax.text(1.1,3.98,"Quelle",ha="center",fontsize=9)
        dshift=.38*self.p["d"]/self.limits["d"][1]
        ax.plot([4.7,5.3],[6.35,6.35],color=INK,lw=4);ax.text(5.5,6.35,"Spiegel 1",va="center",fontsize=9)
        ax.plot([8.9+dshift]*2,[3.07,3.93],color=INK,lw=4);ax.text(8.7,4.35,"Spiegel 2",ha="center",fontsize=9)
        ax.plot([4.67,5.33],[3.17,3.83],color="#86a8b8",lw=5,solid_capstyle="round");ax.text(3.0,4.52,"Strahlteiler",ha="center",fontsize=9);ax.annotate("",xy=(4.72,3.8),xytext=(3.8,4.37),arrowprops={"arrowstyle":"-","color":"#86a8b8","lw":1})
        def arrow(a,b,color,lw=1.8):
            ax.add_patch(FancyArrowPatch(a,b,arrowstyle="->",color=color,lw=lw,mutation_scale=12))
        arrow((1.7,3.5),(4.86,3.5),GOLD)
        arrow((4.92,3.63),(4.92,6.23),GREEN);arrow((5.08,6.23),(5.08,3.62),GREEN)
        arrow((5.15,3.58),(8.78+dshift,3.58),RED);arrow((8.78+dshift,3.42),(5.15,3.42),RED)
        arrow((4.92,3.40),(4.92,1.15),GREEN);arrow((5.08,3.40),(5.08,1.15),RED)
        ax.plot([4.4,5.6],[.98,.98],color=BLUE,lw=5,solid_capstyle="round");ax.text(5.0,.56,"Detektor / Schirm",ha="center",fontsize=9)
        arrow((8.3,2.85),(9.45,2.85),BLUE,1.2);ax.text(8.84,2.12,r"$\Delta s$",ha="center",color=BLUE)
        ax.text(.2,1.62,"Je 50 % Leistung",fontsize=8,color=INK)
        ax.text(7.5,1.42,"Doppelter Weg",ha="center",fontsize=8,color=INK);ax.text(7.5,.93,r"$\delta_0=2\Delta s$",ha="center",fontsize=9,color=INK)
    def ringplot(self,ax):
        p=self.p;w=wavelength(1,p);d=displacement(1,p);a=p["a"]/100;R=p["r"]
        z=np.linspace(-R,R,901);rho=np.hypot(z[:,None],z[None,:])/100
        im=ring_curve(rho,a,d,w,p["p"]);im=np.ma.masked_where(rho>R/100,im)
        from matplotlib.colors import LinearSegmentedColormap
        # A monochrome red-colored pattern; wavelength controls spectral hue.
        def hue(l):
            if l<450:return "#8257ce"
            if l<495:return "#4195e1"
            if l<570:return "#3cbf75"
            if l<590:return "#d8cc25"
            if l<625:return "#ed943b"
            return "#ef4545"
        cmap=LinearSegmentedColormap.from_list("screen",["#10141c",hue(p["w"])]);cmap.set_bad("white")
        self.common(ax,r"$x\,/\,\mathrm{cm}$",r"$y\,/\,\mathrm{cm}$");ax.grid(False);ax.set_title("Schirmbild – normierte Intensität",loc="left",color=INK)
        ax.imshow(im,extent=(-R,R,-R,R),origin="lower",vmin=0,vmax=1,cmap=cmap,interpolation="hanning")
        ax.axhline(0,color="white",lw=.8,alpha=.6,ls="--");ax.set_aspect("equal")
        ax.set_xlim(-R,R);ax.set_ylim(-R,R)
    def virtual_sources(self,ax):
        # schematic visually exaggerates source separation by many orders, correct formula below.
        ax.clear();ax.set(xlim=(0,10),ylim=(-.2,4.5));ax.axis("off");ax.set_title("Virtuelle Quellen und Messpunkt",loc="left",color=INK)
        d=displacement(1,self.p);sx=2.3;spread=1.2*min(1,abs(self.p["d"])/30)
        x1=sx-spread*math.copysign(1,d);x2=sx+spread*math.copysign(1,d)
        ax.plot([8.8,8.8],[.45,4.2],color=BLUE,lw=3);ax.plot([.7,8.8],[.85,.85],color=GRID,ls="--")
        ax.add_patch(Circle((x1,.85),.12,color=GREEN));ax.add_patch(Circle((x2,.85),.12,color=RED))
        if abs(d)>1e-15:
            ax.text(x1,.54,r"$Q_1$",ha="center",color=GREEN);ax.text(x2,1.04,r"$Q_2$",ha="center",color=RED)
        else:ax.text(sx,.48,r"$Q_1=Q_2$",ha="center",color=INK)
        ax.plot([x1,8.8],[.85,3.4],color=GREEN,lw=1.9);ax.plot([x2,8.8],[.85,3.4],color=RED,lw=1.9)
        ax.scatter([8.8],[3.4],color=INK,s=25);ax.text(8.6,3.65,r"$P$",ha="right")
        ax.annotate("",xy=(9.35,3.4),xytext=(9.35,.85),arrowprops={"arrowstyle":"<->","color":BLUE});ax.text(9.45,2.1,r"$\rho$",color=BLUE)
        ax.text(.5,4.04,r"$\delta(\rho)=s_1-s_2$",fontsize=12,color=INK)
        ax.text(.5,3.5,r"$s_{1,2}=\sqrt{(a\pm\Delta s)^2+\rho^2}$",fontsize=11,color=INK)
        delta0=2*d*1e6;val=float(intensity(2*d,wavelength(1,self.p),self.p["p"]))
        ax.text(.5,2.95,rf"$\delta_0={fmt(delta0).replace(chr(44), chr(123)+chr(44)+chr(125))}\ \mathrm{{µm}}$"+"   "+rf"$I(0)/I_{{\max}}={fmt(val).replace(chr(44), chr(123)+chr(44)+chr(125))}$",fontsize=10,color=INK)
        ax.text(.5,.12,"Abstände stark vergrößert; nicht maßstäblich.",fontsize=8,color=INK)
    def measurement(self,ax):
        ax.clear();ax.axis("off");ax.set_title("Wellenlängenmessung",loc="left",color=INK)
        p=self.p;w=wavelength(self.mode,p);d=displacement(self.mode,p);d0=self.marker*SCALE[self.mode];n,d_equal=last_equal_phase(d,d0,w)
        unit="mm" if self.mode==0 else "µm"
        flux=float(intensity(2*d,w,p["p"]))
        lines=[r"$\delta_0=2\Delta s$",
               rf"$I(0)/I_{{\max}}={fmt(flux).replace(',', '{,}')}$",
               rf"$N={abs(n)}$"+" vollständige Intensitätszyklen",
               rf"$|\Delta s_N|={fmt(abs(d_equal-d0)/SCALE[self.mode],4).replace(',','{,}')}\ \mathrm{{{unit}}}$",
               (rf"$\lambda_{{\mathrm{{mess}}}}=2|\Delta s_N|/N={fmt(2*abs(d_equal-d0)/abs(n)/SCALE[self.mode],4).replace(',','{,}')}\ \mathrm{{{unit}}}$" if n else r"$\lambda_{\mathrm{mess}}=2|\Delta s_N|/N$"),
               "Messwert am letzten vollständigen Zyklus;\nvirtuelle Messung ohne Ablesefehler."]
        for i,line in enumerate(lines):ax.text(.04,.93-i*.147,line,transform=ax.transAxes,ha="left",va="top",fontsize=9 if i==5 else 10,color=INK)
    def phaseplot(self,ax):
        p=self.p;w=wavelength(self.mode,p);scale=SCALE[self.mode];d=p["d"];d0=self.marker
        xlo,xhi=self.limits["d"][:2]
        # Fixed whole scan for ultrasound; local 10-fringe range for laser phase graph (ring mode has radial graph instead).
        self.common(ax,r"$\Delta s\,/\,\mathrm{mm}$",r"$I(0)/I_{\max}$");ax.set_title("Intensität beim Spiegelweg",loc="left",color=INK)
        ax.set_xlim(xlo,xhi);ax.set_ylim(-.04,1.08)
        xx=np.linspace(d0,d,max(2,int(abs(d-d0)*45)+2));yy=intensity(2*xx*scale,w,p["p"])
        ax.plot(xx,yy,color=BLUE,lw=1.6,label="Messkurve");ax.scatter([d],[intensity(2*d*scale,w,p["p"])],color=RED,s=32,zorder=4,label="aktuell")
        ax.axvline(d0,color=GREEN,ls="--",lw=1,label="Messnullpunkt")
        n,last=last_equal_phase(d*scale,d0*scale,w)
        if n:ax.scatter([last/scale],[intensity(2*last,w,p["p"])],marker="o",facecolors="none",edgecolors=GREEN,s=70,zorder=5,label="letzter Zyklus")
        ax.legend(loc="upper left" if d>=d0 else "upper right",fontsize=8,frameon=False)
    def radialplot(self,ax):
        p=self.p;w=wavelength(1,p);d=displacement(1,p);x=np.linspace(0,p["r"],1401)
        self.common(ax,r"$\rho\,/\,\mathrm{cm}$",r"$I(\rho)/I_{\max}$");ax.set_title("Radialer Schnitt – Schirmbild",loc="left",color=INK)
        ax.plot(x,ring_curve(x/100,p["a"]/100,d,w,p["p"]),color=RED,lw=1.6,label="Intensität")
        ax.scatter([0],[intensity(2*d,w,p["p"])],color=BLUE,s=22,label="Mitte",zorder=4)
        ax.set_ylim(-.04,1.19);ax.set_xlim(0,p["r"]);ax.legend(loc="upper right",fontsize=8,frameon=False,ncol=2)
    def draw(self):
        self.pending=None;self.sync_canvas_size();p=self.p
        self.schematic(self.ax[0])
        if self.mode==0:
            self.measurement(self.ax[1]);self.phaseplot(self.ax[2])
            ax=self.ax[3];ax.clear();ax.axis("off");ax.set_title("Auswertung und Modell",loc="left",color=INK)
            freq=C_SOUND/wavelength(0,p)/1000
            txt=["Schallgeschwindigkeit: 343 m/s",rf"$f={fmt(freq).replace(',','{,}')}\ \mathrm{{kHz}}$",
                 r"$\Delta\varphi=2\pi\,\delta_0/\lambda+\varphi_0$",
                 r"$I/I_{\max}=(1+\cos\Delta\varphi)/2$",
                 "Gleiche kohärente Armamplituden.\nBei gleicher Phase helle bzw. laute Mitte.\nKeine absolute Leistung oder Dämpfung."]
            for i,t in enumerate(txt):ax.text(.04,.91-i*.16,t,transform=ax.transAxes,va="top",fontsize=9,color=INK)
        else:
            self.ringplot(self.ax[1]);self.virtual_sources(self.ax[2]);self.radialplot(self.ax[3])
        n=fringes(displacement(self.mode,p),self.marker*SCALE[self.mode],wavelength(self.mode,p))
        self.info.set((self.message+"\n" if self.message else "")+f"Seit Messnullpunkt: {abs(n)} vollständige Zyklen.")
        self.canvas.draw_idle()

class ModelTests(unittest.TestCase):
    def test_on_axis(self):
        for d in (-1e-4,-1e-8,0,1e-8,1e-4):self.assertAlmostEqual(float(path_difference(0,.35,d)),2*d,places=15)
    def test_cancellation(self):
        self.assertAlmostEqual(float(path_difference(.12,.35,1e-13)),2e-13*.35/math.hypot(.35,.12),places=25)
    def test_even_intensity(self):
        for x in (0.,.1,.5,2.):self.assertAlmostEqual(float(intensity(x,1)),float(intensity(-x,1)))
    def test_fringe_period(self):
        self.assertAlmostEqual(float(intensity(0,1)),1);self.assertAlmostEqual(float(intensity(.5,1)),0);self.assertAlmostEqual(float(intensity(1,1)),1)
    def test_phase(self):self.assertAlmostEqual(float(intensity(0,1,180)),0)
    def test_marker(self):
        for n in range(-20,21):self.assertEqual(fringes(n*.3,.0,.6),n)
    def test_ring_uniform(self):
        np.testing.assert_array_equal(ring_curve(np.linspace(0,.1,100),.35,0,633e-9),1)
    def test_path_monotonic(self):
        y=path_difference(np.linspace(0,.15,100),.35,25e-6);self.assertTrue(np.all(np.diff(y)<0))
    def test_bounds(self):
        self.assertRaises(ValueError,path_difference,1,.1,.2);self.assertRaises(ValueError,intensity,1,0)

def main():
    if "--test" in sys.argv:
        unittest.main(argv=[sys.argv[0]],verbosity=2);return
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
