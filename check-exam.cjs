// Takes every timed exam, then tests reload, time-out, wrong answers and the leaderboard. Run: node check-exam.cjs (needs Playwright)
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
const EX=JSON.parse(fs.readFileSync(path.join(__dirname,'src/exams.json'))).exams,url='file://'+path.join(__dirname,'exam/index.html');
(async()=>{const b=await chromium.launch();let bad=0;const ok=(c,m)=>{if(!c){bad++;console.log('FAIL',m)}};
const p=await b.newPage({viewport:{width:1360,height:850}});p.on('pageerror',e=>ok(0,e.message));await p.clock.install();
const D=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('cswp-exams-1')));
const open=async id=>{await p.goto(url);await p.click(`[data-exam="${id}"]`);await p.click('[data-start]')};
const send=async()=>{await p.click('.clock [data-submit]');await p.click('#dy')};
for(const e of EX){await open(e.id);
 for(let i=0;i<e.q.length;i++){await p.click(`.qs [data-q="${i}"]`);const r=(await D()).run;await p.waitForFunction(()=>img.complete&&img.naturalWidth>500);await p.fill('#ans',e.q[i].bank[r.p[i]].a.toFixed(2));await p.clock.runFor(60000)}
 await send();const l=(await D()).log.slice(-1)[0];ok(l.full,e.id+' correct answers were refused '+l.ok);ok(Math.abs(l.ms-60000*e.q.length)<5000&&Math.abs(l.t.reduce((a,x)=>a+x)-l.ms)<50,e.id+' time '+l.ms+' '+l.t);
 await p.fill('#nick','<b>Test</b>');await p.click('#post button');ok((await p.textContent('#board')).includes('<b>Test</b>'),e.id+' board')}
ok(await p.evaluate(()=>['sb','hk','tk','bc','br'].every(q=>JSON.parse(localStorage.getItem('cswp-draft-1')).done[q])),'side quests not marked done');
// reload keeps the clock and the answers, time-out submits
await open('tank');await p.fill('#ans','45.6');await p.clock.runFor(600000);await p.reload();ok(await p.inputValue('#ans')==='45.6','answer lost on reload');ok(/^3[45]:/.test(await p.textContent('#time')),'clock after reload '+await p.textContent('#time'));
await p.clock.runFor(36*60000);ok(/correct/.test(await p.textContent('h1')),'no result at time-out');const l=(await D()).log.slice(-1)[0];ok(l.late&&l.ms===45*60000&&!l.full&&!l.ok[0],'time-out record '+JSON.stringify(l));ok(!(await p.$('#post')),'a wrong attempt can be posted');
// number formats: 3,505 is 3.505 and 6,154.47 is 6154.47
for(const [id,a,want] of [['bearing-cage','3,505',true],['bearing-cage','3.52',false],['brake-rotor','6,154.47',true],['brake-rotor','6170',false],['tank','45.45 g',true],['tank','abc',false]]){await open(id);await p.fill('#ans',a);if(a==='abc')ok(/number/.test(await p.textContent('#w')),'no warning for text');await send();ok((await D()).log.slice(-1)[0].ok[0]===want,id+' '+a)}
for(const w of [820,375]){await p.setViewportSize({width:w,height:800});await p.goto(url);const over=async n=>ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),w+' px '+n+' is too wide');await over('list');await p.click('[data-exam="brake-rotor"]');await over('start');await p.click('[data-start]');await over('exam');await send();await over('result')}
await b.close();console.log(bad?bad+' failed':'All exam checks passed');process.exit(bad?1:0)})();
