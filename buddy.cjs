// Reads the Modeling Buddy's commands and sequences from the live page's file and writes src/buddy.json and src/pictures/buddy-*.webp.
// Run by sync.py --apply. By hand: node buddy.cjs [path to modeling-buddy/index.html] (needs Playwright)
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
const file=path.resolve(process.argv[2]||path.join(__dirname,'../me1670-tutorials/modeling-buddy/index.html'));
(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto('file://'+file);
 const at=async h=>{await p.evaluate(h=>{location.hash='';location.hash=h},h);await p.waitForTimeout(60)};
 const hash=()=>p.evaluate(()=>location.hash.slice(1));
 const tiles=a=>p.$$eval(`[${a}].tile`,(L,a)=>L.map(e=>({k:e.getAttribute(a),pic:e.querySelector('svg.pic').outerHTML,t:e.querySelector('b').textContent,d:e.querySelector('b+span').textContent,cmd:e.querySelector('.cmd').textContent,p:!!e.querySelector('.lvt')})),a);
 await at('cswp');const out=[];
 for(const c of await tiles('data-op')){await at('cswp');await p.click(`.tile[data-op="${c.k}"]`);
  const o={h:await hash(),cmd:c.cmd,shape:c.t,ex:c.d,s:[]};
  const webp=await p.evaluate(async s=>{const i=new Image();i.src='data:image/svg+xml,'+encodeURIComponent(s.replace('<svg','<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300"'));await i.decode();const c=document.createElement('canvas');c.width=400;c.height=300;c.getContext('2d').drawImage(i,0,0,400,300);return c.toDataURL('image/webp',.86).split(',')[1]},c.pic);
  fs.writeFileSync(path.join(__dirname,`src/pictures/buddy-${o.h}.webp`),Buffer.from(webp,'base64'));
  const L=await tiles('data-p');
  if(L.length)for(const x of L){await at(o.h);await p.click(`[data-p="${x.k}"]`);o.s.push({h:await hash(),name:x.t,when:x.d,set:x.cmd,p:+(x.p||c.p)})}
  else{const n=await p.$eval('#ttl',e=>[e.firstChild.textContent,e.querySelector('small').textContent]);o.s.push({h:o.h,name:n[0],when:c.t,set:n[1].replace(/^[^,]*, /,''),p:+c.p})}
  out.push(o)}
 // every walkthrough the page can open must be in the list
 const all=await p.evaluate(()=>window.__swpages),got=new Set(out.flatMap(o=>[o.h,...o.s.map(s=>s.h)]));
 const miss=all.filter(h=>h&&!got.has(h)&&!/^(cswa|cswp|skills)/.test(h));
 fs.writeFileSync(path.join(__dirname,'src/buddy.json'),JSON.stringify(out,null,1)+'\n');
 console.log(`src/buddy.json, ${out.length} commands, ${out.flatMap(o=>o.s).length} sequences${miss.length?', option screens not used: '+miss.join(' '):''}`);
 await b.close()})().catch(e=>{console.error(e);process.exit(1)});
