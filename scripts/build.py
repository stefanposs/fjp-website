from pathlib import Path
import argparse, json, shutil, html, base64, re, hashlib
from urllib.parse import quote, urlsplit
ROOT=Path(__file__).resolve().parents[1]; data=json.loads((ROOT/'content/site.json').read_text()); d=data
parser=argparse.ArgumentParser();parser.add_argument('--production',action='store_true');parser.add_argument('--review',action='store_true');parser.add_argument('--output',default='dist');args=parser.parse_args()
production=args.production
review=args.review
booking=d.get('bookings',{})
booking_url=booking.get('url','')
if booking_url:
 u=urlsplit(booking_url)
 if u.scheme!='https' or u.netloc not in {'outlook.office.com','outlook.office365.com','bookings.cloud.microsoft','outlook.cloud.microsoft'} or not u.path or u.path=='/':
  raise SystemExit('Ungültiger Microsoft-Bookings-Link.')
 if production and (not booking.get('legal_approved') or not booking.get('public_link_verified') or 'id="terminbuchung"' not in (ROOT/'content/legal/datenschutz.html').read_text() or 'Microsoft Bookings' not in (ROOT/'content/legal/datenschutz.html').read_text()):
  raise SystemExit('VERÖFFENTLICHUNG GESPERRT: Bookings-Link und Datenschutz müssen geprüft und freigegeben sein.')
if production and review: raise SystemExit("Choose production or review")
if production and not all(d[k] for k in ('verified_for_publication','hosting_approved','legal_approved','content_approved','image_rights_approved')):
 raise SystemExit('VERÖFFENTLICHUNG GESPERRT: Kontaktdaten, Rechtsseiten, Hosting, Bildrechte und Inhalte müssen geprüft und freigegeben werden.')
if production:
 registry=json.loads((ROOT/'content/image-rights.json').read_text())
 actual={'assets/'+p.name for p in (ROOT/'assets').iterdir() if p.suffix.lower() in ('.png','.jpg','.jpeg','.gif','.webp','.svg','.avif')}
 registered={x['file'] for x in registry['assets']}
 if not registry['public_release_approved'] or not all(x['release_approved'] for x in registry['assets']) or actual!=registered:
  raise SystemExit('VERÖFFENTLICHUNG GESPERRT: Bildrechte nicht vollumfänglich freigegeben.')
 for n in ('impressum','datenschutz'):
  f=ROOT/'content'/'legal'/(n+'.html')
  if not f.is_file() or len(f.read_text().strip())<150 or re.search(r'\b(Entwurf|TODO|Platzhalter|vorläufig)\b',f.read_text(),re.I):
   raise SystemExit('VERÖFFENTLICHUNG GESPERRT: Freigegebene Rechtstexte fehlen: '+n)
out=ROOT/args.output;out.mkdir(exist_ok=True);shutil.copytree(ROOT/'assets',out/'assets',dirs_exist_ok=True)
E=html.escape
icons={'home':'<path d="M3 11 12 3l9 8v10H3V11Z"/><path d="M9 21v-7h6v7"/>','route':'<circle cx="5" cy="5" r="2"/><circle cx="19" cy="19" r="2"/><path d="M7 5h8c4 0 4 6 0 6H9c-4 0-4 6 0 6h8"/>','document':'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h4"/>'}
def icon(n):return f'<svg viewBox="0 0 24 24" aria-hidden="true">{icons[n]}</svg>'
def a(h,t,cls=''):return f'<a href="{E(h)}" class="{cls}">{E(t)}</a>'
base=d['domain'].rstrip('/')
business_id=base+'/#beratung'
card_enabled=d.get('contact_card',{}).get('enabled',False)
card_url=base+'/visitenkarte/'
if card_enabled:
 card_config=d['contact_card']; qr=ROOT/'assets/vcard-qr.png'
 if card_config.get('qr_url')!=card_url or hashlib.sha256(qr.read_bytes()).hexdigest()!=card_config.get('qr_sha256'):
  raise SystemExit('Visitenkarten-QR passt nicht zur konfigurierten Domain oder Prüfsumme. Bitte neu erzeugen und dekodieren.')
def card_link(prefix=''):
 return f'<a href="{prefix}visitenkarte/">Digitale Visitenkarte</a>' if card_enabled else ''
def vescape(text):
 return str(text).replace('\\','\\\\').replace('\r\n','\n').replace('\r','\n').replace('\n','\\n').replace(';','\\;').replace(',','\\,')
def fold(line):
 parts=[];part=''
 for c in line:
  if len((part+c).encode('utf-8'))>75:
   parts.append(part);part=' '+c
  else:part+=c
 parts.append(part)
 return '\r\n'.join(parts)
def vcard():
 fields=['BEGIN:VCARD','VERSION:3.0','N:Poß;Franz-Josef;;;','FN:'+vescape(d['name']),'ORG:'+vescape(d['brand']+' Franz-Josef Poß'),'TITLE:Gebäudeenergieberater','TEL;TYPE=WORK,VOICE:'+d['phone_uri'],'EMAIL;TYPE=INTERNET,WORK:'+d['email'],'ADR;TYPE=WORK:;;'+vescape(d['address'])+';'+vescape(d['location'])+';Rheinland-Pfalz;'+vescape(d['postcode'])+';Deutschland','URL:'+base+'/', 'NOTE:'+vescape('Gebäudeenergieberatung, Sanierungsplanung und Fördermittelberatung in Trier, Bitburg und Umgebung.'),'END:VCARD']
 return ('\r\n'.join(fold(x) for x in fields)+'\r\n').encode('utf-8')
