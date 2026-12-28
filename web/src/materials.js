import {AT} from './base.js';// Overlay with every source, texture and model of the scene. Data: public/materials.json, built by pipeline/materials.py.
// Loaded by main.js on the first click, so it costs nothing at page start.
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
// how each thing was used: [label, colour of the dot]
const ST={copied:['Copied and shown in the model','ok'],real:['Texture made from this photo','ok'],data:['Used as evidence','ok'],read:['Facts only','ok'],drawn:['Drawn by hand after evidence','mid'],mixed:['Partly evidence, partly invented','mid'],
  looked:['Looked at only, not copied','no'],linked:['Linked only, not copied','no'],book:['Read for background','no'],unseen:['Reported by others, not read','no'],generic:['Not from Stralau','bad'],invented:['Invented','bad']};
const HELP=['Green: used as evidence. Grey: only looked at, linked or read; nothing was copied.','Green: made from photos of the building itself. Yellow: drawn or placed after evidence. Red: not from Stralau, or invented.'];
document.head.append(el('style','',`
#mat{position:fixed;inset:0;z-index:6;display:none;flex-direction:column;background:#141513;color:var(--ink)}#mat.on{display:flex}
#mat header{flex:none;display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;padding:16px 68px 12px 16px;border-bottom:1px solid var(--line)}#mat h2{font-size:19px;font-weight:600;margin:0}#mat .tabs{display:flex;gap:6px}#mat .tabs button{flex:none;padding:6px 12px}
#matx{position:absolute;right:16px;top:12px;flex:none;width:40px;height:40px;padding:0;font-size:22px}
#mat .pane{flex:1;min-height:0;overflow:auto;overscroll-behavior:contain;padding:12px 16px 32px}#mat .pane[hidden]{display:none}#mat .pane:focus-visible,#mat summary:focus-visible,#mat a:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
#mat .in{max-width:1240px;margin:0 auto}#mat p{margin:0 0 10px;max-width:80ch;opacity:.8}#mat details{border-top:1px solid var(--line)}#mat summary{cursor:pointer;padding:10px 0;font-size:16px;font-weight:600}#mat summary:hover{color:var(--acc)}#mat summary span{font-weight:400;opacity:.65;margin-left:8px;font-variant-numeric:tabular-nums}
#mat ul{list-style:none;margin:0 0 18px;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:14px 22px}#mat li{display:flex;gap:12px;min-width:0}#mat li img{flex:none;width:84px;height:84px;object-fit:cover;border-radius:3px;background:#222}
#mat li>div{min-width:0;overflow-wrap:anywhere;font-size:13px;line-height:1.4}#mat b{display:block;font-size:14px;font-weight:600}#mat .m{opacity:.85}#mat .nr{opacity:.65;font-style:italic}#mat .x{opacity:.85;margin-top:2px}#mat a{color:var(--acc)}
#mat .s{display:block;margin-top:2px}#mat .s:before{content:"";display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;background:#8d8f88}#mat .s.ok:before{background:#3f9b57}#mat .s.mid:before{background:#e0b23c}#mat .s.bad:before{background:#c8483a}
@media(max-width:640px){#mat header{padding-bottom:10px}#mat .tabs{flex:none;width:calc(100% + 52px)}#mat .tabs button{flex:1}}`));
const box=el('div');box.id='mat';box.setAttribute('role','dialog');box.setAttribute('aria-modal','true');box.setAttribute('aria-label','Sources and materials');document.body.append(box);
const F=[['by','author','b'],['d','date','d'],['l','licence','l'],['u','link','u']];
function card(i){const li=el('li'),c=el('div'),[label,cl]=ST[i.s]||[i.s,''];if(i.t){const im=el('img');im.loading='lazy';im.decoding='async';im.alt='';im.width=im.height=84;im.src=AT+'/'+i.t;li.append(im)}
  const m=el('div','m',[i.by,i.d,i.l].filter(Boolean).join(' · ')),us=(i.u||[]).filter(u=>/^https?:/.test(u));
  us.forEach((u,k)=>{const a=el('a','',us.length>1?`link ${k+1}`:'link');a.href=u;a.target='_blank';a.rel='noopener';a.setAttribute('aria-label',`${a.textContent}: ${i.n}`);if(m.childNodes.length)m.append(' · ');m.append(a)});
  const no=F.filter(([k,,s])=>!(k==='u'?us.length:i[k])&&!(i.skip||'').includes(s)).map(f=>f[1]);
  c.append(el('b','',i.n),m);if(no.length)c.append(el('div','nr',cap(no.join(', '))+' not recorded'));c.append(el('span','s '+cl,label));if(i.x)c.append(el('div','x',i.x));li.append(c);return li}
