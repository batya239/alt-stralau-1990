import {AT} from './base.js';// Photo carousel for the building panel
const D=await fetch(AT+'/photos.json').then(r=>r.ok?r.json():{ids:{},sets:[]}).catch(()=>({ids:{},sets:[]}));
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e},link=(x,u)=>{const a=el('a','',x);a.href=u;a.target='_blank';a.rel='noopener';return a};
export const setFor=id=>D.sets[D.ids[id]]||null;
let cur=null;
const big=el('div');big.id='big';big.setAttribute('role','dialog');big.setAttribute('aria-label','Photo');document.body.append(big);
export const isBig=()=>big.classList.contains('on'),closeBig=()=>{big.classList.remove('on');cur?.focus()},step=d=>{if(!cur)return false;cur.go(d);return true},clear=()=>{big.classList.remove('on');cur=null};
export function carousel(set,name){
  const box=el('section','car'),n=set.ph.length;let i=0;box.setAttribute('aria-label','Photos');
  const mk=large=>{const f=el('div','frame'),im=el('img'),cap=el('div','cap'),p=el('button','nav prev','‹'),q=el('button','nav next','›');p.setAttribute('aria-label','Previous photo');q.setAttribute('aria-label','Next photo');p.onclick=()=>go(-1);q.onclick=()=>go(1);
    const hold=large?el('div','hold'):el('button','hold');if(!large){hold.setAttribute('aria-label','Enlarge photo');hold.onclick=()=>{big.replaceChildren(L.f,L.cap,x);big.classList.add('on');x.focus()}}
    hold.append(im);f.append(hold);if(n>1)f.append(p,q);return{f,im,cap,hold}};
  const more=()=>{if(set.note)box.append(el('p','note',set.note));if(set.ln.length){const m=el('p','note',n?'More photos elsewhere: ':'Photos elsewhere (not free to copy): ');set.ln.forEach(([t,u],k)=>{if(k)m.append('; ');m.append(link(t,u))});box.append(m)}};if(!n){cur=null;more();return box}
  const S=mk(false),L=mk(true),x=el('button','','×');x.id='bigx';x.setAttribute('aria-label','Close photo');x.onclick=closeBig;
  const show=()=>{const a=set.ph[i];for(const v of[S,L]){v.im.src=AT+'/photos/'+a.f;v.im.alt=`${name}, ${a.d}: ${a.c}`;const t=el('div','t');t.append(el('b','',a.d),el('span','',n>1?`${i+1} / ${n}`:''));const c=el('div','by');c.append(`Photo: ${a.by}, ${a.l}, `,link('source',a.u));v.cap.replaceChildren(t,el('div','',a.c),c)}
    if(n>1)new Image().src=AT+'/photos/'+set.ph[(i+1)%n].f};
  const go=d=>{i=(i+d+n)%n;show()};
  let sx=null;for(const v of[S,L]){v.f.addEventListener('touchstart',e=>sx=e.touches[0].clientX,{passive:true});v.f.addEventListener('touchend',e=>{const d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>40)go(d<0?1:-1)})}
  box.append(S.f,S.cap);more();
  cur={go,focus:()=>S.hold.focus()};show();return box}
