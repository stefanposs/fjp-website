const fs=require('fs'),vm=require('vm'),assert=require('assert');
let count=0;function ck(yes,label){assert(yes,label);count++}
function setup(portable){
  const ids=['decision-card','check-step-1','check-step-2','check-result','check-progress-bar','check-count','check-result-title','check-result-body','check-read','check-mail'];
  const elems=Object.fromEntries(ids.map(id=>[id,{id,hidden:id==='check-step-2'||id==='check-result',textContent:'',style:{},setAttribute(){},focus(){}}]));
  const card=elems['decision-card']; card.dataset={email:'info@franz-josefposs.de',...(portable?{portable:'true'}:{})};card.querySelector=()=>({setAttribute(){},focus(){}});let callback;
  card.addEventListener=(ev,fn)=>{assert.equal(ev,'click');callback=fn};
  const document={querySelector:(sel)=>elems[sel.slice(1)]||null};
  vm.runInNewContext(fs.readFileSync('assets/main.js','utf8'),{document,encodeURIComponent});
  function click(id,dataset={}){callback({target:{closest:()=>({id,dataset})}})}
  return {elems,click};
}
for(const portable of [false,true]){
 const goals=[['kosten','energieberatung-trier.html','#detail-energieberatung'],['planung','sanierungsplanung.html','#detail-sanierung'],['förderung','foerdermittelberatung.html','#detail-foerderung']];
 for(const [goal,page,anchor] of goals)for(const building of ['Einfamilienhaus','Zwei- oder Mehrfamilienhaus','Anderes oder noch offen']){
  const {elems:e,click}=setup(portable);
  click('',{goal});ck(e['check-step-1'].hidden&&!e['check-step-2'].hidden&&e['check-result'].hidden,'step 2');
  click('',{building});ck(e['check-step-2'].hidden&&!e['check-result'].hidden,'result shown');
  ck(e['check-read'].href===(portable?anchor:page),'correct service route');
  ck(e['check-mail'].href.startsWith('mailto:info@franz-josefposs.de?subject='),'mail prep only');
  ck(decodeURIComponent(e['check-mail'].href).includes(building),'building included');
  ck(e['check-result-title'].textContent.length>10&&e['check-result-body'].textContent.length>35,'substantive recommendation');
  click('check-reset');ck(!e['check-step-1'].hidden&&e['check-result'].hidden,'reset');
 }
 const {elems:e,click}=setup(portable);click('',{goal:'planung'});click('check-back');ck(!e['check-step-1'].hidden,'back');
}
console.log('PASS: '+count+' consultation check logic assertions');
