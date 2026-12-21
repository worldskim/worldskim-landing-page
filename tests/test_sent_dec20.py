import hashlib,json,re,unittest
from pathlib import Path
from bs4 import BeautifulSoup
from scripts.sync_editions import read_config
ROOT=Path(__file__).resolve().parents[1]
norm=lambda t:re.sub(r'\s+',' ',t).strip()
class Dec20SourceIntegrity(unittest.TestCase):
 def setUp(self):
  self.source=BeautifulSoup((ROOT/'docs/dec20-2026/sent-source.txt').read_text(),'html.parser')
  self.page=BeautifulSoup((ROOT/'editions/2026-12-20.html').read_text(),'html.parser')
 def test_editorial_conservation(self):
  s,p=self.source,self.page
  for h in s.find_all('h3'):
   self.assertIn(norm(h.text),norm(p.select_one('main').text))
   for para in h.parent.find_all('p',recursive=False):
    self.assertIn(norm(para.text),norm(p.select_one('main').text))
  for section in ['world-view','need-to-know','money-markets','future-frontiers','the-score','life-culture']:
   ps=s.find(id=section).parent.find_all('p',recursive=False)[1:]
   self.assertEqual([norm(x.text) for x in ps],[norm(x.text) for x in p.select(f'#{section} > p')])
  for a in s.select('a[href]'):
   href=a['href']
   if not any(x in href for x in ['worldskim.com','mailto:','facebook.com','twitter.com','threads.net','linkedin.com','reddit.com','wa.me','*|','#']):
    self.assertIsNotNone(p.find('a',href=href),href)
  for image in s.select('img[src*="images.unsplash.com"]'):
   self.assertIsNotNone(p.find('img',src=image['src']))
 def test_sent_poll_and_explicit_trivia_answer(self):
  s,p=self.source,self.page
  poll=next(x for x in s.find_all('p') if x.get_text(strip=True)=='Quick Poll').parent
  for para in poll.find_all('p',recursive=False):
   self.assertIn(norm(para.text),norm(p.select_one('#reader-poll').text))
  self.assertEqual([a['href'] for a in poll.find_all('a')],[a['href'] for a in p.select('#reader-poll a')])
  trivia=next(x for x in s.find_all('p') if x.get_text(strip=True)=='Daily Trivia').parent
  for para in trivia.find_all('p',recursive=False)[1:]:
   self.assertIn(norm(para.text),norm(p.select_one('#tri').text))
  self.assertEqual([x.get_text() for x in p.select('#tri .qz-opt')],['AIsrael And Syria', 'BIsrael And Lebanon', 'CIndia And Pakistan', 'DCyprus'])
  self.assertFalse(p.select('#tri button'));self.assertIsNone(p.select_one('#tri').get('data-answer'))
  self.assertIsNone(p.select_one('#on-this-day'))
  self.assertLess(str(p).index('id="reader-poll"'),str(p).index('id="tri"'))
 def test_source_digest_and_cover(self):
  r=json.loads((ROOT/'docs/dec20-2026/receipt.json').read_text());p=self.page
  raw=(ROOT/'docs/dec20-2026/sent-source.txt').read_text()
  self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),'4171ea067ab211ade5657a159a345c9f6e10a1e96fe690e8c62fb8ccff69c117')
  self.assertEqual('sha256:'+hashlib.sha256(norm(raw).encode()).hexdigest(),r['content_digest'])
  self.assertEqual(r['status'],'complete');self.assertEqual(r['num_sent'],2806)
  self.assertEqual(p.select_one('#s1 img')['src'],r['cover']['url'])
  for key in ['og:image','twitter:image']:
   self.assertEqual(p.find('meta',attrs={'property' if key.startswith('og') else 'name':key})['content'],r['cover']['url'])
  self.assertTrue(p.find('a',href='https://unsplash.com/photos/factories-with-smoke-under-cloudy-sky-6xeDIZgoPaw'))
  self.assertIn('Contextual file photo',p.select_one('#s1 .photo-credit').text)
  self.assertEqual(p.select_one('link[rel="canonical"]')['href'],'https://worldskim.com/editions/2026-12-20.html')
  self.assertNotIn('*|UNSUB|*',str(p))
 def test_latest_cards_carousel_and_navigation(self):
  for name in ['index.html','archive.html']:
   text=(ROOT/name).read_text();cfg=read_config(text);p=BeautifulSoup(text,'html.parser')
   expected=[f'editions/2026-12-{d}.html' for d in ['20','19','18']]
   self.assertEqual([e['url'] for e in cfg['editions'] if e['url'] in ['editions/2026-12-20.html','editions/2026-12-19.html','editions/2026-12-18.html']],expected)
   self.assertEqual([a['href'] for a in p.select('#edition-grid .card-link') if a['href'] in ['editions/2026-12-20.html','editions/2026-12-19.html','editions/2026-12-18.html']],expected)
   self.assertEqual(sum(e['url']==expected[0] for e in cfg['editions']),1)
   for a in p.find_all('a'):
    if a.get_text(strip=True) in ['Latest edition',"Today's trivia"]:
     self.assertIn('editions/2026-12-',a['href'])
  p=BeautifulSoup((ROOT/'index.html').read_text(),'html.parser')
  self.assertEqual(len(json.loads(p.select_one('.switcher')['data-items'])),3)
  previous=BeautifulSoup((ROOT/'editions/2026-12-19.html').read_text(),'html.parser')
  self.assertTrue(previous.select_one('.ed-nav').find('a',href='2026-12-20.html'))
  self.assertTrue(self.page.select_one('.ed-nav').find('a',href='2026-12-19.html'))
 def test_internal_anchors_and_signup(self):
  for a in self.page.select('a[href^="#"]'):
   self.assertIsNotNone(self.page.find(id=a['href'][1:]),a['href'])
  previous=(ROOT/'editions/2026-12-19.html').read_text()
  self.assertEqual(re.findall(r'<form\b.*?</form>',str((ROOT/'editions/2026-12-20.html').read_text()),re.S),re.findall(r'<form\b.*?</form>',previous,re.S))
