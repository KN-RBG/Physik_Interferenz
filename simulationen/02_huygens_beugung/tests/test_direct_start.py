"""Run actual __main__ with SciPy import permanently forbidden and close after GUI startup."""
import sys,runpy,tkinter as tk,importlib.abc
from pathlib import Path
class NoScipy(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname=="scipy" or fullname.startswith("scipy."):raise ModuleNotFoundError("SciPy bewusst gesperrt",name=fullname)
sys.meta_path.insert(0,NoScipy())
Original=tk.Tk;opened=[]
def make(*args,**kwargs):
    root=Original(*args,**kwargs)
    def verify():
        assert root.winfo_viewable() and 'Huygens' in root.title()
        assert not any(k=='scipy' or k.startswith('scipy.') for k in sys.modules)
        opened.append(True);root.destroy()
    root.after(3500,verify)
    return root
tk.Tk=make
runpy.run_path(str(Path(__file__).resolve().parents[1]/'huygens_beugung.py'),run_name='__main__')
assert opened==[True]
print('OK tatsächlicher __main__-Start, sichtbares Tk-Fenster, SciPy dauerhaft gesperrt und nicht geladen')
