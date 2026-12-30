// Opens every competency and every box, unlocks every build and tests saved progress. Run: node check.cjs (needs Playwright)
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch();let bad=0;const ok=(c,m)=>{if(!c){bad++;console.log('FAIL',m)}};
for(const width of [1360,760,375]){const p=await b.newPage({viewport:{width,height:850}});p.on('pageerror',e=>ok(0,e.message));
 await p.goto('file://'+path.join(__dirname,'index.html'));
 ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),width+' px page is wider than the screen');
 for(const g of await p.$$eval('button.g',e=>e.map(x=>x.dataset.g))){await p.click(`.tree [data-g="${g}"]`);ok(await p.$eval('#gd',e=>!e.hidden&&e.querySelectorAll('.chip').length>0&&!/undefined|NaN/.test(e.textContent)),width+' competency '+g);ok(await p.$('.n:not(.dim)')&&await p.$('.n.dim'),width+' '+g+' marks its lessons');ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),width+' '+g+' is wider than the screen')}
 await p.click('#gd [data-g]');ok(!(await p.$('.n.dim')),width+' show all lessons');
 if(width===1360){for(const id of await p.$$eval('.n',e=>e.map(x=>x.dataset.id))){await p.click(`[data-id="${id}"]`);ok(!/undefined|NaN/.test(await p.textContent('#panel')),id+' panel');if(await p.$('[data-done]'))await p.click('[data-done]')}
  ok(!(await p.$('.n.build:not(.open)')),'a build is still locked');const s=await p.textContent('#stats');await p.reload();ok(s===await p.textContent('#stats'),'progress was not saved');console.log(await p.$$eval('.check p',e=>e.map(x=>x.textContent)))}
 else{await p.click('[data-id="cy"]');ok(await p.$('.panel.show'),width+' panel');await p.keyboard.press('Escape');ok(!(await p.$('.panel.show')),width+' panel stays open')}
 await p.close()}await b.close();console.log(bad?bad+' failed':'All checks passed');process.exit(bad?1:0)})();
