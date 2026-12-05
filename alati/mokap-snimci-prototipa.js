// Snimci ekrana iz klikabilnog prototipa aplikacije (index.html artefakta sačuvan u /tmp/proto).
const {chromium}=require('playwright');
// spec: name|flow|actions(js run after load)|scrollSelectorText
const specs=[
 ['danas','pris',"A.tab(0)"],
 ['unos','brzi',""],['kalendar','kal',""],['istorija','ist',""],['moja-bolest','bol',""],
 ['zglobovi','das',""],['pokazatelji','pok',""],['terapija','ter',""],['izvestaj','izv',""],
 ['podsetnici','pod',""],['zakljucavanje','zak',""],['kopija','kop',""],['vezbe','vez',""],
 ['pristupacnost','pris',""],
 ['pristupacnost-vid','pris',"[...document.querySelectorAll('[data-a=\"vf:rg\"]')].forEach(b=>b.click())", "rezim"],
 ['velika-slova','pris',"document.querySelector('[data-a=\"fs:1.15\"]').click();document.querySelector('[data-a=\"acc:dys\"]').click();A.tab(0)"],
 ['tamno','pris',"document.querySelector('[data-a=\"accdark\"]').click();A.tab(0)"],
 ['kontrast','pris',"document.querySelector('[data-a=\"acc:hc\"]').click();A.tab(0)"],
['kalendar-tamno','pris',"document.querySelector('[data-a=\"accdark\"]').click();A.tab(1)"],
 ['moja-bolest-tamno','pris',"document.querySelector('[data-a=\"accdark\"]').click();A.tab(3)"],
['detalji','detalji',""],
 ['pitanja','bol',"A.go('ques')"],['vizita','bol',"A.go('visit')"],['nalazi','bol',"A.go('labs')"],['tok','bol',"A.go('course')"],['zdravlje','bol',"A.go('health')"],['privatnost','priv',""],
 ['godina','kal',"[...document.querySelectorAll('#scr button')].find(b=>b.textContent.trim()==='Godina').click()"],
];
(async()=>{const b=await chromium.launch();
for(const [n,f,js,extra] of specs.filter(x=>!process.argv[2]||process.argv.slice(2).includes(x[0]))){const p=await b.newPage({viewport:{width:500,height:1020},deviceScaleFactor:3});
await p.goto('file:///tmp/proto/index.html#f='+f+'&dx=ra');await p.waitForTimeout(1200);
if(js){await p.evaluate(js);await p.waitForTimeout(900);}
if(extra==='rezim'){await p.evaluate(()=>{const h=[...document.querySelectorAll('#scr *')].find(x=>x.children.length==0&&x.textContent.trim()==='REŽIMI VIDA');h.scrollIntoView({block:'start'});let sc=h.parentElement;while(sc&&sc.scrollHeight<=sc.clientHeight)sc=sc.parentElement;if(sc)sc.scrollTop-=70});await p.waitForTimeout(500)}
await p.addStyleTag({content:'*{animation:none!important;transition:none!important}'});await p.waitForTimeout(300);
await (await p.$('#scr')).screenshot({path:'h-'+n+'.png'});await p.close();console.log(n)}
await b.close()})();