def mail_href(topic='Gebäudeenergieberatung'):
 subject='Anfrage '+topic
 body='Guten Tag Herr Poß,\n\nich möchte eine Beratung zu folgendem Vorhaben anfragen.\nOrt / PLZ: \nGebäudeart / Baujahr (falls bekannt): \nMein Anliegen: \nRückrufnummer (freiwillig): \n\nMit freundlichen Grüßen'
 return 'mailto:'+d['email']+'?subject='+quote(subject)+'&body='+quote(body)
def booking_btn(cls='primary',label='Rückruf vereinbaren'):
 if not booking_url:return ''
 return f'<a class="btn {cls} booking-link" href="{E(booking_url)}" rel="noopener noreferrer" referrerpolicy="no-referrer">{E(label)}</a>'
def booking_hint(prefix=''):
 if not booking_url:return ''
 anchor='#terminbuchung' if (production or review) and 'id="terminbuchung"' in (ROOT/'content/legal/datenschutz.html').read_text() else ''
 return '<p class="booking-hint">Ich rufe Sie zum gewählten Termin an. Wählen Sie „Rückruf per Telefon“ oder „Videogespräch per Teams“ in Microsoft Bookings. <a href="'+prefix+'datenschutz.html'+anchor+'">Datenschutz</a></p>'
def vcard_booking():
 return '<div class="vcard-booking">'+booking_btn('secondary')+booking_hint('../')+'</div>' if booking_url else ''
def direct_actions(topic='Gebäudeenergieberatung'):
 if booking_url:
  return f'<div class="actions direct-actions booking-actions">{booking_btn()}<a class="btn secondary" href="tel:{d["phone_uri"]}"><span>Anrufen · {d["phone"]}</span></a><a class="btn secondary" href="{E(mail_href(topic))}"><span>E-Mail vorbereiten</span></a></div>{booking_hint()}'
 return f'<div class="actions direct-actions"><a class="btn primary" href="tel:{d["phone_uri"]}"><span>Anrufen · {d["phone"]}</span></a><a class="btn secondary" href="{E(mail_href(topic))}"><span>E-Mail vorbereiten</span></a></div><p class="contact-hint">E-Mail öffnet einen Entwurf in Ihrem Mailprogramm.</p>'
def mobile_contact(topic):
 if booking_url:
  return f'<nav class="mobile-contact" aria-label="Direkter Kontakt">{booking_btn(label="Rückruf buchen")}<a class="btn secondary" href="tel:{d["phone_uri"]}" aria-label="Anrufen: {d["phone"]}">Anrufen</a></nav>'
 return f'<nav class="mobile-contact" aria-label="Direkter Kontakt"><a class="btn primary" href="tel:{d["phone_uri"]}" aria-label="Anrufen: {d["phone"]}">Anrufen</a><a class="btn secondary" href="{E(mail_href(topic))}">E-Mail vorbereiten</a></nav>'
def prep_section(service):
 return '<section class="prepare-box"><h2>So bereiten Sie Ihre Anfrage vor</h2><ul>'+''.join('<li>'+E(x)+'</li>' for x in service['prepare'])+'</ul><p>Sie müssen noch nicht alles wissen. Wir klären den Umfang und das Honorar vor dem Auftrag.</p></section>'
seo={'@id':business_id,'logo':base+'/assets/brand-mark.svg','image':base+'/assets/portrait-fjp.webp','@context':'https://schema.org','@type':['LocalBusiness','ProfessionalService'],'name':d['name']+' – '+d['brand'],'url':d['domain'],'description':'Gebäudeenergieberatung für Wohngebäude in Trier, Bitburg und dem Bitburger Land.','address':{'@type':'PostalAddress','streetAddress':d['address'],'postalCode':d['postcode'],'addressLocality':d['location'],'addressRegion':'Rheinland-Pfalz','addressCountry':'DE'},'areaServed':d['service_areas'],'telephone':d['phone_uri'],'email':d['email']}

def header(prefix=''):
 return f'''<a class="skip" href="#main">Zum Inhalt springen</a><div class="preview">Private Vorschau · noch nicht veröffentlichte Website</div><header class="header"><div class="container"><a class="brand" href="{prefix}index.html" aria-label="Startseite"><img src="{prefix}assets/brand-mark.svg" width="50" height="50" alt=""><span><strong>{d['name']}</strong><small>{d['brand']}</small></span></a><button class="menu" id="menu-toggle" aria-expanded="false" aria-controls="main-nav">Menü</button><nav class="nav" id="main-nav" aria-label="Hauptnavigation"><a href="{prefix}index.html#check">Sanierungscheck</a><a href="{prefix}index.html#leistungen">Leistungen</a><a href="{prefix}index.html#ablauf">Ablauf</a><a href="{prefix}index.html#region">Über mich</a><a href="{prefix}index.html#fragen">FAQ</a><a href="{prefix}index.html#kontakt" class="btn primary" style="color:white">Kontakt aufnehmen</a></nav></div></header>'''
