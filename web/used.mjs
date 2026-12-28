// lists the textures and models the running page really loads -> data/work/assets_used.json (read by pipeline/materials.py). Usage, from web/: node used.mjs
import p from 'puppeteer-core';import fs from 'fs';
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist'],defaultViewport:{width:1280,height:760}});
const g=await b.newPage(),S=new Set();g.on('request',r=>{const u=new URL(r.url());if(/^\/(ph|fac|models)\//.test(u.pathname))S.add(u.pathname.slice(1))});
await g.goto('http://127.0.0.1:5199/',{waitUntil:'domcontentloaded',timeout:60000});await g.waitForFunction('window.app?.ready',{timeout:90000});
// ground textures load with the first drawn frame, so draw a few places first
for(const i of[0,1,6,14,20]){await g.evaluate(i=>app.PL[i][1](),i);await new Promise(r=>setTimeout(r,1500))}
fs.writeFileSync('../data/work/assets_used.json',JSON.stringify([...S].sort(),null,1));console.log(S.size,'files');b.process().kill();process.exit();
