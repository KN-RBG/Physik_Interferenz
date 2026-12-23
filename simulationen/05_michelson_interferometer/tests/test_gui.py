import os,sys,time,pathlib,math
from PIL import ImageGrab
import tkinter as tk
import numpy as np
p=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent))
from michelson_interferometer import App,MODES,defaults,intensity,wavelength,displacement,ring_curve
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
    rend=app.canvas.get_renderer();w,h=app.fig.bbox.width,app.fig.bbox.height
    cw=app.canvas.get_tk_widget()
    return abs(w-cw.winfo_width())<=1 and abs(h-cw.winfo_height())<=1 and all(a.get_tightbbox(rend).x0>=-1 and a.get_tightbbox(rend).x1<=w+1 and a.get_tightbbox(rend).y0>=-1 and a.get_tightbbox(rend).y1<=h+1 for a in app.ax)
def control_fit():
    return all(w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height() and w.winfo_rootx()+w.winfo_width()<=app.left.winfo_rootx()+app.left.winfo_width()+1 for w in app.controls.winfo_children())
def delay(s):
    root.after(round(s*1000),root.quit);root.mainloop();root.update_idletasks()
flush()
check('Initial ultrasound',app.mode==0 and app.p==defaults(0));check('Standard axes',bounds());check('Standard controls',control_fit())
entry('w','8,575');entry('d','42,875');check('Decimal comma accepted',app.p['d']==42.875 and app.fields['d'].get()=='42,875')
check('Ten fringes measured',any('N=10' in t.get_text() for t in app.ax[1].texts));check('Progressive curve',len(app.ax[2].lines[0].get_xdata())>100)
check('Wavelength measured',any('8{,}575' in t.get_text() for t in app.ax[1].texts))
shot('IF05_Ultraschall_Messung_1336x738.png')
app.mark_button.invoke();flush();check('Marker',app.marker==42.875)
entry('d','38,5875');check('Backward fringe',any('N=1' in t.get_text() for t in app.ax[1].texts));entry('p','180');check('Phase reset measurement',app.marker==app.p['d'])
entry('d','0');check('Dark at phase 180',app.ax[2].collections[0].get_offsets()[0,1]<1e-20)
entry('d','NaN');check('Invalid entry',app.p['d']==0 and 'Ungültige' in app.info.get())
entry('d','999');check('Clamped max',app.p['d']==60)
app.sliders['w'].set(9.123);flush();check('Slider rounded/synced',math.isclose(app.p['w'],9.125) and app.fields['w'].get()=='9,125')
app.begin.invoke();flush();check('Anfang',app.p['d']==0 and app.marker==0)
entry('speed','2');app.play.invoke();delay(2.0);print('ANI',app.p['d'],app.running,flush=True);check('Actual timer moves',app.p['d']>0 and app.running)
app.play.invoke();flush();x=app.p['d'];delay(.35);check('Pause',not app.running and app.p['d']==x)
app.reset_button.invoke();flush();check('Full reset',app.p==defaults(0) and app.speed==1 and app.marker==0)
entry('d','59,9');app.play.invoke();delay(.7);check('Auto end',app.p['d']==60 and not app.running)
choose(1);check('Laser default',app.mode==1 and app.p==defaults(1));check('Standard ring axes',bounds());check('Standard ring controls',control_fit())
shot('IF05_Laser_Ringe_1336x738.png')
entry('d','0');im=app.ax[1].images[0].get_array();check('Uniform equal arms',np.allclose(im.compressed(),1));check('Constant radial',np.allclose(app.ax[3].lines[0].get_ydata(),1))
entry('p','180');check('Uniform dark',np.allclose(app.ax[1].images[0].get_array().compressed(),0))
entry('p','0');entry('d','-35');check('Signed displacement',app.p['d']==-35)
entry('a','20');entry('r','15');entry('w','380');check('Ring parameter synchronization',app.p['a']==20 and app.p['r']==15 and app.p['w']==380)
rad=app.ax[3].lines[0];check('Radial exact model',np.allclose(rad.get_ydata(),ring_curve(rad.get_xdata()/100,.2,-35e-6,380e-9)))
shot('IF05_Laser_Grenzwerte_1336x738.png')
app.reset_button.invoke();flush();check('Laser reset',app.p==defaults(1) and app.marker==25)
app.play.invoke();delay(2.0);check('Laser timer + actual phase',app.running and app.p['d']>25);app.play.invoke();flush();v=app.p['d'];delay(.35);check('Laser pause',app.p['d']==v and not app.running)
app.begin.invoke();flush();check('Laser Anfang',app.p['d']==0 and app.marker==0)
for w,h in ((1000,660),(1600,900)):
    root.geometry(f'{w}x{h}+10+10')
    for i,name in ((0,'Ultraschall'),(1,'Laser')):
        choose(i)
        if i==0:entry('d','42,875')
        check(f'{name} axes {w}x{h}',bounds());check(f'{name} controls {w}x{h}',control_fit());shot(f'IF05_{name}_{w}x{h}.png')
check('No Tk callback exceptions',not errors);print('ERRORS',errors);print('FINAL',sum(res),'/',len(res),flush=True);root.destroy()
assert all(res)