def footer(prefix=''):
 return f'''<footer class="footer"><div class="container"><div><strong>{d['name']} · {d['brand']}</strong><p>{d['postcode']} {d['location']} · Trier, Bitburg und Umgebung</p><p>Vorschau · Angaben und Rechtstexte vor Veröffentlichung prüfen.</p></div><nav aria-label="Rechtliches"><a href="{prefix}impressum.html">Impressum (Entwurf)</a><a href="{prefix}datenschutz.html">Datenschutz (Entwurf)</a><a href="{prefix}bildnachweise.html">Bildnachweise</a>{card_link(prefix)}</nav></div></footer>'''
def page(title,desc,body,prefix='',slug='index.html',home=False):
 canonical_url=base+'/'+('' if slug=='index.html' else slug)
 canonical=('<link rel="canonical" href="'+E(canonical_url)+'">') if production else ""
 og_url=('<meta property="og:url" content="'+E(canonical_url)+'">') if production else ""
 robots="index,follow" if production else "noindex,nofollow"
 entities=seo if home else None
 if not home:
  service=next((x for x in d['services'] if slug==x['slug']+'.html'),None)
  if service: entities={'@context':'https://schema.org','@type':'Service','url':canonical_url,'name':service['title'],'description':service['short'],'provider':{'@id':business_id,'@type':'ProfessionalService','name':d['name']+' – '+d['brand'],'url':d['domain']},'areaServed':d['service_areas']}
 if not home and any(slug==g['slug']+'.html' for g in d['guides']):
  g=next(g for g in d['guides'] if slug==g['slug']+'.html')
  entities={'@context':'https://schema.org','@type':'WebPage','name':g['title'],'description':g['description'],'url':base+'/'+slug,'publisher':{'@id':business_id,'name':d['name']+' – '+d['brand']}}
 schema_tag=('<script type="application/ld+json">'+json.dumps(entities,ensure_ascii=False).replace('</','<\\/')+'</script>') if entities else '' 
 og_image=('<meta property="og:image" content="'+base+'/assets/portrait-fjp.webp"><meta property="og:image:alt" content="Porträt von Franz-Josef Poß">') if production else ""
 topic=d['brand'] if home else (service['title'] if service else (d['brand'] if entities else None))
 contact_bar=mobile_contact(topic) if topic else ''
 body_class=' class="has-mobile-contact"' if topic else ''
 hdr=header(prefix)
 ftr=footer(prefix)
 if production:
  hdr=re.sub(r'<div class="preview">.*?</div>','',hdr)
  ftr=ftr.replace('<p>Vorschau · Angaben und Rechtstexte vor Veröffentlichung prüfen.</p>','').replace(' (Entwurf)','')

 return f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="{robots}">{canonical}{schema_tag}<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:locale" content="de_DE">{og_url}{og_image}<meta name="theme-color" content="#087c5b"><link rel="icon" href="{prefix}assets/brand-mark.svg"><link rel="stylesheet" href="{prefix}assets/style.css"></head><body{body_class}>{hdr}<main id="main">{body}</main>{ftr}{contact_bar}<script src="{prefix}assets/main.js" defer></script></body></html>'''
def details(items):return ''.join(f'<details><summary>{E(x["q"])}</summary><p>{E(x["a"])}</p></details>' for x in items)
def sources(xs):
 return '<aside class="sources-note"><h3>Weiterführende Fachinformationen</h3><p>Quellenstand: 29.12.2026. Förderbedingungen können sich ändern.</p><ul>'+''.join('<li><a href="'+E(x['url'])+'">'+E(x['title'])+'</a></li>' for x in xs)+'</ul></aside>'
def expert_detail(s):
 return '<div class="answer-box"><h2>'+E(s['decision'])+'</h2><p>'+E(s['decision_answer'])+'</p></div><div class="example-grid">'+''.join('<article><h3>'+E(x['title'])+'</h3><p>'+E(x['text'])+'</p></article>' for x in s['cases'])+'</div><div class="answer-box result-box"><h2>Was Sie als Ergebnis erwarten können</h2><p>'+E(s['result'])+'</p><a href="#kontakt">Beratungsumfang klären ↗</a></div>'+sources(s['sources'])+'<a class="backlink" href="kosten-energieberatung-trier.html">Honorar und Angebote verstehen ↗</a>'
def guide_body(g):
 return '<section class="detail-hero"><div class="container"><div class="breadcrumb"><a href="index.html">Startseite</a> / Ratgeber</div><span class="eyebrow">Entscheidungshilfe</span><h1>'+E(g['title'])+'</h1><p>'+E(g['intro'])+'</p>'+direct_actions()+'</div></section><section class="section"><div class="container legal">'+''.join('<section class="guide-block"><h2>'+E(x['title'])+'</h2><ul class="detail-list">'+''.join('<li>'+E(y)+'</li>' for y in x['points'])+'</ul></section>' for x in g['sections'])+'<div class="answer-box"><h2>Was kostet Ihr Vorhaben?</h2><p>'+E(g['answer'])+'</p><a href="#kontakt">Vorhaben besprechen ↗</a></div>'+sources(g['sources'])+'<a class="backlink" href="energieberatung-trier.html">Mehr zur Gebäudeenergieberatung ↗</a></div></section>'
