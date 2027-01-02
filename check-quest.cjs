// Answers every side quest question, then tests wrong answers, the timer and phone width.
// Run: node check-quest.cjs [folder for screenshots] (needs Playwright)
const {chromium} = require('playwright'), path = require('path'), fs = require('fs');
const QS = JSON.parse(fs.readFileSync(path.join(__dirname, 'src/quests.json')));
const url = 'file://' + path.join(__dirname, 'quest/index.html'), shots = process.argv[2];
let bad = 0;
const ok = (c, m) => { if (!c) { bad++; console.log('FAIL', m); } };

async function run(b, w) {
  const x = await b.newContext({viewport: {width: w, height: 850}}), p = await x.newPage();
  const shot = n => shots ? p.screenshot({path: path.join(shots, 'quest-' + n + '.png')}) : null;
  p.on('pageerror', e => ok(0, e.message));
  await p.goto(url);
  ok((await p.$$('.card')).length === QS.length, 'list');
  for (const o of QS) {
    await p.goto(url + '#' + o.id);
    await p.waitForFunction(n => document.querySelector('h1').textContent === n, o.name);
    ok(!/undefined|NaN/.test(await p.textContent('#app')), o.id + ' text');
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), w + ' px ' + o.id + ' is too wide');
    if (w === 375) continue;
    const broken = await p.evaluate(async () => {
      const r = [];
      for (const i of document.images) { i.loading = 'eager'; try { await i.decode(); } catch (e) { r.push(i.src); } }
      return r;
    });
    ok(!broken.length, o.id + ' pictures ' + broken);
    for (let i = 0; i < o.s.length; i++) {
      for (let j = 0; j < (o.s[i].q || []).length; j++) {
        let q = o.s[i].q[j];
        const k = '[data-k="' + [o.id, i, j].join('.') + '"]', send = () => p.click(k + ' form .btn');
        if (q.bank) {
          const id = [o.id, i, j].join('.'), at = () => p.evaluate(id => JSON.parse(localStorage.getItem('cswp-quests-1')).pk[id].i, id);
          if (q.bank.length > 1) { const n = await at(); await p.click(k + ' [data-deal]'); ok(n !== await at(), k + ' new values'); }
          q = Object.assign({}, q, q.bank[await at()]);
          const t = await p.textContent(k + ' .vals');
          ok(q.v.every(v => t.includes(v)) && t.includes(q.m), k + ' values shown');
        }
        if (q.o) await p.click(k + ' input[value="' + (q.c + 1) % q.o.length + '"]');
        else await p.fill(k + ' input', String(q.r[1] * 1.2 + 1));
        await send();
        ok(await p.$(k + ' .msg.n'), k + ' wrong answer accepted');
        if (q.o) await p.click(k + ' input[value="' + q.c + '"]');
        else await p.fill(k + ' input', q.a + ' ' + q.u);
        await send();
        ok(await p.$(k + '.y'), k + ' right answer refused');
      }
    }
    if (o.s.some(s => s.q)) ok(await p.textContent('#done') === 'Done', o.id + ' not marked done');
  }
  if (w === 1280) {
    await p.goto(url + '#s1');
    await p.click('[data-go="s1.0"]');
    await p.waitForTimeout(1100);
    await p.reload();
    ok(await p.textContent('[data-tm="s1.0"] b') !== '0:00', 'timer lost on reload');
    await p.click('[data-go="s1.0"]');
    ok(/Best time/.test(await p.textContent('[data-tm="s1.0"]')), 'no best time');
    await p.goto(url + '#all'); await p.waitForTimeout(300); await shot(0);
    await p.goto(url + '#gq'); await p.waitForTimeout(400); await shot(1);
  } else {
    await p.goto(url + '#cd'); await p.waitForTimeout(400); await shot(3);
  }
}
(async () => {
  const b = await chromium.launch();
  await Promise.all([1280, 375].map(w => run(b, w)));
  await b.close();
  console.log(bad ? bad + ' failed' : 'All quest checks passed');
  process.exit(bad ? 1 : 0);
})();
