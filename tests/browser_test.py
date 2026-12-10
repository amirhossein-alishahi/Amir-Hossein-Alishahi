import subprocess,time,unittest,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]/'site'
class Browser(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=subprocess.Popen(['python3','-m','http.server','8765','--bind','127.0.0.1','--directory',str(ROOT)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for _ in range(50):
   try:urllib.request.urlopen('http://127.0.0.1:8765/',timeout=1).close();break
   except OSError:time.sleep(.1)
  cls.p=sync_playwright().start();cls.browser=cls.p.chromium.launch()
 @classmethod
 def tearDownClass(cls):
  cls.browser.close();cls.p.stop();cls.server.terminate();cls.server.wait()
 def test_public_cv(self):
  for mode in ('light','dark'):
   for width in (390,1440):
    with self.browser.new_context(viewport={'width':width,'height':900},color_scheme=mode) as ctx:
     page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
     page.goto('http://127.0.0.1:8765/');expect(page.locator('h1')).to_have_text('AmirHossein Alishahi')
     expect(page.locator('#projects')).to_be_visible();expect(page.locator('script,form,input,button')).to_have_count(0)
     self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
     self.assertEqual(page.evaluate('localStorage.length'),0)
     page.get_by_role('link',name='Print CV',exact=True).click();expect(page.locator('h1')).to_have_text('AmirHossein Alishahi')
     self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
     page.emulate_media(media='print');expect(page.locator('.no-print')).to_be_hidden()
     self.assertEqual(errors,[])
 def test_retired_assets(self):
  with self.browser.new_context() as ctx:
   for path in ('app.js','core.js'):
    self.assertEqual(ctx.request.get('http://127.0.0.1:8765/'+path).status,404)
if __name__=='__main__':unittest.main(verbosity=2)