def hero_actions():
 if not booking_url:
  return f'<div class="actions"><a class="btn primary hero-phone" href="tel:{d["phone_uri"]}"><span>Anrufen · {d["phone"]}</span></a><a class="btn secondary" href="{E(mail_href())}"><span>E-Mail vorbereiten</span></a></div>'
 return f'<div class="actions booking-actions">{booking_btn()}<a class="btn secondary" href="tel:{d["phone_uri"]}"><span>Anrufen · {d["phone"]}</span></a><a class="btn secondary" href="{E(mail_href())}"><span>E-Mail vorbereiten</span></a></div>{booking_hint()}'
def contact(prefix='',topic='Gebäudeenergieberatung'):
 first_action=booking_btn('light') if booking_url else ''
 call_class='secondary' if booking_url else 'light'
 booking_note=booking_hint()
 return f'''<section class="contact" id="kontakt"><div class="container split"><div><span class="eyebrow" style="color:#a7e7c6">Ihr nächster Schritt</span><h2>Besprechen wir Ihr Vorhaben persönlich.</h2><p>Für eine erste Anfrage genügen Ort, Gebäudeart und Ihr Anliegen. Wir klären gemeinsam, welche Leistung sinnvoll ist und welches Honorar dazugehört.</p><div class="actions">{first_action}<a class="btn {call_class}" href="tel:{d['phone_uri']}">Jetzt anrufen</a><a class="btn secondary" href="{E(mail_href(topic))}">E-Mail schreiben</a></div>{booking_note}</div><div class="contact-card"><strong>{d['name']}</strong><p>Gebäudeenergieberatung</p><p>{d['address']} · {d['postcode']} {d['location']}</p><p><a href="tel:{d['phone_uri']}">{d['phone']}</a></p><p><a href="mailto:{d['email']}">{d['email']}</a></p><p class="note">E-Mail öffnet einen Entwurf. Erst Sie senden die Nachricht.</p>{card_link(prefix)}</div></div></section>'''
