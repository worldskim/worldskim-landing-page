import hashlib,json,re,unittest
from pathlib import Path
from bs4 import BeautifulSoup
from scripts.sync_editions import read_config
ROOT=Path(__file__).resolve().parents[1]
class Dec15SourceIntegrity(unittest.TestCase):
 def setUp(self):
  self.source=BeautifulSoup((ROOT/'docs/dec15-2026/sent-source.txt').read_text(),'html.parser')
  self.page=BeautifulSoup((ROOT/'editions/2026-12-15.html').read_text(),'html.parser')
 def test_all_editorial_paragraphs_headings_and_source_links(self):
  s,p=self.source,self.page
  norm=lambda text:re.sub(r'\s+',' ',text).strip()
  for h in s.find_all('h3'):
   self.assertIn(norm(h.get_text()),norm(p.select_one('main').get_text()))
   for para in h.parent.find_all('p',recursive=False):
    self.assertIn(norm(para.get_text()),norm(p.select_one('main').get_text()))
  for section in ['world-view','need-to-know','money-markets','future-frontiers','the-score','life-culture']:
   ps=s.find('a',attrs={'name':section}).parent.parent.find_all('p',recursive=False)[1:]
   self.assertEqual([norm(x.get_text()) for x in ps],[norm(x.get_text()) for x in p.select(f'#{section} > p')])
  for a in s.select('a[href]'):
   href=a['href']
   if not any(x in href for x in ['worldskim.com','mailto:','facebook.com','twitter.com','threads.net','linkedin.com','reddit.com','wa.me','*|']):
    self.assertIsNotNone(p.find('a',href=href),href)
  original=next(x for x in s.select('p') if x.get_text(strip=True)=='On This Day').find_next_sibling('p')
  self.assertEqual(p.select_one('#on-this-day p').get_text(),original.get_text())
 def test_no_inherited_poll_or_invented_trivia_answer(self):
  self.assertFalse(self.source.select('a[href*="poll="]'))
  self.assertFalse(self.page.select('#reader-poll'))
  self.assertIsNone(self.page.select_one('#tri').get('data-answer'))
  self.assertFalse(self.page.select('#tri button'))
  self.assertEqual([x.get_text() for x in self.page.select('#tri .qz-opt')],[x.get_text() for x in self.source.select('a[href*="?pick="]')])
 def test_source_hash_cover_and_metadata(self):
  r=json.loads((ROOT/'docs/dec15-2026/receipt.json').read_text());p=self.page
  self.assertEqual(hashlib.sha256((ROOT/'docs/dec15-2026/sent-source.txt').read_bytes()).hexdigest(),r['html_sha256'])
  self.assertEqual(r['status'],'complete');self.assertEqual(r['sent'],1797363987);self.assertEqual(r['num_sent'],521)
  self.assertEqual(p.select_one('#s1 img')['src'],r['cover']['url'])
  self.assertEqual(p.select_one('meta[property="og:image"]')['content'],r['cover']['url'])
  self.assertTrue(p.find('a',href=r['cover']['original_url']))
  self.assertEqual(p.select_one('link[rel="canonical"]')['href'],'https://worldskim.com/editions/2026-12-15.html')
  self.assertNotIn('*|UNSUB|*',str(p))
  self.assertIn('Tuesday, December 15, 2026',p.select_one('.intro .eyebrow').text)
 def test_archive_order_and_adjacent_navigation(self):
  for name in ['index.html','archive.html']:
   text=(ROOT/name).read_text();cfg=read_config(text)
   self.assertEqual([e['url'] for e in cfg['editions'] if e['url'] in ['editions/2026-12-16.html','editions/2026-12-15.html']],['editions/2026-12-16.html','editions/2026-12-15.html'])
   p=BeautifulSoup(text,'html.parser')
   self.assertEqual([a['href'] for a in p.select('#edition-grid .card-link') if a['href'] in ['editions/2026-12-16.html','editions/2026-12-15.html','editions/2026-12-14.html']],['editions/2026-12-16.html','editions/2026-12-15.html','editions/2026-12-14.html'])
  for date,expected in [('14','15'),('15','14'),('16','15')]:
   p=BeautifulSoup((ROOT/f'editions/2026-12-{date}.html').read_text(),'html.parser')
   self.assertTrue(p.select_one('.ed-nav').find('a',href=f'2026-12-{expected}.html'))
  self.assertTrue(self.page.select_one('.ed-nav').find('a',href='2026-12-16.html'))
