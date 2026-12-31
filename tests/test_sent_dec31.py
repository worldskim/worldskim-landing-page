import hashlib,json,re,unittest
from pathlib import Path
from bs4 import BeautifulSoup
from scripts.sync_editions import read_config
ROOT=Path(__file__).resolve().parents[1]
norm=lambda t:re.sub(r'\s+',' ',t).strip()
class Dec31SourceIntegrity(unittest.TestCase):
 def setUp(self):
  self.source=BeautifulSoup((ROOT/'docs/dec31-2026/sent-source.txt').read_text(),'html.parser')
  self.page=BeautifulSoup((ROOT/'editions/2026-12-31.html').read_text(),'html.parser')
 def test_exact_ordered_editorial_and_links(self):
  s,p=self.source,self.page;body=norm(p.main.text)
  for i,h in enumerate(s.find_all('h3')):
   section=p.select_one(f'#s{i+1}' if i<3 else '#deep-dive')
   self.assertEqual(section.h3.text,h.text)
   expected=[norm(x.text) for x in h.find_next_siblings('p')]
   actual=[norm(x.text) for x in section.find_all('p',recursive=False) if not x.get('class')==['photo-credit']]
   self.assertEqual(actual[-len(expected):],expected)
   self.assertEqual(norm(section.find_all('p',recursive=False)[-len(expected)-1].text),norm(h.find_previous_sibling('p').text))
   for x in h.find_next_siblings('p'):self.assertEqual(body.count(norm(x.text)),1)
  for i,section in enumerate(['world-view','need-to-know','money-markets','future-frontiers','the-score','life-culture'],1):
   self.assertEqual([norm(x.text) for x in s.select(f'p[data-news-category="{i}"]')],[norm(x.text) for x in p.select(f'#{section} > p')])
   self.assertEqual(p.select_one(f'#{section} h2').text,s.select_one(f'p[data-news-category="{i}"]').find_previous_sibling('p').text)
  editorials=[h.parent for h in s.find_all('h3')]+[x.parent for x in s.select('p[data-news-slot="1"]')]
  seen=set()
  for cell in editorials:
   if id(cell) in seen:continue
   seen.add(id(cell))
   for a in cell.select('a[href]'):
    matches=p.main.find_all('a',href=a['href']);self.assertTrue(matches,a['href'])
    self.assertIn(a.text,[m.text for m in matches])
    match=next(m for m in matches if m.text==a.text)
    self.assertFalse(re.match(r'https?://',match.get_text(strip=True)))
  self.assertEqual(p.select_one('.signoff p').text,next(x.text for x in s.find_all('p') if x.text.startswith('Thank you for reading')))
 def test_digest_cover_metadata(self):
  r=json.loads((ROOT/'docs/dec31-2026/receipt.json').read_text());p=self.page
  raw=(ROOT/'docs/dec31-2026/sent-source.txt').read_text()
  self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),'1e4a51934fdcbbcfb55c5d3684ec47b6538f0311e1964690bc111f525c79fa1b')
  self.assertEqual('sha256:'+hashlib.sha256(norm(raw).encode()).hexdigest(),r['content_digest'])
  self.assertEqual(r['id'],'208369816059250630');self.assertEqual(r['status'],'sent');self.assertEqual(r['num_sent'],2491)
  self.assertEqual(p.select_one('#s1 img')['src'],r['cover']['url'])
  for key in ['og:image','twitter:image']:
   self.assertEqual(p.find('meta',attrs={'property' if key.startswith('og') else 'name':key})['content'],r['cover']['url'])
  self.assertTrue(p.find('a',href=r['cover']['original_url']))
  self.assertIn('Illustrative file photo',p.select_one('#s1 .photo-credit').text)
  self.assertEqual(p.select_one('link[rel="canonical"]')['href'],'https://worldskim.com/editions/2026-12-31.html')
  self.assertEqual(p.title.text,r['subject']);self.assertNotIn('{$',str(p))
 def test_trivia_and_no_inherited_poll(self):
  s,p=self.source,self.page
  label=s.find(string=lambda x:x and x.strip()=='DAILY TRIVIA').parent
  ps=label.find_next_siblings('p')
  self.assertEqual([norm(x.text) for x in p.select('#tri > p')],[norm(x.text) for x in ps])
  for para in ps:self.assertEqual(norm(p.main.get_text()).count(norm(para.text)),1)
  self.assertIn('Answer: C)',p.select_one('#tri').text)
  self.assertFalse(p.select('#reader-poll,#reader-question,#on-this-day'))
  self.assertTrue(p.select_one('.intro .eyebrow').text.startswith('Thursday, December 31, 2026'))
 def test_latest_and_navigation(self):
  for name in ['index.html','archive.html']:
   text=(ROOT/name).read_text();cfg=read_config(text);p=BeautifulSoup(text,'html.parser')
   expected=[f'editions/2026-12-{d}.html' for d in ['31','30','28']]
   self.assertEqual([e['url'] for e in cfg['editions'][:3]],expected)
   self.assertEqual([a['href'] for a in p.select('#edition-grid .card-link')[:3]],expected)
   self.assertEqual(sum(e['url']==expected[0] for e in cfg['editions']),1)
   self.assertEqual(sum(a['href']==expected[0] for a in p.select('#edition-grid .card-link')),1)
  self.assertTrue(self.page.select_one('.ed-nav').find('a',href='2026-12-30.html'))
  previous=(ROOT/'editions/2026-12-30.html').read_text()
  self.assertTrue(BeautifulSoup(previous,'html.parser').select_one('.ed-nav').find('a',href='2026-12-31.html'))
  self.assertEqual(re.findall(r'<form\b.*?</form>',(ROOT/'editions/2026-12-31.html').read_text(),re.S),re.findall(r'<form\b.*?</form>',previous,re.S))
 def test_unique_anchors_and_source_order(self):
  ids=[x['id'] for x in self.page.select('[id]')];self.assertEqual(len(ids),len(set(ids)))
  for a in self.page.select('a[href^="#"]'):self.assertIsNotNone(self.page.find(id=a['href'][1:]),a['href'])
  source=[norm(x.text) for x in self.source.select('p[data-news-category]')]
  page=[norm(x.text) for x in self.page.select('p.brief')]
  self.assertEqual(page,source)