cards=''.join(f'<article class="card" id="{x["id"]}"><div class="icon">{icon(x["icon"])}</div><h3>{E(x["title"])}</h3><p>{E(x["short"])}</p><a href="{x["slug"]}.html">Mehr erfahren <span aria-hidden="true">↗</span></a></article>' for x in d['services'])
body=f'''<section class="hero"><div class="container hero-grid"><div class="hero-intro"><span class="eyebrow"><span class="sun-dot"></span> Gebäudeenergieberatung<span class="hero-region"> · Trier, Bitburg und Umgebung</span></span><h1>Energieberatung in Trier und Bitburg.<em>Sanieren mit Plan.</em></h1><p class="lead">Heizkosten senken, sanieren oder Förderung klären? Ich helfe Ihnen beim nächsten Schritt.</p></div><figure class="hero-photo portrait-hero"><div class="portrait-frame"><img src="assets/portrait-fjp.webp" width="1920" height="1080" decoding="async" fetchpriority="high" alt="Porträt von Franz-Josef Poß, Gebäudeenergieberater"></div><figcaption class="portrait-caption"><span class="caption-mark" aria-hidden="true"></span><div><strong>Franz-Josef Poß</strong><small>Ihr persönlicher Ansprechpartner in Trier</small></div><a href="#region" class="portrait-link" aria-label="Mehr über Franz-Josef Poß">Über mich ↗</a></figcaption></figure><div class="hero-engagement">{hero_actions()}<p class="hero-secondary"><a href="#check">Noch unsicher? Sanierungscheck starten ↗</a></p><div class="hero-trust"><span><b class="check">✓</b> Persönliche Beratung</span><span><b class="check">✓</b> Honorar vor Auftrag klären</span></div></div></div></section>
<div class="trustbar"><div class="container"><div class="fact">{icon('home')}<span><strong>Wohlfühlen</strong> statt frieren</span></div><div class="fact">{icon('route')}<span><strong>Klarheit</strong> vor der Investition</span></div><div class="fact">{icon('document')}<span><strong>Förderung</strong> im Blick</span></div></div></div>
<section class="section needs" id="bedarf"><div class="container"><div class="section-title"><span class="eyebrow">Kommt Ihnen das bekannt vor?</span><h2>Jedes Haus hat seine Geschichte.<br>Was ist Ihre?</h2><p>Wählen Sie, was Sie gerade beschäftigt. Ich zeige Ihnen, welcher nächste Schritt sinnvoll sein kann.</p></div><div class="needs-grid"><a class="need" href="energieberatung-trier.html"><span class="need-number">01</span><h3>„Meine Heizkosten sind zu hoch.“</h3><p>Finden Sie heraus, wo Ihr Haus Energie verliert und welche Maßnahmen helfen können.</p><span class="need-link">Energieverluste verstehen <b>↗</b></span></a><a class="need" href="sanierungsplanung.html"><span class="need-number">02</span><h3>„Ich will sanieren. Aber womit anfangen?“</h3><p>Mit einem abgestimmten Fahrplan vermeiden Sie Entscheidungen, die Sie später bereuen.</p><span class="need-link">Sanierung planen <b>↗</b></span></a><a class="need" href="foerdermittelberatung.html"><span class="need-number">03</span><h3>„Welche Förderung kann ich bekommen?“</h3><p>Verschaffen Sie sich Klarheit über Fördermöglichkeiten, bevor Sie investieren.</p><span class="need-link">Förderung klären <b>↗</b></span></a></div></div></section>
<section class="section check-section" id="check"><div class="container check-layout"><div class="check-intro"><span class="eyebrow">Der erste Schritt</span><h2>Was hat Ihr Haus nötig?</h2><p>In zwei kurzen Fragen finden Sie heraus, welche Art von Beratung zu Ihrem Vorhaben passt. Keine Registrierung. Keine Schätzung ins Blaue hinein.</p><p class="check-fine">Ihre Auswahl bleibt in Ihrem Browser, bis Sie selbst eine E-Mail versenden. Der Check ersetzt keine fachliche Beurteilung.</p></div><div class="decision-card" id="decision-card" data-email="{d['email']}"><div class="check-top"><span>Ihr Sanierungscheck</span><span id="check-count">01 / 02</span></div><div class="check-progress" aria-hidden="true"><div id="check-progress-bar"></div></div><div id="check-step-1"><h3>Worum geht es bei Ihnen?</h3><div class="choices" role="group" aria-label="Anliegen"><button type="button" data-goal="kosten">Heizkosten oder Wohnkomfort verbessern <span>→</span></button><button type="button" data-goal="planung">Eine Sanierung oder neue Heizung planen <span>→</span></button><button type="button" data-goal="förderung">Fördermöglichkeiten verstehen <span>→</span></button></div></div><div id="check-step-2" hidden><h3>Um welches Gebäude geht es?</h3><div class="choices" role="group" aria-label="Gebäude"><button type="button" data-building="Einfamilienhaus">Einfamilienhaus <span>→</span></button><button type="button" data-building="Zwei- oder Mehrfamilienhaus">Zwei- oder Mehrfamilienhaus <span>→</span></button><button type="button" data-building="Anderes oder noch offen">Anderes / noch offen <span>→</span></button></div><button class="text-button" type="button" id="check-back">← Zurück</button></div><div id="check-result" hidden aria-live="polite"><p class="result-label">Ihr nächster Schritt</p><h3 id="check-result-title"></h3><p id="check-result-body"></p><div class="result-actions"><a class="btn primary" id="check-mail" href="mailto:{d['email']}">Anfrage per E-Mail vorbereiten ↗</a><a id="check-read" href="energieberatung-trier.html">Details zur Beratung</a></div><button class="text-button" id="check-reset" type="button">Neu starten</button></div><noscript><p>Bitte wählen Sie <a href="#leistungen">eine Leistung</a> oder <a href="#kontakt">nehmen Sie Kontakt auf</a>.</p></noscript></div></div></section>
<section class="section lead-in" id="leistungen"><div class="container"><div class="section-title"><span class="eyebrow">Leistungen</span><h2>Was Sie vor einer Sanierung wissen sollten.</h2><p class="intro">Von der Bestandsaufnahme bis zur Sanierungsstrategie: Ich helfe Ihnen, Ihr Haus energetisch zu verstehen und die nächsten Schritte bewusst zu wählen.</p></div><div class="services">{cards}</div></div></section>
<section class="section deliverables"><div class="container"><div class="section-title"><span class="eyebrow">Ihr Ergebnis</span><h2>Damit Sie wissen, worüber Sie entscheiden.</h2></div><div class="services outcome-grid"><article><h3>Verstehen</h3><p>Wo entsteht der Energiebedarf Ihres Hauses? Welche Fragen sind für die Sanierung entscheidend?</p></article><article><h3>Vergleichen</h3><p>Welche Maßnahmen passen zusammen und was spricht wirtschaftlich für die jeweilige Variante?</p></article><article><h3>Planen</h3><p>Was ist jetzt sinnvoll und was kann später folgen? Welche Förderbedingungen sind vorab zu klären?</p></article></div></div></section><section class="section alt" id="ablauf"><div class="container split"><div><span class="eyebrow">So funktioniert es</span><h2>Von der ersten Frage zum Sanierungsfahrplan.</h2><div class="stack"><div class="step"><span class="stepnum">1</span><div><h3>Vorhaben kennenlernen</h3><p>Wir besprechen Ihr Gebäude, Ihre Wünsche und die Ausgangslage.</p></div></div><div class="step"><span class="stepnum">2</span><div><h3>Bestand aufnehmen</h3><p>Energetische Werte und vorhandene Unterlagen bilden die Basis.</p></div></div><div class="step"><span class="stepnum">3</span><div><h3>Maßnahmen vergleichen</h3><p>Varianten, Kosten und mögliche Fördermittel werden betrachtet.</p></div></div><div class="step"><span class="stepnum">4</span><div><h3>Plan für Ihre Sanierung</h3><p>Die Maßnahmen werden auf Ihre Situation und ihren sinnvollen Ablauf abgestimmt.</p></div></div></div></div><aside class="feature-panel"><span class="eyebrow">Mein Ansatz</span><h2>Ein Haus ist ein Gesamtsystem.</h2><p>Eine energetische Sanierung sollte zum Gebäude und zu seinen Bewohnern passen. Einzelmaßnahmen werden deswegen nicht isoliert betrachtet.</p><ul><li>Gebäudehülle und Heizung zusammendenken</li><li>Kosten und Nutzen nachvollziehbar machen</li><li>Schrittweise Sanierung sinnvoll vorbereiten</li></ul><a class="btn light" href="#kontakt">Gemeinsam planen</a></aside></div></section>
<section class="section personal" id="region"><div class="container personal-layout"><figure class="region-photo regional-context"><img src="assets/house.webp" width="1317" height="1100" loading="lazy" alt="Historische Wohnhausfassade in Trier"><figcaption class="photo-credit">Wohnhaus in Trier · regionales Beispielmotiv, kein Referenzprojekt · <a href="bildnachweise.html">Bildnachweis</a></figcaption></figure><div><span class="eyebrow">Ihr Ansprechpartner</span><h2>Von Mensch zu Mensch.<br>Hier in Trier.</h2><p>Ich bin Franz-Josef Poß, Gebäudeenergieberater in Trier. Ich berate Sie in Trier, Bitburg und Umgebung. Mein Ansatz: Ihr Haus, Ihre Lebenssituation und Ihr Budget zusammendenken.</p><p>Sie erhalten eine nachvollziehbare Grundlage, mit der Sie Ihre Investition selbst entscheiden können. Ob die Beratung zu Ihrem Vorhaben passt, besprechen wir persönlich.</p><span class="tag">Trier</span><span class="tag">Trier-Saarburg</span><span class="tag">Bitburg</span><span class="tag">Bitburger Land</span><p class="note">{d['address']} · {d['postcode']} {d['location']}</p><a class="btn primary" href="#kontakt">Persönlich Kontakt aufnehmen ↗</a></div></div></section>
<section class="section guide-preview"><div class="container"><span class="eyebrow">Gut vorbereitet</span><h2>Was kostet eine Energieberatung?</h2><p>Worauf es beim Honorar ankommt und wie Sie Angebote sinnvoll vergleichen.</p><a class="btn secondary" href="kosten-energieberatung-trier.html">Zum Ratgeber ↗</a></div></section><section class="section alt" id="fragen"><div class="container faq"><span class="eyebrow">Häufige Fragen</span><h2>Gut informiert starten.</h2>{details(d['faq'])}</div></section>{contact()}'''
(out/'index.html').write_text(page("Energieberater Trier & Bitburg | Franz-Josef Poß","Gebäudeenergieberatung in Trier, Bitburg und Umgebung: Bestandsaufnahme, Sanierungsplanung und Fördermittelberatung.",body,home=True))
for s in d['services']:
 b=f'''<section class="detail-hero"><div class="container"><div class="breadcrumb"><a href="index.html">Startseite</a> / Leistungen</div><span class="eyebrow">Trier, Bitburg und Umgebung</span><h1>{E('Energieberatung' if s['id']=='energieberatung' else s['title'])} in Trier und Bitburg</h1><p>{E(s['text'])}</p>{direct_actions(s['title'])}</div></section><section class="section service-details"><div class="container split"><div><span class="eyebrow">Ihre Beratung</span><h2>Was wir gemeinsam betrachten.</h2><ul class="detail-list">{''.join('<li>'+E(t)+'</li>' for t in s['points'])}</ul><a class="backlink" href="index.html#leistungen">Alle Leistungen</a></div><div class="faq"><h3>Was Sie wissen sollten</h3>{details([{'q':s['question'],'a':s['answer']}])}</div></div></section><section class="section expert-section"><div class="container legal">{expert_detail(s)}{prep_section(s)}</div></section>{contact(topic=s['title'])}'''
 (out/(s['slug']+'.html')).write_text(page(f"{s['title']} Trier & Bitburg | Franz-Josef Poß",s['short']+" Für Wohngebäude in Trier, Bitburg und dem Bitburger Land.",b,slug=s["slug"]+".html"))
