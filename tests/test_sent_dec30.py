import hashlib,json,re,unittest
from pathlib import Path
from bs4 import BeautifulSoup
from scripts.sync_editions import read_config
ROOT=Path(__file__).resolve().parents[1]
norm=lambda t:re.sub(r'\s+',' ',t).strip()
class Dec30SourceIntegrity(unittest.TestCase):
 def setUp(self):
  self.source=BeautifulSoup((ROOT/'docs/dec30-2026/sent-source.txt').read_text(),'html.parser')
  self.page=BeautifulSoup((ROOT/'editions/2026-12-30.html').read_text(),'html.parser')
 def test_editorial_and_links(self):
  s,p=self.source,self.page;body=norm(p.main.text)
  for h in s.find_all('h3'):
   self.assertIn(norm(h.text),body)
   for para in h.parent.find_all('p',recursive=False):self.assertIn(norm(para.text),body)
  for i,section in enumerate(['world-view','need-to-know','money-markets','future-frontiers','the-score','life-culture'],1):
   self.assertEqual([norm(x.text) for x in s.select(f'p[data-news-category="{i}"]')],[norm(x.text) for x in p.select(f'#{section} > p')])
  for a in s.select('a[href]'):
   href=a['href']
   if href.startswith('http') and not any(x in href for x in ['worldskim.com','facebook.com','twitter.com','threads.net','linkedin.com','reddit.com','whatsapp.com','mailerlite.com']):
    self.assertIsNotNone(p.main.find('a',href=href),href)
    self.assertFalse(re.match(r'https?://',p.main.find('a',href=href).get_text(strip=True)))
  self.assertEqual(p.select_one('.signoff p').text,next(x.text for x in s.find_all('p') if x.text.startswith('Thank you for reading')))
 def test_digest_cover_metadata(self):
  r=json.loads((ROOT/'docs/dec30-2026/receipt.json').read_text());p=self.page
  raw=(ROOT/'docs/dec30-2026/sent-source.txt').read_text()
  self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),'fa0161135977bd23ec7ec833c30bbffdc5b27a1ed6528ef555b3c1ac6cbc846d')
  self.assertEqual('sha256:'+hashlib.sha256(norm(raw).encode()).hexdigest(),r['content_digest'])
  self.assertEqual(r['id'],'208282240084346837');self.assertEqual(r['status'],'sent');self.assertEqual(r['num_sent'],2415)
  self.assertEqual(p.select_one('#s1 img')['src'],r['cover']['url'])
  for key in ['og:image','twitter:image']:
   self.assertEqual(p.find('meta',attrs={'property' if key.startswith('og') else 'name':key})['content'],r['cover']['url'])
  self.assertTrue(p.find('a',href=r['cover']['original_url']))
  self.assertIn('Illustrative file photo',p.select_one('#s1 .photo-credit').text)
  self.assertEqual(p.select_one('link[rel="canonical"]')['href'],'https://worldskim.com/editions/2026-12-30.html')
  self.assertEqual(p.title.text,r['subject']);self.assertNotIn('{$',str(p))
 def test_trivia_poll(self):
  s,p=self.source,self.page
  label=s.find(string=lambda x:x and x.strip()=='DAILY TRIVIA').parent
  ps=label.parent.find_all('p',recursive=False)
  split=next(i for i,x in enumerate(ps) if x.get_text(strip=True)=='READER POLL')
  self.assertEqual([norm(x.text) for x in p.select('#tri > p')],[norm(x.text) for x in ps[1:split]])
  self.assertEqual([norm(x.text) for x in p.select('#reader-poll > p')],[norm(x.text) for x in ps[split:]])
  self.assertEqual(norm(p.main.get_text()).count(norm(ps[1].text)),1)
  self.assertEqual(norm(p.main.get_text()).count(norm(ps[-2].text)),1)
  self.assertIn('Answer: C',p.select_one('#tri').text)
  self.assertFalse(p.select('#reader-poll form,#reader-poll button,#reader-question,#on-this-day'))
  self.assertTrue(p.select_one('.intro .eyebrow').text.startswith('Wednesday, December 30, 2026'))
 def test_latest_and_navigation(self):
  for name in ['index.html','archive.html']:
   text=(ROOT/name).read_text();cfg=read_config(text);p=BeautifulSoup(text,'html.parser')
   expected=[f'editions/2026-12-{d}.html' for d in ['30','28','27']]
   self.assertEqual([e['url'] for e in cfg['editions'] if e['url'] in expected],expected)
   self.assertEqual([a['href'] for a in p.select('#edition-grid .card-link') if a['href'] in expected],expected)
   self.assertEqual(sum(e['url']==expected[0] for e in cfg['editions']),1)
   self.assertEqual(sum(a['href']==expected[0] for a in p.select('#edition-grid .card-link')),1)
  self.assertTrue(self.page.select_one('.ed-nav').find('a',href='2026-12-28.html'))
  previous=(ROOT/'editions/2026-12-28.html').read_text()
  self.assertTrue(BeautifulSoup(previous,'html.parser').select_one('.ed-nav').find('a',href='2026-12-30.html'))
  self.assertEqual(re.findall(r'<form\b.*?</form>',str((ROOT/'editions/2026-12-30.html').read_text()),re.S),re.findall(r'<form\b.*?</form>',previous,re.S))
 def test_unique_anchors(self):
  ids=[x['id'] for x in self.page.select('[id]')];self.assertEqual(len(ids),len(set(ids)))
  for a in self.page.select('a[href^="#"]'):self.assertIsNotNone(self.page.find(id=a['href'][1:]),a['href'])
