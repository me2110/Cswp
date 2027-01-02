// Walks the whole path, opens every page and tests saved progress. Run: node check.cjs (needs Playwright)
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch();let bad=0;const ok=(c,m)=>{if(!c){bad++;console.log('FAIL',m)}},U='file://'+path.join(__dirname,'index.html');
await Promise.all([1360,760,375].map(async width=>{const c=await b.newContext({viewport:{width,height:850}}),p=await c.newPage();p.on('pageerror',e=>ok(0,e.message));
 // the hosted lessons are checked by check-links.py, so an empty page stands in for them here
 await c.route(/^https?:/,r=>r.fulfill({contentType:'text/html',body:''}));
 const look=async m=>{ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),width+' '+m+' is wider than the screen');ok(!/undefined|NaN|\[object/.test(await p.textContent('#app')),width+' '+m+' text');ok(await p.$$eval('#app img',e=>e.every(i=>i.complete?i.naturalWidth:1)),width+' '+m+' picture')};
 await p.goto(U);await look('start');
 // the intro coilover starts, moves, and stops with its button. Without WebGL 2 the picture stays, so both are fine
 await p.waitForFunction(()=>window.COILOVER);if(await p.$('.spin.live')){const at=()=>p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>r(document.querySelector('.spin canvas').toDataURL()))));await p.click('.spin button');ok(await p.getAttribute('.spin button','aria-label')==='Play the animation','pause button');await p.waitForTimeout(400);const a=await at();await p.waitForTimeout(300);ok(a===await at(),width+' the coilover does not pause')}
 ok(await p.isHidden('#rl'),'roadmap link before the start');await p.click('[data-start]');
 let n=0;const offered=new Set(),cmds=new Set();
 for(;;){const id=(await p.evaluate(()=>location.hash)).slice(1);await p.waitForSelector('a.go[href="#'+id+'/open"]');await look(id);(await p.$$eval('a[href*="modeling-buddy/#"]',e=>e.map(x=>x.href.split('#')[1]))).forEach(x=>cmds.add(x));
  await p.click('a.go[href="#'+id+'/open"]');await p.waitForSelector('.run iframe');await p.click('[data-finish="'+id+'"]');await p.waitForSelector('.tick');await look(id+' done');n++;(await p.$$eval('.more .c',e=>e.map(x=>x.hash.slice(1)))).forEach(x=>offered.add(x));
  const nx=await p.getAttribute('.acts a.go','href');if(nx==='#roadmap')break;ok(n<100,'the path does not end');if(n>=100)break;await p.click('.acts a.go')}
 await p.click('.acts a.go');await p.waitForSelector('.road ol');await look('roadmap');
 const ids=await p.$$eval('.sd a',e=>e.map(x=>x.hash.slice(1))),les=await p.$$eval('.st',e=>e.length);ok(les===n&&(await p.$$('.road li.d')).length===n,width+' roadmap lessons '+les+' of '+n);ok([...offered].every(x=>ids.includes(x)),'an offered quest is not on the roadmap');ok(new Set(ids).size===ids.length,'a quest is on the roadmap twice');
 for(const id of ids){await p.evaluate(i=>location.hash=i,id);await p.waitForFunction(i=>document.querySelector('.k')&&/optional/.test(document.querySelector('.k').textContent)&&location.hash==='#'+i,id);await look(id);(await p.$$eval('a[href*="modeling-buddy/#"]',e=>e.map(x=>x.href.split('#')[1]))).forEach(x=>cmds.add(x));if(id.startsWith('b-'))ok(await p.$('#f'),id+' is still locked');else{await p.click('[data-mark]');ok(await p.$('[data-mark][aria-pressed=true]'),id+' mark')}}
 await p.evaluate(()=>location.hash='gallery');await p.waitForSelector('.gg');await look('gallery');
 await p.goto(U+'#roadmap');await p.reload();ok((await p.$$('.road li.d')).length===n,width+' progress was not saved');
 if(width===1360)console.log(n+' lessons, '+ids.length+' side quests and builds, '+cmds.size+' Modeling Buddy commands');ok(cmds.size===require('./src/buddy.json').length,width+' a Modeling Buddy command is in no lesson or side quest. Add it to ALSO in src/page.html.')
 await c.close()}));
await b.close();console.log(bad?bad+' failed':'All checks passed');process.exit(bad?1:0)})();