for g in d['guides']:
 (out/(g['slug']+'.html')).write_text(page(g['title']+' | Franz-Josef Poß',g['description'],guide_body(g)+contact(topic=d['brand']),slug=g['slug']+'.html'))
imprint='''<section class="section"><div class="container legal"><h1>Impressum</h1><p class="warning">Nicht veröffentlicht. Freigegebene gesetzliche Pflichtangaben werden vor Livegang ergänzt.</p><a href="index.html">Zurück zur Startseite</a></div></section>'''
privacy='''<section class="section"><div class="container legal"><h1>Datenschutz</h1><p class="warning">Nicht veröffentlicht. Die passende Datenschutzerklärung wird nach Prüfung des tatsächlichen Hostings ergänzt.</p><a href="index.html">Zurück zur Startseite</a></div></section>'''
credit='''<section class="section"><div class="container legal"><h1>Bildnachweise</h1><h2>Unternehmenslogo</h2><p>Eigenständiger Vektorentwurf auf Basis der bestehenden Bildidee Gebäude und Natur. Die Freigabe der neuen Wort-Bild-Marke durch den Rechteinhaber ist Voraussetzung für die Veröffentlichung.</p><h2>QR-Code der Visitenkarte</h2><p>Eigene technische Grafik, die ausschließlich auf die öffentliche digitale Visitenkarte verweist.</p><h2>Porträt</h2><p>Eigene Aufnahme, für die Website als WebP komprimiert. Einwilligung zur Veröffentlichung wurde bestätigt. Keine allgemeine Nutzungslizenz für Dritte.</p><h2>Regionales Beispielmotiv: Wohnhaus in Trier</h2><p>Helge Klaus Rieder, „Trier Lindenstrasse 33 H1a.jpg“, 2018. <a href="https://commons.wikimedia.org/wiki/File:Trier_Lindenstrasse_33_H1a.jpg">Original</a> · <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Verkleinert und als WebP bereitgestellt. Kein Kundenprojekt und keine Empfehlung durch die Eigentümer. Weitere Bildrechte bleiben vorbehalten.</p><a href="index.html">Zurück zur Startseite</a></div></section>'''
if production:
 credit=credit.replace('Die Freigabe der neuen Wort-Bild-Marke durch den Rechteinhaber ist Voraussetzung für die Veröffentlichung.','Die Freigabe der Wort-Bild-Marke durch den Rechteinhaber liegt vor. Keine allgemeine Nutzungslizenz für Dritte.')
