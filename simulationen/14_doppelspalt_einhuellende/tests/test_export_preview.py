from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
here=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/workspace/scratch/e706dc0bfea3/release-tools/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 c=b.new_context(viewport={'width':1366,'height':768},offline=True,accept_downloads=True);p=c.new_page();p.goto((here.parent/'simulation.html').resolve().as_uri())
 with p.expect_download() as di:p.locator('#export').click()
 fp=here/'IF14_HTML_Export.png';di.value.save_as(fp)
 im=Image.open(fp);assert im.size==(1000,680) and im.convert('RGB').getcolors(1000000) is not None
 print('OK actual PNG preview',im.size,fp.stat().st_size)
 b.close()
