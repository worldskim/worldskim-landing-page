import hashlib,json,re,unittest
from pathlib import Path
from bs4 import BeautifulSoup
from scripts.sync_editions import read_config
ROOT=Path(__file__).resolve().parents[1]
norm=lambda t:re.sub(r'\s+',' ',t).strip()
class Dec22SourceIntegrity(unittest.TestCase):
 def setUp(self):
  self.source=BeautifulSoup((ROOT/'docs/dec22-2026/sent-source.txt').read_text(),'html.parser')
  self.page=BeautifulSoup((ROOT/'editions/2026-12-22.html').read_text(),'html.parser')
 def test_editorial_conservation(self):
  s,p=self.source,self.page;body=norm(p.main.text)
  for h in s.find_all('h3'):
   self.assertIn(norm(h.text),body)
   for para in h.parent.find_all('p',recursive=False):self.assertIn(norm(para.text),body)
  for section in ['world-view','need-to-know','money-markets','future-frontiers','the-score','life-culture']:
   ps=s.find(id=section).parent.parent.find_all('p',recursive=False)[1:]
   self.assertEqual([norm(x.text) for x in ps],[norm(x.text) for x in p.select(f'#{section} > p')])
  for label in ['Extra Bits','On This Day','Daily Trivia']:
   sec=next(x for x in s.find_all('p') if x.get_text(strip=True)==label).parent
   for para in sec.find_all('p',recursive=False)[1:]:self.assertIn(norm(para.text),body)
  for a in s.select('a[href]'):
   href=a['href']
   if href.startswith('http') and not any(x in href for x in ['worldskim.com','facebook.com','twitter.com','threads.net','linkedin.com','reddit.com','whatsapp.com','mailerlite.com']):
    self.assertIsNotNone(p.main.find('a',href=href),href)
 def test_source_digest_cover_and_metadata(self):
  r=json.loads((ROOT/'docs/dec22-2026/receipt.json').read_text());p=self.page
  raw=(ROOT/'docs/dec22-2026/sent-source.txt').read_text()
  self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),'0faa5edf7256b0b3605ada62b62a1bdf6820e31cc043a768fa4f990d19be07fa')
  self.assertEqual('sha256:'+hashlib.sha256(norm(raw).encode()).hexdigest(),r['content_digest'])
  self.assertEqual(r['status'],'sent');self.assertEqual(r['account_id'],'2881126');self.assertTrue(r['finished_at'])
  self.assertEqual(p.select_one('#s1 img')['src'],r['cover']['url'])
  for key in ['og:image','twitter:image']:
   self.assertEqual(p.find('meta',attrs={'property' if key.startswith('og') else 'name':key})['content'],r['cover']['url'])
  self.assertTrue(p.find('a',href=r['cover']['original_url']))
  self.assertIn('Contextual file photo',p.select_one('#s1 .photo-credit').text)
  self.assertEqual(p.select_one('link[rel="canonical"]')['href'],'https://worldskim.com/editions/2026-12-22.html')
  self.assertNotIn('{$unsubscribe}',str(p));self.assertEqual(len(p.select('#s1 img,#s2 img,#s3 img,#deep-dive img')),1)
 def test_source_has_no_poll_or_multiple_choice(self):
  self.assertFalse(self.page.select('#reader-poll'))
  self.assertFalse(self.page.select('#tri button,#tri .qz-opt'));self.assertIsNone(self.page.select_one('#tri').get('data-answer'))
  self.assertIn('Answer: the Nancy Grace Roman Space Telescope.',self.page.select_one('#tri').text)
  self.assertEqual(self.page.select_one('#tri h2').text,'Daily Trivia')
  self.assertNotIn('Kerch%20Bridge',str(self.page.select_one('.share')))
  self.assertTrue(self.page.select_one('#on-this-day'));self.assertTrue(self.page.select_one('#extra-bits'))
 def test_latest_cards_carousel_and_navigation(self):
  for name in ['index.html','archive.html']:
   text=(ROOT/name).read_text();cfg=read_config(text);p=BeautifulSoup(text,'html.parser')
   expected=[f'editions/2026-12-{d}.html' for d in ['22','21','20']]
   self.assertEqual([e['url'] for e in cfg['editions'][:3]],expected)
   self.assertEqual([a['href'] for a in p.select('#edition-grid .card-link')[:3]],expected)
   self.assertEqual(sum(e['url']==expected[0] for e in cfg['editions']),1)
   for a in p.find_all('a'):
    if a.get_text(strip=True) in ['Latest edition',"Today's trivia"]:self.assertIn('2026-12-22.html',a['href'])
  p=BeautifulSoup((ROOT/'index.html').read_text(),'html.parser')
  self.assertEqual([x[0] for x in json.loads(p.select_one('.switcher')['data-items'])],[h.text for h in self.source.find_all('h3')[:3]])
  previous=BeautifulSoup((ROOT/'editions/2026-12-21.html').read_text(),'html.parser')
  self.assertTrue(previous.select_one('.ed-nav').find('a',href='2026-12-22.html'))
  self.assertTrue(self.page.select_one('.ed-nav').find('a',href='2026-12-21.html'))
 def test_internal_anchors_and_current_signup(self):
  for a in self.page.select('a[href^="#"]'):self.assertIsNotNone(self.page.find(id=a['href'][1:]),a['href'])
  ids=[x['id'] for x in self.page.select('[id]')];self.assertEqual(len(ids),len(set(ids)))
  previous=(ROOT/'editions/2026-12-21.html').read_text()
  self.assertEqual(re.findall(r'<form\b.*?</form>',(ROOT/'editions/2026-12-22.html').read_text(),re.S),re.findall(r'<form\b.*?</form>',previous,re.S))