for name,title,b in [('impressum','Impressum',imprint),('datenschutz','Datenschutz',privacy),('bildnachweise','Bildnachweise',credit)]:
 if (production or review) and name in ('impressum','datenschutz'): b='<section class="section"><div class="container legal">'+(ROOT/'content'/'legal'/(name+'.html')).read_text()+'</div></section>'
 (out/(name+'.html')).write_text(page(title+" | Franz-Josef Poß",title+" der Website.",b,slug=name+'.html'))
if card_enabled:
 card_dir=out/'visitenkarte';card_dir.mkdir(exist_ok=True)
 card_body=f'''<section class="section contact-card-page"><div class="container"><div class="breadcrumb"><a href="../index.html">Startseite</a> / Digitale Visitenkarte</div><article class="vcard"><div class="vcard-profile"><img class="vcard-portrait" src="../assets/portrait-fjp.webp" alt="Franz-Josef Poß, Gebäudeenergieberater" width="360" height="360"><div><span class="eyebrow">Digitale Visitenkarte</span><h1>{E(d['name'])}</h1><p class="vcard-title">{E(d['brand'])} · Trier &amp; Bitburg</p></div></div><div class="vcard-details"><p>Gebäudeenergieberatung, Sanierungsplanung und Fördermittelberatung.</p><a class="btn primary vcard-download" href="franz-josef-poss.vcf" download="Franz-Josef-Poss.vcf">Kontakt speichern</a><p class="vcard-help">Laden Sie die Kontaktdatei herunter und öffnen Sie sie in Ihrer Kontakte-App.</p><div class="vcard-actions"><a class="btn secondary" href="tel:{d['phone_uri']}">Anrufen</a><a class="btn secondary" href="mailto:{d['email']}">E-Mail schreiben</a></div>{vcard_booking()}<div class="vcard-actions vcard-review"><a class="btn secondary" href="https://search.google.com/local/writereview?placeid=ChIJ5Y5eu_BjlUcR_KBwKNtz4uU" rel="noopener noreferrer" referrerpolicy="no-referrer">Google-Bewertung abgeben <span aria-hidden="true">↗</span></a></div><dl><dt>Telefon</dt><dd><a href="tel:{d['phone_uri']}">{E(d['phone'])}</a></dd><dt>E-Mail</dt><dd><a href="mailto:{d['email']}">{E(d['email'])}</a></dd><dt>Anschrift</dt><dd>{E(d['address'])}<br>{E(d['postcode'])} {E(d['location'])}, Deutschland</dd><dt>Website</dt><dd><a href="{E(base+'/')}">{E(base.replace('https://',''))}</a></dd></dl></div><aside class="vcard-share"><h2>Kontakt weitergeben</h2><p>Scannen Sie den QR-Code mit der Kamera Ihres Smartphones. Er führt zu dieser Visitenkarte.</p><img class="vcard-qr" src="../assets/vcard-qr.png" width="390" height="390" alt="QR-Code zur digitalen Visitenkarte"><a class="vcard-url" href="{E(card_url)}">{E(card_url.replace('https://',''))}</a><div class="vcard-actions"><a class="btn secondary" href="../assets/vcard-qr.png" download="Franz-Josef-Poss-QR.png">QR-Code herunterladen</a><button type="button" class="btn secondary" id="vcard-share" data-url="{E(card_url)}" hidden>Link teilen</button><button type="button" class="btn secondary" id="vcard-print" hidden>Visitenkarte drucken</button></div><p id="vcard-status" role="status" aria-live="polite"></p></aside></article></div></section>'''
 (card_dir/'index.html').write_text(page('Digitale Visitenkarte | Franz-Josef Poß','Kontaktinformationen und QR-Code für Franz-Josef Poß, Gebäudeenergieberatung in Trier und Bitburg.',card_body,prefix='../',slug='visitenkarte/'))
 (card_dir/'franz-josef-poss.vcf').write_bytes(vcard())
