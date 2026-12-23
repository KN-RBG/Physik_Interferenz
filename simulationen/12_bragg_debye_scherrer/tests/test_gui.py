import os,sys,time,pathlib,math
from PIL import ImageGrab
import tkinter as tk
import numpy as np
p=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent))
from bragg_debye_scherrer import App,MODES,defaults,intensity,glancing_angle,powder_families
root=tk.Tk(); errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
app=App(root);root.geometry('1336x738+10+10')
res=[]
def check(name,v):res.append(bool(v));print('OK' if v else 'FAIL',name,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def choose(i):app.mode_var.set(MODES[i]);app.mode_box.event_generate('<<ComboboxSelected>>');flush()
def entry(k,v):
    e=app.entries[k];e.focus_force();e.delete(0,'end');e.insert(0,v);e.event_generate('<Return>');flush()
def shot(name):
    flush();time.sleep(.12);root.update_idletasks();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height()
    ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(p/name);print('SCREEN',name,w,h,flush=True)
def bounds():
    rend=app.canvas.get_renderer();w,h=app.fig.bbox.width,app.fig.bbox.height;cw=app.canvas.get_tk_widget()
    return abs(w-cw.winfo_width())<=1 and abs(h-cw.winfo_height())<=1 and all(a.get_tightbbox(rend).x0>=-1 and a.get_tightbbox(rend).x1<=w+1 and a.get_tightbbox(rend).y0>=-1 and a.get_tightbbox(rend).y1<=h+1 for a in app.ax)
def control_fit():
    return all(w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height() and w.winfo_rootx()+w.winfo_width()<=app.left.winfo_rootx()+app.left.winfo_width()+1 for w in app.controls.winfo_children())
def delay(s):root.after(round(s*1000),root.quit);root.mainloop();root.update_idletasks()
def lattice_geometry():
    c=app.lattice
    rows=[c.coords(i) for i in c.find_withtag("plane")]
    arrow=c.coords(c.find_withtag("d_arrow")[0])
    atoms=c.find_withtag("atom")
    val=c.itemcget(c.find_withtag("d_value")[0],"text")
    return rows,arrow,atoms,val
def lattice_check(d):
    rows,arrow,atoms,val=lattice_geometry();ys=[r[1] for r in rows]
    return (len(rows)==3 and len(atoms)==24 and
        all(r[1]==r[3] for r in rows) and
        math.isclose(ys[1]-ys[0],ys[2]-ys[1],abs_tol=1e-10) and
        arrow[0]==arrow[2] and math.isclose(arrow[1],ys[0],abs_tol=1e-10) and
        math.isclose(arrow[3],ys[1],abs_tol=1e-10) and
        app.lattice.itemcget(app.lattice.find_withtag("d_arrow")[0],"arrow")=="both" and
        val==str(d).replace(".",",")+" pm")

flush()
check('Initial Bragg',app.mode==0 and app.p==defaults(0));check('Standard axes',bounds());check('Standard controls',control_fit())
check("Initial lattice: three equally spaced planes, perpendicular double arrow",lattice_check(200))
entry("d","80");check("Minimum lattice spacing synchronized",lattice_check(80));gap80=lattice_geometry()[1][3]-lattice_geometry()[1][1]
check("Bragg ray geometry synchronized at d=80 pm",math.isclose(abs(app.ax[0].lines[1].get_ydata()[0]),.0045*80))
shot("IF12_Netzebenenabstand_80pm_1336x738.png")
app.sliders["d"].set(400);flush();check("Maximum lattice spacing via slider",lattice_check(400))
gap400=lattice_geometry()[1][3]-lattice_geometry()[1][1]
check("Lattice gap proportional to d",math.isclose(gap400/gap80,5,rel_tol=1e-12))
check("Bragg ray geometry synchronized at d=400 pm",math.isclose(abs(app.ax[0].lines[1].get_ydata()[0]),.0045*400))
shot("IF12_Netzebenenabstand_400pm_1336x738.png")
app.reset_button.invoke();flush();check("Lattice reset",lattice_check(200))

app.max_button.invoke();flush();check('First peak',float(intensity(app.p['theta'],200,154,8))>1-1e-12 and app.scan==app.p['theta'])
shot('IF12_Bragg_1336x738.png')
entry('theta','25,5');check('Decimal comma synchronization',app.p['theta']==25.5 and app.fields['theta'].get()=='25,5')
entry('w','100');entry('d','200');entry('m','2');app.max_button.invoke();flush();check('Second order',abs(app.p['theta']-30)<1e-12)
check('Inverse measurement',any('100' in z.get_text() for z in app.ax[3].texts) and any('200' in z.get_text() for z in app.ax[3].texts))
entry('m','4');app.max_button.invoke();flush();check('Equality at 90 degrees',app.p['theta']==90);shot('IF12_Bragg_90Grad_1336x738.png')
entry('m','5');app.max_button.invoke();flush();check('Impossible order',app.p['theta']==90 and 'kein Winkel' in app.info.get())
entry('N','1');check('One plane flat',np.allclose(app.ax[2].lines[0].get_ydata(),1));check('One plane message',any('keine Interferenz' in z.get_text() for z in app.ax[3].texts))
app.max_button.invoke();flush();check('No peak select for N=1','kein interferenzmaximum' in app.info.get().lower())
entry('N','40');entry('w','50');entry('d','400');entry('m','16');app.max_button.invoke();flush();check('Sixteen exact orders',app.p['theta']==90 and len(app.ax[2].lines)>=17)
check('Fine grid exact peaks',max(app.ax[2].lines[0].get_ydata())>1-1e-12);shot('IF12_Bragg_VieleEbenen_1336x738.png')
entry('theta','0');check('At zero no measurement',any('undefiniert' in z.get_text() for z in app.ax[3].texts))
entry('theta','NaN');check('Invalid value preserved',app.p['theta']==0 and 'Ungültige' in app.info.get())
entry('theta','200');check('Clamped max',app.p['theta']==90)
app.sliders['N'].set(9.4);flush();check('Integer N slider',app.p['N']==9 and app.fields['N'].get()=='9')
app.begin.invoke();flush();check('Anfang resets scan',app.p['theta']==0 and app.scan==0)
entry('speed','2');app.play.invoke();delay(2);check('Actual scan advances',app.p['theta']>0 and app.running and app.scan==app.p['theta'])
app.play.invoke();flush();x=app.p['theta'];delay(.35);check('Pause',not app.running and app.p['theta']==x)
app.reset_button.invoke();flush();check('Full reset',app.p==defaults(0) and app.speed==1 and app.scan==0)
entry('theta','89,9');app.play.invoke();delay(.7);check('Auto end',app.p['theta']==90 and not app.running)
choose(1);check('Powder mode',app.mode==1 and app.p==defaults(1));check('Standard powder axes',bounds());check('Standard powder controls',control_fit())
check("Powder lattice base spacing visible",lattice_check(200))
entry("d","140");check("Powder lattice direct input synchronized",lattice_check(140))
app.reset_button.invoke();flush();check("Powder lattice reset",lattice_check(200))

shot('IF12_Pulver_1336x738.png')
entry('family','3');app.max_button.invoke();flush();check('Family 3 selected',abs(app.p['det']-2*powder_families(200,154)[2][2])<1e-12)
entry('det','135');check('Backward no flat projection',any('Keine Vorwärtsprojektion' in z.get_text() for z in app.ax[3].texts))
entry('d','80');entry('w','250');app.max_button.invoke();flush();check('No family possible','kein Winkel' in app.info.get());check('No powder peaks',np.allclose(app.ax[2].lines[0].get_ydata(),0))
shot('IF12_Pulver_KeinMaximum_1336x738.png')
app.reset_button.invoke();flush();check('Powder reset',app.p==defaults(1));app.play.invoke();delay(2);check('Powder timer',app.running and app.scan>defaults(1)['det']);app.play.invoke();flush();v=app.p['det'];delay(.35);check('Powder pause',app.p['det']==v and not app.running)
app.begin.invoke();flush();check('Powder Anfang',app.p['det']==0 and app.scan==0)
for w,h in ((1000,660),(1600,900)):
    root.geometry(f'{w}x{h}+10+10')
    for i,name in ((0,'Bragg'),(1,'Pulver')):
        choose(i);app.max_button.invoke();flush()
        check(f'{name} axes {w}x{h}',bounds());check(f'{name} controls {w}x{h}',control_fit());check(f'{name} status fully visible {w}x{h}',app.info_label.winfo_height()>=app.info_label.winfo_reqheight());shot(f'IF12_{name}_{w}x{h}.png')
check('No Tk callback exceptions',not errors);print('ERRORS',errors);print('FINAL',sum(res),'/',len(res),flush=True);root.destroy()
assert all(res)
