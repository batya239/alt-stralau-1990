import p from 'puppeteer-core';
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist'],protocolTimeout:90000});const g=await b.newPage();
g.on('console',m=>/error|warn/.test(m.type())&&console.log(m.type(),m.text().slice(0,900)));g.on('pageerror',e=>console.log('PAGEERR',(e.stack||e).toString().slice(0,900)));g.on('requestfailed',r=>console.log('FAIL',r.url()));g.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));
const t=Date.now();await g.goto('http://127.0.0.1:5199/',{waitUntil:'load'}).catch(e=>console.log(e.message));
try{await g.waitForFunction('window.app&&window.app.ready',{timeout:12000});console.log('ready',Date.now()-t)}catch(e){console.log('not ready',e.message)}
await b.close();
