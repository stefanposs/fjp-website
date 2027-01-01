import json, re, subprocess, sys, tempfile, shutil
from pathlib import Path
from html.parser import HTMLParser
root=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,str(root/'scripts/build.py')],check=True)
class Scan(HTMLParser):
 def __init__(self):
  super().__init__();self.tags=[];self.ids=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.tags.append((tag,a))
  if 'id' in a:self.ids.append(a['id'])
checks=0
def ck(cond,msg):
 global checks
 assert cond,msg
 checks+=1
for f in sorted((root/'dist').glob('*.html')):
 t=f.read_text();s=Scan();s.feed(t)
 ck('<html lang="de">' in t,f'{f.name}: lang')
 ck(t.count('<h1>')==1,f'{f.name}: h1')
 ck('name="description"' in t and '<title>' in t,f'{f.name}: SEO')
 ck('noindex,nofollow' in t,f'{f.name}: noindex')
 ck(len(set(s.ids))==len(s.ids),f'{f.name}: IDs')
 ck(not re.search(r'localStorage|sessionStorage|document\.cookie|gtag\(|fbq\(',t),f'{f.name}: tracker')
 for tag,a in s.tags:
  if tag=='img':ck('alt' in a,f'{f.name}: alt')
  for attr in ('src','href'):
   if attr not in a:continue
   h=a[attr]
   if h.startswith(('https://','mailto:','tel:','data:')): 
    if attr=='src':ck(h.startswith('data:'),f'{f.name}: external image/script')
    continue
   base,_,anchor=h.partition('#'); dst=f.parent/base if base else f
   ck(dst.exists(),f'{f.name}: broken {h}')
   if anchor and dst.suffix=='.html':
    other=Scan();other.feed(dst.read_text());ck(anchor in other.ids,f'{f.name}: missing anchor {h}')
home=(root/'dist/index.html').read_text()
ld=re.search(r'<script type="application/ld\+json">(.*?)</script>',home).group(1)
ck(json.loads(ld)['name'].startswith('Franz-Josef Poß'),'LocalBusiness schema')
ck((root/'dist/robots.txt').read_text()=='User-agent: *\nDisallow: /\n','robots blocks preview')
ck(not (root/'dist/sitemap.xml').exists(),'preview not in sitemap')
portable=(root/'preview.html').read_text();ck('data:image/webp;base64,' in portable,'portable pictures')
ck('href="#detail-sanierung"' in portable,'portable details')
ck(not re.search(r'(?:src|href)="assets/',portable),'portable no separate assets')
with tempfile.TemporaryDirectory() as gate_tmp:
 qgate=Path(gate_tmp)
 for folder in ('content','assets','scripts'): shutil.copytree(root/folder,qgate/folder)
 cfg_gate=json.loads((qgate/'content/site.json').read_text());cfg_gate['legal_approved']=False
 (qgate/'content/site.json').write_text(json.dumps(cfg_gate))
 ck(subprocess.run([sys.executable,str(qgate/'scripts/build.py'),'--production'],capture_output=True).returncode!=0,'publish gate')
