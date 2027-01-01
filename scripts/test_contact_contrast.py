"""Static defensive checks for the reported contact button contrast."""
import re,json
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
css=(ROOT/'assets/style.css').read_text()
def lum(h):
    h=h.lstrip('#')
    if len(h)==3:h=''.join(x*2 for x in h)
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
    return sum(x*y for x,y in zip(c,(.2126,.7152,.0722)))
def ratio(a,b):
    h,l=sorted([lum(a),lum(b)],reverse=True)
    return (h+.05)/(l+.05)
normal=ratio('#fff','#173728')
hover=ratio('#173728','#e9f5ef')
border=ratio('#c5d8cb','#173728')
assert min(normal,hover)>=4.5 and border>=3
assert '.contact .btn.secondary,.contact .btn.secondary:visited{color:#fff;background:transparent;border-color:#c5d8cb}' in css
assert '.contact .btn.secondary:hover,.contact .btn.secondary:active{color:#173728;background:#e9f5ef;border-color:#e9f5ef}' in css
assert '.contact .btn:focus-visible{outline:3px solid #ebc88f;outline-offset:4px}' in css
class Contact(HTMLParser):
    def __init__(self):
        super().__init__();self.in_contact=False;self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='section' and 'contact' in a.get('class','').split(): self.in_contact=True
        if tag=='a' and self.in_contact and 'btn' in a.get('class','').split():self.links.append(a)
    def handle_endtag(self,tag):
        if tag=='section':self.in_contact=False
booking_url=json.loads((ROOT/'content/site.json').read_text()).get('bookings',{}).get('url','')
count=0
for p in [ROOT/'preview.html',*sorted((ROOT/'dist').glob('*.html'))]:
    t=p.read_text(); s=Contact();s.feed(t)
    if not s.links:continue
    assert any(a['href'].startswith('mailto:info@franz-josefposs.de?subject=') and 'secondary' in a['class'] for a in s.links),p
    assert any(a['href']=='tel:+4965859929912' and ('secondary' if booking_url else 'light') in a['class'] for a in s.links),p
    if booking_url:assert any(a['href']==booking_url and 'light' in a['class'] and 'booking-link' in a['class'] for a in s.links),p
    if p.name=='preview.html':assert '.contact .btn.secondary,.contact .btn.secondary:visited{color:#fff' in t
    else:assert (p.parent/'assets/style.css').read_text()==css
    count+=1
assert count>=5
print(f'PASS: {count} contact-bearing HTML files; text contrast {normal:.2f}:1 normal, {hover:.2f}:1 hover; border {border:.2f}:1')
