import json,unittest
from pathlib import Path
from bs4 import BeautifulSoup
from scripts.sync_editions import read_config
ROOT=Path(__file__).resolve().parents[1]
class SentEdition(unittest.TestCase):
 def test_exact_editorial_content_and_sources(self):
  source=BeautifulSoup((ROOT/'docs/dec16-2026/sent-source.txt').read_text(),'html.parser')
  page=BeautifulSoup((ROOT/'editions/2026-12-16.html').read_text(),'html.parser')
  for h in source.find_all('h3'):
   self.assertIn(h.get_text(),page.get_text())
   for p in h.parent.find_all('p',recursive=False):self.assertIn(p.get_text(),page.get_text())
  for a in source.select('a[href]'):
   href=a['href']
   if not any(x in href for x in ['worldskim.com','mailto:','facebook.com','twitter.com','threads.net','linkedin.com','reddit.com','wa.me','*|']):
    self.assertTrue(page.find('a',href=href),href)
  self.assertNotIn('G20 Summit Opens In Miami',page.select_one('main').get_text())
 def test_cover_metadata_and_cards(self):
  receipt=json.loads((ROOT/'docs/dec16-2026/receipt.json').read_text())
  p=BeautifulSoup((ROOT/'editions/2026-12-16.html').read_text(),'html.parser')
  self.assertEqual(p.select_one('#s1 img')['src'],receipt['cover']['url'])
  self.assertEqual(p.select_one('meta[property="og:image"]')['content'],receipt['cover']['url'])
  self.assertTrue(p.find('a',href=receipt['cover']['original_url']))
  self.assertTrue(p.select_one('link[rel="canonical"]')['href'].endswith('/2026-12-16.html'))
  self.assertNotIn('*|UNSUB|*',str(p))
  for name in ['index.html','archive.html']:
   text=(ROOT/name).read_text();cfg=read_config(text)
   self.assertIn('editions/2026-12-16.html',[e['url'] for e in cfg['editions']])
   doc=BeautifulSoup(text,'html.parser')
   self.assertIsNotNone(doc.select_one('#edition-grid .card-link[href="editions/2026-12-16.html"]'))
   self.assertTrue(doc.select_one('#edition-grid img')['src'])
 def test_missing_answer_key_not_fabricated(self):
  p=BeautifulSoup((ROOT/'editions/2026-12-16.html').read_text(),'html.parser')
  self.assertEqual(len(p.select('#tri .qz-opt')),4)
  self.assertIsNone(p.select_one('#tri').get('data-answer'))
  self.assertFalse(p.select('#tri button'))
if __name__=='__main__':unittest.main()