ck(json.loads(ld)['address']['streetAddress']=='Klaus-Kordel-Straße 18','corrected business street')
ck(json.loads(ld)['telephone']=='+4965859929912','confirmed business phone')
ck('tel:+496585991414' not in portable and '06585 991414' not in portable,'old phone removed from interactive preview')
ck(json.loads(ld)['address']['postalCode']=='54296' and json.loads(ld)['address']['addressLocality']=='Trier','corrected city and postcode')
ck('Im Unterland 17' not in portable and '54310' not in portable,'old business address removed')
ck(home.count('class="need"')==3,'three needs-first paths')
ck('assets/house.webp' in home and 'kein Referenzprojekt' in home,'local regional image')
ck('assets/portrait-fjp.webp' in home and 'portrait-hero' in home,'actual portrait in hero')
ck('assets/brand-mark.svg' in home and 'logo-original.png' not in home,'new vector logo')
ck(portable.count('data:image/webp;base64,')>=2 and 'data:image/svg+xml;base64,' in portable,'portable portrait and vector logo')
ck('Einwilligung zur Veröffentlichung wurde bestätigt' in (root/'dist/bildnachweise.html').read_text(),'portrait rights stated')
ck('family.webp' not in home and 'trier.webp' not in home,'no third-party lifestyle image')
ck('id="decision-card"' in home and 'data-goal="kosten"' in home,'consultation check')
ck('data-portable="true"' in portable,'portable consultation check')
ck('CC0 1.0' in (root/'dist/bildnachweise.html').read_text(),'hero provenance')
ck('Energieberatung in Trier und Bitburg.' in home.split('<h1>',1)[1].split('</h1>',1)[0],'H1 local intent')
home_scan=Scan();home_scan.feed(home)
booking_url=json.loads((root/'content/site.json').read_text()).get('bookings',{}).get('url','')
ck(any(tag=='a' and a.get('href')=='tel:+4965859929912' for tag,a in home_scan.tags),'direct phone surfaced')
ck(any(tag=='a' and a.get('href','').startswith('mailto:info@franz-josefposs.de?subject=') and 'body=' in a.get('href','') for tag,a in home_scan.tags),'prepared email only')
ck('class="mobile-contact"' in home and 'class="has-mobile-contact"' in home,'mobile contact bar')
ck(home.index('class="hero-intro"')<home.index('class="hero-photo portrait-hero"')<home.index('class="hero-engagement"'),'logical mobile reading order title, person, actions')
ck('Sanieren mit Plan.' in home.split('<h1>',1)[1].split('</h1>',1)[0],'compact hero heading')
ck(home.count('class="btn primary hero-phone"')==1 if not booking_url else home.count('class="btn primary booking-link"')==2,'single in-hero primary contact and mobile fallback')
ck('class="hero-engagement"' in home and 'hero-copy' not in home,'separate hero engagement')

ck('class="mobile-contact"' not in (root/'dist/impressum.html').read_text(),'no conversion bar on legal pages')
ck('class="mobile-contact"' not in (root/'dist/datenschutz.html').read_text(),'no conversion bar on privacy page')
ck('class="mobile-contact"' not in (root/'dist/bildnachweise.html').read_text(),'no conversion bar on credits')
ck(json.loads((root/'content/site.json').read_text())['domain']=='https://'+(root/'docs/CNAME').read_text().strip(),'configured production domain matches existing CNAME')
ck('href="kosten-energieberatung-trier.html"' in home,'cost guide linked')
ck('id="guide-kosten"' in portable and 'href="#guide-kosten"' in portable,'portable guide included')
ck((root/'assets/portrait-fjp.webp').stat().st_size<100000,'performance: portrait under 100 KB')
ck(json.loads(ld)['@id'].endswith('/#beratung'),'stable business ID')
ck({x['name'] for x in json.loads(ld)['areaServed']}=={'Trier','Landkreis Trier-Saarburg','Bitburg','Verbandsgemeinde Bitburger Land'},'confirmed regional service areas')
ck('Trier, Bitburg und Umgebung' in portable and 'Bitburger Land' in portable,'regional coverage visible')
ck(json.loads(ld)['address']['addressLocality']=='Trier','office remains Trier')
for slug in ('energieberatung-trier','sanierungsplanung','foerdermittelberatung'):
 text=(root/'dist'/f'{slug}.html').read_text()
 ck('class="example-grid"' in text and 'class="sources-note"' in text,slug+' decision specific content')
 ck('class="result-box"' in text or 'result-box' in text,slug+' deliverable')
 ck('https://' in text,slug+' citations')
 ck('So bereiten Sie Ihre Anfrage vor' in text,slug+' specific request cues')
 ck('class="mobile-contact"' in text,slug+' mobile contact bar')
 ck('body=' in text and 'tel:+4965859929912' in text,slug+' direct mail and call paths')
# Ensure portable anchor and file integrity, including new guide and links.
scan=Scan();scan.feed(portable)
ck(len(scan.ids)==len(set(scan.ids)),'portable IDs unique')
for tag,a in scan.tags:
 href=a.get('href','')
 if href.startswith('#'):ck(href[1:] in scan.ids,'portable anchor '+href)
 if href.endswith('.html') and not href.startswith('https://'):ck(False,'dangling standalone link '+href)
