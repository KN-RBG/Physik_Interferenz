import os,pathlib
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM","/usr/bin/chromium"),headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"])
 n=0
 for w,h,dpr in ((1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,2)):
  c=b.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,offline=True)
  p=c.new_page();p.goto((here.parent/"simulation.html").as_uri());button=p.locator("#play");button.hover();p.wait_for_timeout(100)
  colors=button.evaluate("(e)=>[getComputedStyle(e).backgroundColor,getComputedStyle(e).color]")
  assert colors==["rgb(18, 74, 139)","rgb(255, 255, 255)"],colors
  p.screenshot(path=str(here/f"HTML01_Hover_{w}x{h}_DPR{dpr}.png"));n+=1
  print(f"PASS {w}x{h} DPR{dpr}: {colors}",flush=True);c.close()
 b.close()
 print(f"{n}/{n} PASS")
