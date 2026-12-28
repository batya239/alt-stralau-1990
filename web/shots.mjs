import p from 'puppeteer-core';import fs from 'fs';
const out=process.argv[2],which=process.argv.slice(3);fs.mkdirSync(out,{recursive:true});
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist'],defaultViewport:{width:1280,height:720}});
const g=await b.newPage(),err=[];g.on('console',m=>['error','warn'].includes(m.type())&&err.push(m.text().slice(0,300)));g.on('pageerror',e=>err.push('PAGE '+e.message));
await g.goto('http://127.0.0.1:5199/');await g.waitForFunction('window.app?.ready',{timeout:90000}).catch(e=>err.push(String(e)));await new Promise(r=>setTimeout(r,2500));
const names=await g.evaluate(()=>app.PL.map(x=>x[0]));
for(const[i,n]of names.entries()){if(which.length&&!which.includes(String(i)))continue;await g.evaluate(i=>{if(app.PL[i][0]!=='Overview')app.mode(false);app.PL[i][1]()},i);await new Promise(r=>setTimeout(r,1300));await g.screenshot({path:`${out}/${i}.jpg`,type:'jpeg',quality:85});console.log(i,n,'fps',await g.evaluate(()=>app.fps.toFixed(0)))}
console.log(await g.evaluate(()=>JSON.stringify({calls:app.R.info.render.calls,tris:app.R.info.render.triangles,boxes:app.boxes.length,wins:Object.values(app.wins).map(x=>x.length),trees:app.trees,gpu:(()=>{const x=app.R.getContext(),e=x.getExtension('WEBGL_debug_renderer_info');return e&&x.getParameter(e.UNMASKED_RENDERER_WEBGL)})()})));console.log('ERR',[...new Set(err)]);await b.close();
