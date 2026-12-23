"""Actual CLI GIF and optional MP4 export in a temporary directory."""
import sys,subprocess,tempfile,shutil
from pathlib import Path
from PIL import Image
here=Path(__file__).parent
with tempfile.TemporaryDirectory(prefix='if14-export-') as d:
    p=Path(d)/'cycle.gif'
    subprocess.run([sys.executable,str(here.parent/'doppelspalt_einhuellende.py'),'--animiere','abstand','--save',str(p)],check=True)
    im=Image.open(p)
    assert im.n_frames>=150 and im.info.get('duration')==40
    print('OK GIF CLI, frames',im.n_frames,'duration',im.info['duration'],'ms',flush=True)
    im.seek(0);first=im.convert('RGB').tobytes();im.seek(im.n_frames//2)
    assert im.convert('RGB').tobytes()!=first
    print('OK GIF frame changes',flush=True)
    if shutil.which('ffmpeg') and shutil.which('ffprobe'):
        q=Path(d)/'cycle.mp4'
        subprocess.run([sys.executable,str(here.parent/'doppelspalt_einhuellende.py'),'--animiere','breite','--save',str(q)],check=True)
        result=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','default=noprint_wrappers=1:nokey=1',str(q)],check=True,capture_output=True,text=True).stdout.strip()
        assert int(result)==160
        print('OK MP4 CLI, frames',result,flush=True)
    else:print('MP4 nicht getestet: ffmpeg/ffprobe fehlen',flush=True)