const cap=s=>s[0].toUpperCase()+s.slice(1);
let back=null,tabs=[],panes=[],ready=null;
const pick=(k,f)=>{tabs.forEach((t,j)=>{t.classList.toggle('on',j===k);t.setAttribute('aria-selected',j===k);t.tabIndex=j===k?0:-1;panes[j].hidden=j!==k});if(f)tabs[k].focus()};
async function build(){const head=el('header'),bar=el('div','tabs'),x=el('button','','×');bar.setAttribute('role','tablist');x.id='matx';x.setAttribute('aria-label','Close sources and materials');x.onclick=close;head.append(el('h2','','Sources and materials'),bar,x);const wait=el('p','','Loading…');wait.style.padding='16px';box.replaceChildren(head,wait);
  const r=await fetch(AT+'/materials.json');if(!r.ok)throw Error('materials.json: '+r.status);const D=await r.json();
  tabs=D.tabs.map((t,j)=>{const b=el('button','',`${t.k} (${t.groups.reduce((s,g)=>s+g.items.length,0)})`);b.setAttribute('role','tab');b.id='matt'+j;b.setAttribute('aria-controls','matp'+j);b.onclick=()=>pick(j);bar.append(b);return b});
  panes=D.tabs.map((t,j)=>{const p=el('div','pane'),n=el('div','in');p.id='matp'+j;p.tabIndex=0;p.setAttribute('role','tabpanel');p.setAttribute('aria-labelledby','matt'+j);n.append(el('p','',HELP[j]));
    t.groups.forEach((g,k)=>{const d=el('details'),s=el('summary','',g.k),u=el('ul');d.open=!k;s.append(el('span','',g.items.length));d.append(s);if(g.note)d.append(el('p','',g.note));u.append(...g.items.map(card));d.append(u);n.append(d)});p.append(n);return p});
  wait.remove();box.append(...panes);pick(0)}
// while open, no key reaches the scene; key releases still do, so nothing gets stuck
function keys(e){e.stopPropagation();if(e.code==='Escape'){e.preventDefault();close();return}
  const k=tabs.indexOf(document.activeElement),d={ArrowLeft:-1,ArrowRight:1}[e.code];if(k>=0&&d){e.preventDefault();pick((k+d+tabs.length)%tabs.length,true)}
  if(e.code==='Tab'){const f=[...box.querySelectorAll('button,summary,a,.pane')].filter(q=>q.tabIndex>=0&&q.getClientRects().length),a=f[0],z=f.at(-1),n=document.activeElement;if(!box.contains(n)||(e.shiftKey?n===a:n===z)){e.preventDefault();(e.shiftKey?z:a)?.focus()}}}
export function close(){box.classList.remove('on');removeEventListener('keydown',keys,true);back?.blur();back=null}
export async function open(ctl,K,from){if(box.classList.contains('on'))return;ctl.unlock();for(const k in K)K[k]=0;back=from;box.classList.add('on');addEventListener('keydown',keys,true);
  try{await(ready??=build())}catch(e){ready=null;console.error(e);box.querySelector('p').textContent='The list could not be loaded. Close this window and try again.'}
  if(box.classList.contains('on'))box.querySelector('#matx').focus()}
