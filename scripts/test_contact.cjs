const {chromium}=require('playwright'), fs=require('fs'), path=require('path'), assert=require('assert');
function lum(rgb){let c=rgb.match(/[\d.]+/g).slice(0,3).map(Number).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);return c[0]*.2126+c[1]*.7152+c[2]*.0722}
function ratio(a,b){let [h,l]=[lum(a),lum(b)].sort((x,y)=>y-x);return (h+.05)/(l+.05)}
(async()=>{const browser=await chromium.launch({...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),headless:true,args:['--no-sandbox']});let count=0, minimum=21;
try{
  const files=['preview.html',...fs.readdirSync('dist').filter(x=>x.endsWith('.html')).map(x=>'dist/'+x)];
  for(const w of [390,1440])for(const f of files){
    const page=await browser.newPage({viewport:{width:w,height:850}});await page.goto('file://'+path.resolve(f));const contact=page.locator('.contact').first();if(!await contact.count()){await page.close();continue}
    const mail=contact.getByRole('link',{name:'E-Mail schreiben'});const call=contact.getByRole('link',{name:'Jetzt anrufen'});
    assert(await mail.isVisible());assert(await call.isVisible());assert((await mail.getAttribute('href')).startsWith('mailto:info@franz-josefposs.de?subject='));assert.equal(await call.getAttribute('href'),'tel:+4965859929912');
    for(const btn of [mail,call]){const style=await btn.evaluate(el=>({fg:getComputedStyle(el).color,bg:getComputedStyle(el).backgroundColor,parent:getComputedStyle(el.closest('.contact')).backgroundColor,h:el.getBoundingClientRect().height,w:el.getBoundingClientRect().width}));const bg=style.bg==='rgba(0, 0, 0, 0)'?style.parent:style.bg;const c=ratio(style.fg,bg);minimum=Math.min(c,minimum);assert(c>=4.5,JSON.stringify({f,w,style,c}));assert(style.h>=44&&style.w>=44);count+=2;}
    await mail.hover();let hover=await mail.evaluate(el=>({fg:getComputedStyle(el).color,bg:getComputedStyle(el).backgroundColor}));assert(ratio(hover.fg,hover.bg)>=4.5);
    await page.mouse.move(0,0);await call.focus();await page.keyboard.press('Tab');assert(await mail.evaluate(el=>el.matches(':focus-visible')&&getComputedStyle(el).outlineStyle==='solid'));count+=4;
    if(f==='preview.html'){await contact.screenshot({path:'/tmp/fjp-contact-'+w+'.png'});}
    await page.close()
  }
  console.log('PASS: '+count+' contact checks; minimum normal text contrast '+minimum.toFixed(2)+':1; 390px and 1440px');
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1})
