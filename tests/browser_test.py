import os, subprocess, time, tempfile, json, unittest, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
PORT=8765
class BrowserTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=subprocess.Popen(['python3','-m','http.server',str(PORT),'--bind','127.0.0.1','--directory',str(ROOT/'site')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for _ in range(50):
   try: urllib.request.urlopen(f'http://127.0.0.1:{PORT}/',timeout=1).close();break
   except OSError: time.sleep(.1)
  cls.p=sync_playwright().start(); kwargs={'headless':True}
  if os.environ.get('CHROMIUM_PATH'): kwargs['executable_path']=os.environ['CHROMIUM_PATH']
  cls.browser=cls.p.chromium.launch(**kwargs)
 @classmethod
 def tearDownClass(cls):
  cls.browser.close();cls.p.stop();cls.server.terminate();cls.server.wait()
 def setUp(self):
  self.context=self.browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True,color_scheme='light');self.page=self.context.new_page();self.errors=[];self.page.on('pageerror',lambda e:self.errors.append(str(e)));self.page.on('console',lambda m:self.errors.append(m.text) if m.type=='error' else None);self.page.on('dialog',lambda d:d.accept('a secure passphrase 123') if d.type=='prompt' else d.accept());self.page.goto(f'http://127.0.0.1:{PORT}/')
 def tearDown(self):
  self.context.close();self.assertEqual(self.errors,[])
 def unlock(self,passphrase='a secure passphrase 123'):
  self.page.locator('#open-vault').click();self.page.locator('#pass').fill(passphrase);self.page.locator('#auth-button').click();expect(self.page.locator('#dashboard')).to_be_visible(timeout=10000)
 def test_public_and_mobile(self):
  p=self.page;expect(p.locator('h1').first).to_contain_text('Research that');p.get_by_role('link',name='CV',exact=True).click();expect(p.locator('h1')).to_have_text('AmirHossein Alishahi');p.go_back();p.locator('#theme').click();expect(p.locator('html')).to_have_attribute('data-theme','dark');p.set_viewport_size({'width':390,'height':844});self.assertTrue(p.evaluate('document.documentElement.scrollWidth <= innerWidth'));p.locator('#open-vault').click();expect(p.locator('#gate')).to_be_visible();self.assertTrue(p.evaluate('document.documentElement.scrollWidth <= innerWidth'))
 def test_planner_persistence_modes_and_lock(self):
  self.unlock();p=self.page;expect(p.locator('#stats')).to_contain_text('32h 10m');expect(p.locator('.day.rest')).to_contain_text('Full rest');p.locator('.session-row input[type=checkbox]').first.check();expect(p.locator('#status')).to_contain_text('Saved locally');expect(p.locator('#stats')).to_contain_text('4h');p.locator('#session input[name=title]').fill('Private benchmark task');p.locator('#session-submit').click();expect(p.locator('#days')).to_contain_text('Private benchmark task');p.get_by_role('button',name='Edit Private benchmark task').click();p.locator('#session select[name=day]').select_option('1');p.locator('#session-submit').click();expect(p.locator('.day').nth(1)).to_contain_text('Private benchmark task');p.locator('#mode').select_option('crisis');expect(p.locator('#days')).to_contain_text('Private benchmark task');expect(p.locator('.session-row input[type=checkbox]').first).to_be_checked();expect(p.locator('#status')).to_contain_text('Saved locally');p.locator('#next').click();expect(p.locator('#days')).not_to_contain_text('Private benchmark task');p.locator('#prev').click();expect(p.locator('#days')).to_contain_text('Private benchmark task');p.locator('#lock').click();expect(p.locator('#gate')).to_be_visible();expect(p.locator('#days')).not_to_contain_text('Private benchmark task');p.locator('#pass').fill('this is an incorrect password');p.locator('#auth-button').click();expect(p.locator('#status')).to_contain_text('Cannot unlock');p.locator('#pass').fill('a secure passphrase 123');p.locator('#auth-button').click();expect(p.locator('#days')).to_contain_text('Private benchmark task');self.assertFalse(p.evaluate('JSON.stringify(localStorage).includes("Private benchmark task")'));p.reload();self.unlock();expect(p.locator('#days')).to_contain_text('Private benchmark task');p.set_viewport_size({'width':390,'height':844});self.assertTrue(p.evaluate('document.documentElement.scrollWidth <= innerWidth'))
 def test_applications_backup_and_import(self):
  self.unlock();p=self.page;p.get_by_role('button',name='Applications',exact=True).click();f=p.locator('#application');f.locator('[name=institution]').fill('Test University');f.locator('[name=position]').fill('PhD');f.locator('[name=country]').fill('France');f.locator('[name=status]').select_option('Applied');f.locator('[name=deadline]').fill('2025-01-01');f.locator('[name=notes]').fill('<img src=x onerror=alert(1)>');f.get_by_role('button',name='Save application').click();expect(p.locator('#app-list')).to_contain_text('overdue');expect(p.locator('#app-list')).to_contain_text('<img src=x onerror=alert(1)>');self.assertEqual(p.locator('#app-list img').count(),0);p.locator('#search').fill('nonsense');expect(p.locator('#app-list')).to_contain_text('No matching');p.locator('#search').fill('');p.get_by_role('button',name='Edit',exact=True).click();f.locator('[name=status]').select_option('Interview');f.get_by_role('button',name='Save application').click();expect(p.locator('#app-list .tag')).to_have_text('Interview');p.get_by_role('button',name='Settings',exact=True).click();expect(p.locator('#status')).to_contain_text('Saved locally');
  with tempfile.TemporaryDirectory() as td:
   with p.expect_download() as info:p.locator('#export').click()
   path=Path(td)/'backup.json';info.value.save_as(path);env=json.loads(path.read_text());self.assertEqual(env['format'],'AA-vault-v1');self.assertNotIn('Test University',path.read_text());p.get_by_role('button',name='Applications',exact=True).click();p.get_by_role('button',name='Delete',exact=True).click();expect(p.locator('#app-list')).to_contain_text('No matching');p.get_by_role('button',name='Settings',exact=True).click();p.locator('#import').set_input_files(str(path));expect(p.locator('#status')).to_contain_text('Imported and encrypted');p.get_by_role('button',name='Applications',exact=True).click();expect(p.locator('#app-list')).to_contain_text('Test University')
 def test_private_seed(self):
  self.unlock();p=self.page;p.get_by_role('button',name='Settings',exact=True).click();data={'version':1,'weeks':{},'applications':[{'id':'one','institution':'Private Institute','position':'Research','country':'','status':'Verify','deadline':'','followup':'','url':'','notes':'Private'}]};p.locator('#import').set_input_files({'name':'seed.json','mimeType':'application/json','buffer':json.dumps(data).encode()});expect(p.locator('#status')).to_contain_text('Imported and encrypted');p.get_by_role('button',name='Applications',exact=True).click();expect(p.locator('#app-list')).to_contain_text('Private Institute');p.get_by_role('button',name='Insights',exact=True).click();expect(p.locator('#history progress')).to_have_count(8)
if __name__=='__main__':unittest.main(verbosity=2)
