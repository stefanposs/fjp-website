"""Offline booking-link, privacy and release tests. Never contact Microsoft."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
class Tags(HTMLParser):
 def __init__(self,t): super().__init__(); self.tags=[]; self.feed(t)
 def handle_starttag(self,tag,attrs): self.tags.append((tag,dict(attrs)))
with tempfile.TemporaryDirectory() as tmp:
 q=Path(tmp)
 for folder in ('assets','content','scripts'):shutil.copytree(ROOT/folder,q/folder)
 (q/'content/legal').mkdir(exist_ok=True)
 for name in ('impressum','datenschutz'):
  (q/'content/legal'/f'{name}.html').write_text('<h1>Synthetischer Rechtstext</h1><p>'+('Nur isolierter Test. '*12)+'</p>')
 p=q/'content/site.json';cfg=json.loads(p.read_text())
 def configure(url,approved=False,verified=False):
  cfg['bookings']={'url':url,'legal_approved':approved,'public_link_verified':verified};p.write_text(json.dumps(cfg))
 def build(*args):return subprocess.run([sys.executable,str(q/'scripts/build.py'),*args],capture_output=True,text=True)
 def assert_ok(*args):
  r=build(*args);assert r.returncode==0,r.stderr
 configure('');assert_ok();assert_ok('--production')
 for file in (q/'dist').rglob('*.html'):
  disabled=file.read_text();assert 'booking-link' not in disabled and 'Rückruf vereinbaren' not in disabled and 'Rückruf buchen' not in disabled and 'outlook.office.com/book/' not in disabled,file
 for bad in ('http://outlook.office.com/book/test','https://outlook.office.com.evil.invalid/book/test','https://outlook.office.com@evil.invalid/book/test','https://outlook.office.com/'):
  configure(bad);assert build().returncode!=0,bad
 url='https://outlook.office.com/book/SYNTHETIC-NOT-A-REAL-PAGE/'
 configure(url);assert_ok();assert build('--production').returncode!=0
 for file in (q/'dist').glob('*.html'):
  page=file.read_text();tags=Tags(page).tags
  links=[attrs for tag,attrs in tags if tag=='a' and 'booking-link' in attrs.get('class','').split()]
  legal=file.stem in ('impressum','datenschutz','bildnachweise')
  assert bool(links)!=legal,file
  for attrs in links:
   assert attrs['href']==url
   assert attrs['referrerpolicy']=='no-referrer'
  assert not any(tag in ('iframe','script','img','link') and any('outlook.office.com' in a.get(k,'') for k in ('src','href')) for tag,a in tags)
  if not legal:
   assert 'Ich rufe Sie zum gewählten Termin an.' in page and 'Videogespräch per Teams' in page
   assert 'Rückruf vereinbaren' in page and 'Rückruf buchen' in page
   assert 'tel:+4965859929912' in page and 'mailto:info@franz-josefposs.de' in page
 card=(q/'dist/visitenkarte/index.html').read_text()
 assert card.count('booking-link')==1 and 'Rückruf vereinbaren' in card and 'Videogespräch per Teams' in card
 assert 'Kontakt speichern' in card and 'mailto:info@franz-josefposs.de' in card and 'tel:+4965859929912' in card
 assert 'href="../datenschutz.html"' in card
 assert not any(tag in ('iframe','script','img','link') and any('outlook.office.com' in a.get(k,'') for k in ('src','href')) for tag,a in Tags(card).tags)
 legal=q/'content/legal/datenschutz.html'
 legal.write_text(legal.read_text()+'<h2 id="terminbuchung">Microsoft Bookings</h2><p>Nur isolierter Test, keine Freigabe.</p>')
 configure(url,True);assert_ok('--review');assert build('--production').returncode!=0
 configure(url,False,True);assert build('--production').returncode!=0
 configure(url,True,True);assert_ok('--production')
 assert 'id="terminbuchung"' in (q/'dist/datenschutz.html').read_text()
 assert 'href="datenschutz.html#terminbuchung"' in (q/'dist/index.html').read_text()
 assert 'href="../datenschutz.html#terminbuchung"' in (q/'dist/visitenkarte/index.html').read_text()
 assert 'href="#terminbuchung"' in (q/'preview.html').read_text() or 'href="#datenschutz"' in (q/'preview.html').read_text()
print('PASS: Bookings feature disabled, allowlist, publish gate, five conversion pages, three legal pages and no third-party loads')
