// Touch controls: left half of the screen is a joystick, dragging elsewhere looks around, a short tap asks about a building.
import {Euler} from 'three';
export const T={f:0,s:0,run:false,up:0,used:0};
const $=s=>document.getElementById(s);
export function touch(cv,C,tap){let mv=null,lk=null;const e=new Euler(0,0,0,'YXZ'),R=52,joy=$('joy'),nub=$('nub');
 const stop=()=>{mv=null;T.f=T.s=0;T.run=false;joy.style.display='none'};
 cv.addEventListener('pointerdown',v=>{if(v.pointerType!=='touch')return;v.preventDefault();T.used=performance.now();try{cv.setPointerCapture(v.pointerId)}catch{}
  const p={id:v.pointerId,x:v.clientX,y:v.clientY,x0:v.clientX,y0:v.clientY,t:performance.now(),far:0};
  if(!mv&&v.clientX<innerWidth*.45&&v.clientY>innerHeight*.3)mv=p;else if(!lk)lk=p});
 cv.addEventListener('pointermove',v=>{if(v.pointerType!=='touch')return;const p=mv?.id===v.pointerId?mv:lk?.id===v.pointerId?lk:null;if(!p)return;p.far=Math.max(p.far,Math.hypot(v.clientX-p.x0,v.clientY-p.y0));
  if(p===mv){if(p.far<8)return;let x=(v.clientX-p.x0)/R,y=(v.clientY-p.y0)/R;const l=Math.hypot(x,y);T.run=l>1.5;if(l>1){x/=l;y/=l}T.s=x;T.f=-y;joy.style.display='block';joy.style.left=p.x0+'px';joy.style.top=p.y0+'px';nub.style.transform=`translate(${x*R}px,${y*R}px)`}
  else{const k=2.6/Math.max(innerWidth,innerHeight);e.setFromQuaternion(C.quaternion);e.y+=(v.clientX-p.x)*k;e.x=Math.max(-1.5,Math.min(1.5,e.x+(v.clientY-p.y)*k));C.quaternion.setFromEuler(e);p.x=v.clientX;p.y=v.clientY}});
 const end=v=>{if(v.pointerType!=='touch')return;T.used=performance.now();const p=mv?.id===v.pointerId?mv:lk?.id===v.pointerId?lk:null;if(!p)return;if(p===mv)stop();else lk=null;if(v.type==='pointerup'&&p.far<10&&performance.now()-p.t<450)tap(p.x0,p.y0)};
 cv.addEventListener('pointerup',end);cv.addEventListener('pointercancel',end);addEventListener('blur',()=>{stop();lk=null});
 for(const[id,d]of[['up',1],['down',-1]]){const b=$(id),on=v=>{v.preventDefault();T.up=d},off=()=>T.up=0;b.addEventListener('pointerdown',on);for(const k of['pointerup','pointercancel','pointerleave'])b.addEventListener(k,off)}
 // iOS zooms the page on double tap and pinch unless told not to
 for(const k of['gesturestart','dblclick'])document.addEventListener(k,v=>v.preventDefault(),{passive:false})}
