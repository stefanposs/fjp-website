const menu=document.querySelector('#menu-toggle');
const nav=document.querySelector('#main-nav');
if(menu&&nav){menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')==='true';menu.setAttribute('aria-expanded',String(!open));nav.classList.toggle('open',!open)});nav.addEventListener('click',e=>{if(e.target.closest('a')){menu.setAttribute('aria-expanded','false');nav.classList.remove('open')}});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.getAttribute('aria-expanded')==='true'){menu.setAttribute('aria-expanded','false');nav.classList.remove('open');menu.focus()}})}

const card=document.querySelector('#decision-card');
if(card){
  const get=id=>document.querySelector('#'+id);
  const configs={
    kosten:{name:'Gebäudeenergieberatung',title:'Beginnen Sie mit einer Bestandsaufnahme.',body:'Wenn Sie wissen möchten, warum Ihr Haus viel Energie verbraucht, sind Gebäudehülle, Heizung und bisheriger Verbrauch die ersten Gesprächspunkte. Bringen Sie vorhandene Verbrauchsdaten und Angaben zur Heizung mit.',page:'energieberatung-trier.html',anchor:'detail-energieberatung'},
    planung:{name:'Sanierungsplanung',title:'Klären Sie zuerst die sinnvolle Reihenfolge.',body:'Gerade wenn Heizung, Fenster oder Dämmung im Raum stehen, sollten die Maßnahmen zueinander passen. Hilfreich sind das Baujahr, bisherige Sanierungen und Ihre Wunschmaßnahmen.',page:'sanierungsplanung.html',anchor:'detail-sanierung'},
    'förderung':{name:'Fördermittelberatung',title:'Prüfen Sie die Förderung vor der Beauftragung.',body:'Förderung hängt vom Gebäude und der konkreten Maßnahme ab. Halten Sie vorhandene Angebote und die geplanten Arbeiten bereit. Verbindliche Förderentscheidungen trifft der Fördergeber.',page:'foerdermittelberatung.html',anchor:'detail-foerderung'}
  };
  let goal=null;
  function show(step){
    ['check-step-1','check-step-2','check-result'].forEach((id,index)=>get(id).hidden=(index+1!==step));
    get('check-progress-bar').style.width=step===1?'50%':'100%';
    get('check-count').textContent=step===1?'01 / 02':step===2?'02 / 02':'Fertig';
    let next=card.querySelector('[id="check-'+(step===3?'result':'step-'+step)+'"] h3');
    if(next){next.setAttribute('tabindex','-1');next.focus({preventScroll:true});}
  }
  card.addEventListener('click',e=>{
    const btn=e.target.closest('button');if(!btn)return;
    if(btn.dataset.goal&&configs[btn.dataset.goal]){goal=btn.dataset.goal;show(2);}
    else if(btn.dataset.building&&goal){
      const c=configs[goal];get('check-result-title').textContent=c.title;get('check-result-body').textContent=c.body;
      get('check-read').href=card.dataset.portable?'#'+c.anchor:c.page;
      const body='Guten Tag Herr Poß,\n\nich interessiere mich für eine '+c.name+'.\nGebäude: '+btn.dataset.building+'\nMein Ort / PLZ: \nWeitere Informationen: \n\nMit freundlichen Grüßen';
      get('check-mail').href='mailto:'+card.dataset.email+'?subject='+encodeURIComponent('Anfrage '+c.name)+'&body='+encodeURIComponent(body);
      show(3);
    } else if(btn.id==='check-back'||btn.id==='check-reset'){goal=null;show(1);}
  });
}

// The fixed mobile shortcuts are a fallback after the in-page contact controls
// leave the viewport, not duplicate primary actions while those are visible.
const mobileContact=document.querySelector('.mobile-contact');
const primaryContact=document.querySelector('.hero-engagement .booking-link') || document.querySelector('.hero-engagement .hero-phone, .detail-hero .btn.primary');
if(mobileContact&&primaryContact&&typeof IntersectionObserver==='function'){
 const visibleContacts=new Set();
 const update=()=>{if(!mobileContact.contains(document.activeElement))mobileContact.hidden=visibleContacts.size>0};
 const observer=new IntersectionObserver(entries=>{
   for(const entry of entries){
     if(entry.isIntersecting&&entry.intersectionRatio>=.75)visibleContacts.add(entry.target);
     else visibleContacts.delete(entry.target);
   }
   update();
 },{threshold:[0,.75,1]});
 observer.observe(primaryContact);
 const sectionContact=document.querySelector('.contact .btn.light');
 if(sectionContact)observer.observe(sectionContact);
 mobileContact.addEventListener('focusout',()=>requestAnimationFrame(update));
}

// Share a public URL with the OS share sheet when supported; never send automatically.
const vcardShare=document.querySelector('#vcard-share');
const vcardPrint=document.querySelector('#vcard-print');
if(vcardShare){
  const status=document.querySelector('#vcard-status');
  if(typeof navigator.share==='function'||navigator.clipboard){
    vcardShare.hidden=false;
    vcardShare.addEventListener('click',async()=>{
      try{
        if(typeof navigator.share==='function')await navigator.share({title:'Franz-Josef Poß – Gebäudeenergieberatung',url:vcardShare.dataset.url});
        else {await navigator.clipboard.writeText(vcardShare.dataset.url);vcardShare.textContent='Link kopieren';status.textContent='Der Link wurde kopiert.';}
      }catch(e){if(e.name!=='AbortError')status.textContent='Bitte kopieren Sie den angezeigten Link.';}
    });
  }
}
if(vcardPrint){vcardPrint.hidden=false;vcardPrint.addEventListener('click',()=>window.print());}
