from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import unittest
ROOT=Path(__file__).resolve().parents[1]/'site'
ALLOWED={'.nojekyll','index.html','resume.html','style.css','favicon.svg'}
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.ids=set();self.links=[];self.tags=[];self.h1=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.tags.append(tag);self.h1+=tag=='h1'
  if 'id' in a:
   assert a['id'] not in self.ids
   self.ids.add(a['id'])
  for k in ('href','src'):
   if k in a:self.links.append(a[k])
  assert not any(k.startswith('on') for k in a)
class PublicCV(unittest.TestCase):
 def test_public_allowlist(self):
  self.assertEqual({str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file()},ALLOWED)
 def test_static_pages(self):
  pages={}
  for name in ('index.html','resume.html'):
   content=(ROOT/name).read_text();p=Page();p.feed(content);pages[name]=p
   self.assertEqual(p.h1,1);self.assertFalse(set(p.tags)&{'script','form','input','iframe','button','textarea'})
   self.assertIn("script-src 'none'",content);self.assertIn("connect-src 'none'",content)
   self.assertIn('AmirHossein Alishahi',content)
   for forbidden in ('open-vault','admin-code','localStorage','app.js','core.js','Batch-effect-removal-benchmarking','ai-doc-gen','ImageDTA'):
    self.assertNotIn(forbidden,content)
  for name,p in pages.items():
   for link in p.links:
    u=urlsplit(link)
    if u.scheme or u.netloc:
     self.assertEqual(u.scheme,'https');continue
    dest=u.path or name
    self.assertIn(dest,ALLOWED)
    if u.fragment:self.assertIn(u.fragment,pages[dest].ids)
 def test_sections(self):
  p=Page();p.feed((ROOT/'index.html').read_text())
  self.assertTrue({'home','research','experience','education','projects','teaching','skills'}<=p.ids)
if __name__=='__main__':unittest.main(verbosity=2)