if production:
 paths=['']+[x['slug']+'.html' for x in d['services']+d['guides']]+(['visitenkarte/'] if card_enabled else [])
 (out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+E(d['domain'].rstrip('/')+'/'+p)+'</loc></url>' for p in paths)+'</urlset>')
 (out/'robots.txt').write_text('User-agent: OAI-SearchBot\nAllow: /\n\nUser-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nAllow: /\nSitemap: '+d['domain'].rstrip('/')+'/sitemap.xml\n')
else:
 (out/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
 (out/'sitemap.xml').unlink(missing_ok=True)
(out/'.nojekyll').touch()
(ROOT/'content'/'structured-data.review.json').write_text(json.dumps(seo,ensure_ascii=False,indent=2)+'\n')
# Portable HTML preview with all images, CSS and JS built-in. Detail views are embedded as anchor sections.
single=(out/'index.html').read_text()
inset=''.join('<section class="section alt" id="detail-'+x['id']+'"><div class="container legal"><span class="eyebrow">Leistung im Detail</span><h2>'+E(x['title'])+'</h2><p>'+E(x['text'])+'</p><ul class="detail-list">'+''.join('<li>'+E(z)+'</li>' for z in x['points'])+'</ul>'+details([{'q':x['question'],'a':x['answer']}])+expert_detail(x)+'<a href="#kontakt">Kontakt aufnehmen</a></div></section>' for x in d['services'])
single=single.replace('<section class="section guide-preview"><div class="container"><span class="eyebrow">Gut vorbereitet</span><h2>Was kostet eine Energieberatung?</h2><p>Worauf es beim Honorar ankommt und wie Sie Angebote sinnvoll vergleichen.</p><a class="btn secondary" href="kosten-energieberatung-trier.html">Zum Ratgeber ↗</a></div></section><section class="section alt" id="fragen">',inset+'<section class="section guide-preview"><div class="container"><span class="eyebrow">Gut vorbereitet</span><h2>Was kostet eine Energieberatung?</h2><p>Worauf es beim Honorar ankommt und wie Sie Angebote sinnvoll vergleichen.</p><a class="btn secondary" href="kosten-energieberatung-trier.html">Zum Ratgeber ↗</a></div></section><section class="section alt" id="fragen">')
for g in d['guides']:
 single=single.replace('</main>','<section id="guide-'+g['id']+'">'+guide_body(g).replace('<h1>','<h2>').replace('</h1>','</h2>')+'</section></main>')
 single=single.replace('href="'+g['slug']+'.html"','href="#guide-'+g['id']+'"')
for x in d['services']:single=single.replace('href="'+x['slug']+'.html"','href="#detail-'+x['id']+'"')
single=single.replace('content="index,follow"','content="noindex,nofollow"')
single=re.sub(r'<link rel="canonical"[^>]*>','',single)
single=re.sub(r'<script type="application/ld\+json">.*?</script>','',single)
single=re.sub(r'<meta property="og:(?:url|image|image:alt)"[^>]*>','',single)
for name,section in [('impressum',imprint),('datenschutz',privacy),('bildnachweise',credit)]:
 if review and name in ('impressum','datenschutz'): section='<section class="section"><div class="container legal">'+(ROOT/'content'/'legal'/(name+'.html')).read_text()+'</div></section>'
 single=single.replace('href="'+name+'.html"','href="#'+name+'"')
 single=single.replace('</main>','<details class="container faq" id="'+name+'"><summary>'+name.capitalize()+' (Vorschau)</summary>'+section.replace('<h1>','<h2>').replace('</h1>','</h2>')+'</details></main>')
single=single.replace('data-email="'+d['email']+'"','data-portable="true" data-email="'+d['email']+'"')
single=single.replace('href="datenschutz.html#terminbuchung"','href="#terminbuchung"' if review else 'href="#datenschutz"')
single=single.replace('href="visitenkarte/"','href="'+card_url+'"')
single=single.replace('href="index.html#','href="#').replace('href="index.html"','href="#main"')
single=single.replace('<link rel="stylesheet" href="assets/style.css">','<style>'+ (ROOT/'assets/style.css').read_text()+'</style>').replace('<script src="assets/main.js" defer></script>','<script>'+ (ROOT/'assets/main.js').read_text()+'</script>')
for nm,mime in (('brand-mark.svg','image/svg+xml'),('portrait-fjp.webp','image/webp'),('house.webp','image/webp')):
 single=single.replace('assets/'+nm,'data:'+mime+';base64,'+base64.b64encode((ROOT/'assets'/nm).read_bytes()).decode())
(ROOT/'preview.html').write_text(single)
print('Built',len(list(out.glob('*.html'))),'pages; mode', 'production' if production else 'noindex draft', '; portable preview', (ROOT/'preview.html').stat().st_size)
