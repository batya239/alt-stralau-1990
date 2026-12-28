// writes src/loadlist.json and src/loadlist.lite.json (phones): every data file the page loads before it is ready, with its size. Used for the loading percentage. Usage, from web/ with the dev server running: node loadlist.mjs
import p from 'puppeteer-core';import fs from 'fs';
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist'],defaultViewport:{width:1280,height:760}});
for(const[url,file]of[['?hold','loadlist.json'],['?mobile=1&hold','loadlist.lite.json'],['?full','loadlist.full.json']]){const g=await b.newPage(),S=new Set();g.on('request',r=>{const u=new URL(r.url());if(/^http/.test(u.protocol)&&fs.existsSync('public'+u.pathname)&&fs.statSync('public'+u.pathname).isFile())S.add(u.pathname)});
await g.goto('http://127.0.0.1:5199/'+url,{waitUntil:'domcontentloaded'});await g.waitForFunction('window.app?.ready',{timeout:90000});
const o=Object.fromEntries([...S].sort().map(k=>[k,fs.statSync('public'+k).size]));fs.writeFileSync('src/'+file,JSON.stringify(o,null,1)+'\n');
console.log(S.size,'files',(Object.values(o).reduce((a,b)=>a+b,0)/1e6).toFixed(1),'MB');await g.close()}await b.close();
