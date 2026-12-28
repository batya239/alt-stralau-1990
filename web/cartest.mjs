// clicks every building that has photos with a real mouse and steps through the whole carousel
import p from 'puppeteer-core';import fs from 'fs';const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist'],defaultViewport:{width:1280,height:760}});
const g=await b.newPage(),err=[];g.on('console',m=>['error','warn'].includes(m.type())&&err.push(m.text().slice(0,200)));g.on('pageerror',e=>err.push('PAGE '+e.message));g.on('response',r=>r.status()>=400&&err.push(r.status()+r.url()));
await g.goto('http://127.0.0.1:5199/');await g.waitForFunction('window.app?.ready',{timeout:60000});const W=n=>new Promise(r=>setTimeout(r,n)),st=()=>g.evaluate(()=>({open:info.style.display,h:document.querySelector('#body h2')?.textContent,n:document.querySelector('.car .t span')?.textContent,d:document.querySelector('.car .t b')?.textContent,lock:!!document.pointerLockElement,big:big.classList.contains('on')}));
const P=await g.evaluate(()=>fetch('/photos.json').then(r=>r.json()));let ok=0;
for(const id of Object.keys(P.ids)){if(id==='memorial')continue;const n=P.sets[P.ids[id]].ph.length;
 // look down on the building from above
 const pt=await g.evaluate(id=>{const a=app,m=a.D.buildings.find(b=>b.id===id),r=m.ring,x=r.reduce((s,p)=>s+p[0],0)/r.length,y=r.reduce((s,p)=>s+p[1],0)/r.length;a.mode(true);a.look(x+3,y-3,m.ridge_h+45,x,y,0);a.render();return a.pick(0,0)?.b.id},id);
 await g.evaluate(()=>document.getElementById('x').click());await W(150);await g.mouse.click(640,380);await W(100);const s=await st();let imgs=0;
 for(let i=0;i<n;i++){imgs+=await g.evaluate(()=>{const i=document.querySelector('.car img');return i.decode().then(()=>i.naturalWidth>100?1:0,()=>0)});if(n>1)await g.click('.car .next')}
 const links=await g.evaluate(()=>document.querySelectorAll('.car .note a').length);const e=await st();const good=(n||links)&&pt===id&&s.open==='block'&&!s.lock&&imgs===n&&e.n===s.n;ok+=good;if(!good)console.log('BAD',id,links,pt,s,imgs,n)}
console.log('buildings ok',ok,'of',Object.keys(P.ids).length-1);
await g.evaluate(()=>{app.PL[0][1]();app.mode(false);document.getElementById('x').click()});await W(300);
const aim=async()=>g.evaluate(()=>{for(let y=.4;y>-.3;y-=.05)for(let x=-.3;x<.4;x+=.05){const h=app.pick(x,y);if(h?.b.id==='t31'){document.getElementById('x').click();return[(x+1)*640,(1-y)*380]}}});
const a=await aim();await g.mouse.click(...a);await W(500);console.log('click carpet',a,await st());await g.screenshot({path:out+'/panel.jpg',type:'jpeg'});
await g.keyboard.press('ArrowRight');console.log('right key',await st());const p0=await g.evaluate(()=>app.C.position.toArray());await g.keyboard.press('ArrowLeft');await g.keyboard.press('ArrowLeft');console.log('left x2 (wraps)',await st());
await g.click('.car .hold');await W(400);await g.keyboard.press('ArrowRight');await W(300);console.log('enlarged',await st());await g.screenshot({path:out+'/big.jpg',type:'jpeg'});console.log('moved',await g.evaluate(p=>app.C.position.toArray().some((v,i)=>Math.abs(v-p[i])>.01),p0));
await g.keyboard.press('Escape');console.log('esc',await st());
await g.mouse.click(...a);await W(500);console.log('same building again -> look',await st());
await g.mouse.click(...a);await W(500);console.log('click while looking',await st());
await g.click('#x').catch(e=>console.log(e.message));await W(500);console.log('close',await st());await g.evaluate(()=>document.exitPointerLock());await W(300);
await g.evaluate(()=>app.PL.find(p=>/memorial/.test(p[0]))[1]());await W(500);console.log('memorial',await g.evaluate(()=>app.pick(0,-.05)?.b.id));await W(400);await g.screenshot({path:out+'/memo.jpg',type:'jpeg'});
await g.evaluate(()=>app.PL.find(p=>/church/.test(p[0]))[1]());await W(300);await g.setViewport({width:390,height:780});await W(500);await g.evaluate(()=>app.pick(0,.05));await W(500);await g.screenshot({path:out+'/phone.jpg',type:'jpeg'});
console.log('no-photo building',await g.evaluate(()=>{const m=app.D.buildings.find(b=>b.id==='s193');const r=m.ring;app.mode(true);app.look(r[0][0],r[0][1]-3,60,r[0][0]+.5,r[0][1],0);for(let y=-.5;y<.5;y+=.1)for(let x=-.5;x<.5;x+=.1){const h=app.pick(x,y);if(h&&!h.set)return[h.b.name,!!document.querySelector('.car'),info.className]}}));
console.log('ERR',[...new Set(err)]);await b.close();
