"""Offline verification of canonical contact data, VCF/QR integrity and release gate."""
import json, hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 q=Path(tmp)
 for folder in ('assets','content','scripts'):shutil.copytree(ROOT/folder,q/folder)
 cfg=json.loads((q/'content/site.json').read_text());cfg['bookings']={'url':'','legal_approved':False,'public_link_verified':False};(q/'content/site.json').write_text(json.dumps(cfg));card=cfg['contact_card'];expected='https://franz-josefposs.de/visitenkarte/'
 assert card['qr_url']==expected
 assert hashlib.sha256((q/'assets/vcard-qr.png').read_bytes()).hexdigest()==card['qr_sha256']
 class Tags(HTMLParser):
  def __init__(self,s):super().__init__();self.tags=[];self.feed(s)
  def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
 def build(*args):return subprocess.run([sys.executable,str(q/'scripts/build.py'),*args],capture_output=True,text=True)
 result=build();assert result.returncode==0,result.stderr
 page=q/'dist/visitenkarte/index.html';text=page.read_text();tags=Tags(text).tags
 assert '<html lang="de">' in text and text.count('<h1>')==1
 assert 'Franz-Josef Poß' in text and 'Klaus-Kordel-Straße 18' in text and '54296 Trier' in text
 assert 'href="tel:+4965859929912"' in text and 'href="mailto:info@franz-josefposs.de"' in text
 assert 'download="Franz-Josef-Poss.vcf"' in text and 'download="Franz-Josef-Poss-QR.png"' in text
 assert 'href="https://franz-josefposs.de/visitenkarte/"' in text and 'id="vcard-share"' in text and 'id="vcard-print"' in text
 review='https://search.google.com/local/writereview?placeid=ChIJ5Y5eu_BjlUcR_KBwKNtz4uU'
 links=[a for tag,a in tags if tag=='a' and a.get('href')==review]
 assert len(links)==1 and text.count(review)==1 and 'Google-Bewertung abgeben' in text
 assert links[0]['rel']=='noopener noreferrer' and links[0]['referrerpolicy']=='no-referrer'
 assert links[0]['class']=='btn secondary'
 assert all(not a.get('src','').startswith(('https:','http:','//')) for tag,a in tags)
 for tag,a in tags:
  for attr in ['href','src']:
   x=a.get(attr,'')
   if x and not x.startswith(('https:','tel:','mailto:','#')):assert (page.parent/x.split("#",1)[0]).exists(),x
 raw=(page.parent/'franz-josef-poss.vcf').read_bytes()
 assert raw.startswith(b'BEGIN:VCARD\r\nVERSION:3.0\r\n') and raw.endswith(b'END:VCARD\r\n')
 assert b'\n' not in raw.replace(b'\r\n',b'') and b'\r' not in raw.replace(b'\r\n',b'')
 assert all(len(line)<=75 for line in raw.split(b'\r\n'))
 rows=raw.decode('utf-8').replace('\r\n ','').split('\r\n')
 assert 'N:Poß;Franz-Josef;;;' in rows and 'FN:Franz-Josef Poß' in rows
 assert 'TEL;TYPE=WORK,VOICE:+4965859929912' in rows and len([r for r in rows if r.startswith('TEL')])==1
 assert 'EMAIL;TYPE=INTERNET,WORK:info@franz-josefposs.de' in rows
 assert 'ADR;TYPE=WORK:;;Klaus-Kordel-Straße 18;Trier;Rheinland-Pfalz;54296;Deutschland' in rows
 assert 'URL:https://franz-josefposs.de/' in rows and any('Trier\\, Bitburg' in row for row in rows)
 assert (q/'dist/assets/brand-mark.png').read_bytes()==(q/'assets/brand-mark.png').read_bytes()
 legal=q/'content/legal';legal.mkdir(exist_ok=True)
 for name in ('impressum','datenschutz'):(legal/f'{name}.html').write_text('<h1>Test</h1><p>'+'Synthetischer Test. '*12+'</p>')
 result=build('--production');assert result.returncode==0,result.stderr
 assert '<link rel="canonical" href="'+expected+'">' in page.read_text()
 assert '<loc>'+expected+'</loc>' in (q/'dist/sitemap.xml').read_text()
 assert 'index,follow' in page.read_text()
 cfg['contact_card']['qr_sha256']='0'*64;(q/'content/site.json').write_text(json.dumps(cfg));assert build('--production').returncode!=0
 print('PASS: QR payload pin, vCard CRLF/UTF-8/75-octet folding and escaping, contact identity, local assets, nested links, canonical/sitemap and integrity gate')