ck('noindex,nofollow' in portable,'portable draft protected')
ck(portable.count('<h1>')==1,'portable single primary heading')
# Test production architecture only with fake data in a separate temp copy, not published.
with tempfile.TemporaryDirectory() as tmp:
 q=Path(tmp);shutil.copytree(root/'content',q/'content');shutil.copytree(root/'assets',q/'assets');shutil.copytree(root/'scripts',q/'scripts');cfg=json.loads((q/'content/site.json').read_text())
 for k in ('verified_for_publication','hosting_approved','legal_approved','content_approved','image_rights_approved'):cfg[k]=True
 cfg['domain']='https://example.invalid';cfg['bookings']={'url':'','legal_approved':False};cfg['contact_card']={'enabled':False};(q/'content/site.json').write_text(json.dumps(cfg))
 registry=json.loads((q/'content/image-rights.json').read_text()); registry['public_release_approved']=True
 for asset in registry['assets']:asset['release_approved']=True
 (q/'content/image-rights.json').write_text(json.dumps(registry))
 (q/'content/legal').mkdir(exist_ok=True)
 for name in ('impressum','datenschutz'):(q/'content/legal'/f'{name}.html').write_text('<h1>Synthetischer Rechtstext</h1><p>'+('Nur isolierter Test. '*12)+'</p>')
 for bad in ('TODO','Entwurf','Platzhalter','vorläufig'):
  legal=q/'content/legal/impressum.html'
  original=legal.read_text()
  legal.write_text(original+'<p>'+bad+'</p>')
  result=subprocess.run([sys.executable,str(q/'scripts/build.py'),'--production'],capture_output=True)
  ck(result.returncode!=0 and 'Freigegebene Rechtstexte fehlen' in result.stderr.decode(errors='replace'), 'production blocks placeholder '+bad)
  legal.write_text(original)
 subprocess.run([sys.executable,str(q/'scripts/build.py'),'--production'],check=True,capture_output=True)
 credits=(q/'dist/bildnachweise.html').read_text()
 ck('ist Voraussetzung für die Veröffentlichung' not in credits and 'Freigabe der Wort-Bild-Marke durch den Rechteinhaber liegt vor' in credits,'approved production credit wording')
 t=(q/'dist/index.html').read_text()
 ck('rel="canonical" href="https://example.invalid/"' in t,'production canonical')
 for page_file in sorted((q/'dist').glob('*.html')):
  page_text=page_file.read_text();page_scan=Scan();page_scan.feed(page_text)
  expected='https://example.invalid/'+('' if page_file.name=='index.html' else page_file.name)
  canon=[a.get('href') for tag,a in page_scan.tags if tag=='link' and a.get('rel')=='canonical']
  og_urls=[a.get('content') for tag,a in page_scan.tags if tag=='meta' and a.get('property')=='og:url']
  ck(canon==[expected],page_file.name+' self canonical')
  ck(og_urls==[expected],page_file.name+' social self URL')
  ck('https://stefanposs.github.io/fjp-website' not in page_text,page_file.name+' no old domain')
  if page_file.name in ('energieberatung-trier.html','sanierungsplanung.html','foerdermittelberatung.html'):
   service_ld=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',page_text).group(1))
   ck(service_ld['url']==expected and service_ld['provider']['@id']=='https://example.invalid/#beratung',page_file.name+' Service schema URL and provider')
 ck('https://stefanposs.github.io/fjp-website' not in (q/'dist/sitemap.xml').read_text(),'no old sitemap domain')
 ck('https://stefanposs.github.io/fjp-website' not in (q/'dist/robots.txt').read_text(),'no old robots domain')
 ck('index,follow' in t and 'noindex,nofollow' not in t,'production indexable')
 ck('User-agent: OAI-SearchBot\nAllow: /' in (q/'dist/robots.txt').read_text(),'production search bot')
 ck('User-agent: GPTBot\nDisallow: /' in (q/'dist/robots.txt').read_text(),'training bot blocked')
 ck('https://example.invalid/sitemap.xml' in (q/'dist/robots.txt').read_text(),'production sitemap reference')
 ck((q/'dist/sitemap.xml').read_text().count('<loc>')==5,'production sitemap pages')
 ck('Private Vorschau' not in t,'preview banner removed')
 ck('noindex,nofollow' in (q/'preview.html').read_text(),'production still emits private portable preview')
 ck('https://example.invalid/kosten-energieberatung-trier.html' in (q/'dist/sitemap.xml').read_text(),'cost guide listed')
 ck('href="impressum.html">Impressum (Entwurf)' not in t,'production footer')
 (q/'assets/unapproved.png').write_bytes(b'not a real image')
 ck(subprocess.run([sys.executable,str(q/'scripts/build.py'),'--production'],capture_output=True).returncode!=0,'unregistered image blocks production')
print(f'PASS: {checks} checks')
