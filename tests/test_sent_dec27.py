import hashlib,json,re,unittest
from pathlib import Path
from bs4 import BeautifulSoup
from scripts.sync_editions import read_config
ROOT=Path(__file__).resolve().parents[1]
norm=lambda t:re.sub(r'\s+',' ',t).strip()
class Dec27SourceIntegrity(unittest.TestCase):
 def setUp(self):
  self.source=BeautifulSoup((ROOT/'docs/dec27-2026/sent-source.txt').read_text(),'html.parser')
  self.page=BeautifulSoup((ROOT/'editions/2026-12-27.html').read_text(),'html.parser')
 def test_editorial_conservation(self):
  s,p=self.source,self.page;body=norm(p.main.text)
  for h in s.find_all('h3'):
   self.assertIn(norm(h.text),body)
   for para in h.parent.find_all('p',recursive=False):self.assertIn(norm(para.text),body)
  for section in ['world-view','need-to-know','money-markets','future-frontiers','the-score','life-culture']:
   ps=s.find(id=section).parent.parent.find_all('p',recursive=False)[1:]
   self.assertEqual([norm(x.text) for x in ps],[norm(x.text) for x in p.select(f'#{section} > p')])
  self.assertIn(norm(s.find_all('p')[2].text),body)
  for a in s.select('a[href]'):
   href=a['href']
   if href.startswith('http') and not any(x in href for x in ['worldskim.com','facebook.com','twitter.com','threads.net','linkedin.com','reddit.com','whatsapp.com','mailerlite.com']):
    self.assertIsNotNone(p.main.find('a',href=href),href)
  question=s.find(string=lambda x:x and x.strip()=='Reader Question').parent.parent
  self.assertEqual([norm(x.text) for x in question.find_all('p',recursive=False)[1:]],[norm(x.text) for x in p.select('#reader-question > p')])
  self.assertLess(str(p).index('id="reader-question"'),str(p).index('class="forward"'))
 def test_source_digest_cover_and_metadata(self):
  r=json.loads((ROOT/'docs/dec27-2026/receipt.json').read_text());p=self.page
  raw=(ROOT/'docs/dec27-2026/sent-source.txt').read_text()
  self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),'098326f48607d7e2305ce5a973ce30297309738e1f9fb25f25e5f2565097d118')
  self.assertEqual('sha256:'+hashlib.sha256(norm(raw).encode()).hexdigest(),r['content_digest'])
  self.assertEqual(r['status'],'sent');self.assertEqual(r['account_id'],'2881126');self.assertTrue(r['finished_at'])
  self.assertEqual(p.select_one('#s1 img')['src'],r['cover']['url'])
  for key in ['og:image','twitter:image']:
   self.assertEqual(p.find('meta',attrs={'property' if key.startswith('og') else 'name':key})['content'],r['cover']['url'])
  self.assertTrue(p.find('a',href=r['cover']['original_url']))
  self.assertIn('Illustrative file photo',p.select_one('#s1 .photo-credit').text)
  self.assertEqual(p.select_one('link[rel="canonical"]')['href'],'https://worldskim.com/editions/2026-12-27.html')
  self.assertNotIn('{$unsubscribe}',str(p))
 def test_no_inherited_sections(self):
  self.assertFalse(self.page.select('#reader-poll,#tri,#on-this-day,#extra-bits'))
  self.assertFalse(self.page.select_one('#what-to-watch'))
  self.assertEqual(self.page.select_one('.intro .eyebrow').text,'Sunday, December 27, 2026 · 21 min read')
  self.assertNotIn('Ukraine%E2%80%99s',str(self.page.select_one('.share')))
  self.assertIn('Thank you for reading World Skim. Share this briefing with someone who values a wider view of the news.',self.page.select_one('.signoff').text)
 def test_latest_cards_carousel_and_navigation(self):
  for name in ['index.html','archive.html']:
   text=(ROOT/name).read_text();cfg=read_config(text);p=BeautifulSoup(text,'html.parser')
   expected=[f'editions/2026-12-{d}.html' for d in ['27','26','24']]
   self.assertEqual([e['url'] for e in cfg['editions'] if e['url'] in expected],expected)
   self.assertEqual([a['href'] for a in p.select('#edition-grid .card-link') if a['href'] in expected],expected)
   self.assertEqual(sum(e['url']==expected[0] for e in cfg['editions']),1)
   for a in p.find_all('a'):
    if a.get_text(strip=True)=='Latest edition':self.assertEqual(a['href'].lstrip('/'),cfg['editions'][0]['url'])
    if 'trivia' in a.get_text(strip=True).lower() and a.get('href','').endswith('#tri'):self.assertIsNotNone(BeautifulSoup((ROOT/a['href'].split('#')[0].lstrip('/')).read_text(),'html.parser').select_one('#tri'))
  p=BeautifulSoup((ROOT/'index.html').read_text(),'html.parser')
  self.assertEqual([x[0] for x in json.loads(p.select_one('.switcher')['data-items'])],read_config((ROOT/'index.html').read_text())['editions'][0]['title'])
  previous=BeautifulSoup((ROOT/'editions/2026-12-26.html').read_text(),'html.parser')
  self.assertTrue(previous.select_one('.ed-nav').find('a',href='2026-12-27.html'))
  self.assertTrue(self.page.select_one('.ed-nav').find('a',href='2026-12-26.html'))
 def test_internal_anchors_and_current_signup(self):
  for a in self.page.select('a[href^="#"]'):self.assertIsNotNone(self.page.find(id=a['href'][1:]),a['href'])
  ids=[x['id'] for x in self.page.select('[id]')];self.assertEqual(len(ids),len(set(ids)))
  previous=(ROOT/'editions/2026-12-26.html').read_text()
  self.assertEqual(re.findall(r'<form\b.*?</form>',(ROOT/'editions/2026-12-27.html').read_text(),re.S),re.findall(r'<form\b.*?</form>',previous,re.S))
