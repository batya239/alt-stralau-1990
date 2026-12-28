// Loading screen. The percentage counts real work: bytes downloaded (70) and building steps (30).
// File sizes come from loadlist.json; run `node loadlist.mjs` after adding or removing textures or models.
import {DefaultLoadingManager as DM} from 'three';import NORMAL from './loadlist.json';import SMALL from './loadlist.lite.json';import ALL from './loadlist.full.json';import {AT,LITE,FULL} from './base.js';const LIST=LITE?SMALL:FULL?ALL:NORMAL;
const NET=70,STEPS=[['sky','Preparing sky and light',5],['town','Building streets and outlines',4],['cars','Loading vehicles',3],['houses','Loading and assembling 220 buildings',4],['trees','Planting trees and grass',3],['gpu','Sending textures to the graphics card',8],['view','Drawing the first view',3]];
const $=s=>document.getElementById(s),el=$('load'),size={...LIST},got={},MB=v=>(v/1e6).toFixed(0);
let total=Object.values(LIST).reduce((a,b)=>a+b,0),sum=0,cur=-1,part=0,shown=0,over=false,failed=false,free=[];
const key=u=>{try{const p=new URL(u,location.href).pathname;return p.startsWith(AT+'/')?p.slice(AT.length):''}catch{return''}},asset=k=>/^\/(lite|k|basis|ph|fac|models|draco)\/|^\/[\w-]+\.(json|bin|jpg)$/.test(k);
function bytes(k,n){if(size[k]===undefined){size[k]=0}if(n>size[k]){total+=n-size[k];size[k]=n}const o=got[k]||0;if(n>o){got[k]=n;sum+=n-o;draw()}}
function draw(){if(over||failed)return;const s=STEPS.slice(0,Math.max(0,cur)).reduce((a,b)=>a+b[2],0)+(cur>=0?STEPS[cur][2]*part:0),p=Math.max(shown,Math.min(99,Math.floor(NET*Math.min(1,sum/total)+s)));shown=p;
 $('pct').textContent=p+' %';$('bar').style.transform=`scaleX(${p/100})`;el.setAttribute('aria-valuenow',p);$('what').textContent=cur<0?'Downloading scene data':STEPS[cur][1];$('mb').textContent=sum<total*.999?`${MB(sum)} of ${MB(total)} MB downloaded`:`All ${MB(total)} MB downloaded`}
// let the browser show the new number before the next long piece of work (a hidden tab draws nothing, so do not wait for it)
const paint=()=>new Promise(r=>{if(document.hidden)return setTimeout(r);let d=0;const f=()=>{if(!d){d=1;r()}};requestAnimationFrame(()=>setTimeout(f));setTimeout(f,200)});
// data and models: count bytes while they arrive
const F=window.fetch;window.fetch=async(q,o)=>{const u=typeof q==='string'?q:q.url||String(q),k=key(u),r=await F.call(window,q,o);if(over||!asset(k)||!r.ok||!r.body)return r;let n=0;
 return new Response(r.body.pipeThrough(new TransformStream({transform(c,x){n+=c.byteLength;bytes(k,n);x.enqueue(c)},flush(){bytes(k,Math.max(n,size[k]||0))}})),{status:r.status,statusText:r.statusText,headers:r.headers})};
// pictures: count each file when it is there
const S0=DM.itemStart,E0=DM.itemEnd;let open=0;DM.itemStart=u=>{open++;S0(u)};DM.itemEnd=u=>{E0(u);open--;const k=key(u);if(!over&&asset(k)&&size[k])bytes(k,size[k]);if(!open)for(const f of free.splice(0))f()};
const idle=()=>open?new Promise(r=>free.push(r)):Promise.resolve();
export async function step(id){cur=STEPS.findIndex(s=>s[0]===id);part=0;draw();await paint()}
// wait for all pictures, then hand them to the graphics card a few at a time instead of all in the first frame
export async function upload(R,S){await step('gpu');await idle();const T=new Set(),add=v=>{if(v?.isTexture&&v.image&&v.version>0&&!v.isRenderTargetTexture)T.add(v)};
 S.traverseVisible(o=>{for(const m of[].concat(o.material||[]))for(const k in m)add(m[k])});const L=[...T];let t=performance.now();for(let i=0;i<L.length;i++){R.initTexture(L[i]);if(performance.now()-t>60){part=(i+1)/L.length;draw();await paint();t=performance.now()}}await step('view')}
export async function done(app){await paint();await paint();await idle();await paint();over=true;window.fetch=F;DM.itemStart=S0;DM.itemEnd=E0;$('pct').textContent='100 %';$('bar').style.transform='none';app.S.userData.fp=undefined;app.ready=true;el.classList.add('off');setTimeout(()=>el.remove(),500)}
export const lost=()=>{failed=true;const d=document.getElementById('load')||el;d.className='bad';if(!d.isConnected)document.body.append(d);$('what').textContent='The graphics memory ran out.';$('mb').textContent='Close other tabs and apps, then reload the page.'};
const fail=e=>{if(over||failed)return;failed=true;console.error(e);el.classList.add('bad');$('what').textContent='The scene could not be loaded.';$('mb').textContent='Check the connection and reload the page. '+(e?.message||'')};
addEventListener('error',e=>fail(e.error||e));addEventListener('unhandledrejection',e=>fail(e.reason));
draw();
