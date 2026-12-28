// Krachtstrasse 3-6A and 10A-14: street fronts with oriels, loggias, balconies, tiled skirts and decorated doors.
// Seen in early 1990s photos (scrapbook p. 67, 74) and a 2008 photo of nos. 14-10; the front of nos. 3-6A is assumed to match.
import * as THREE from 'three';
const V=(x,y,z)=>new THREE.Vector3(x,z,-y);
// roof with steep slopes and a flat top; edges listed in `wall` end in a fire wall
export function mansard(r,h,top,wall,inset,poly3,O){
 const n=r.length,A=r.reduce((s,p,i)=>{const q=r[(i+1)%n];return s+p[0]*q[1]-q[0]*p[1]},0),s=A>0?1:-1;
 const off=(d,k)=>r.map((p,i)=>{const a=r[(i+n-1)%n],c=r[(i+1)%n],e=(u,v)=>{const l=Math.hypot(v[0]-u[0],v[1]-u[1]);return[(v[0]-u[0])/l,(v[1]-u[1])/l]},u=e(a,p),v=e(p,c),m=[-u[1]*s,u[0]*s],w=[-v[1]*s,v[0]*s],d0=wall((i+n-1)%n)?0:d,d1=wall(i)?0:d,D=u[0]*v[1]-u[1]*v[0];
  if(Math.abs(D)<.05)return[p[0]+m[0]*d0,p[1]+m[1]*d0];const P=[p[0]+m[0]*d0,p[1]+m[1]*d0],Q=[p[0]+w[0]*d1,p[1]+w[1]*d1],t=((Q[0]-P[0])*v[1]-(Q[1]-P[1])*v[0])/D;return[P[0]+u[0]*t,P[1]+u[1]*t]});
 const I=off(inset),E=off(-.32);
 r.forEach((p,i)=>{const j=(i+1)%n;if(wall(i)){poly3([V(...r[i],h-.02),V(...r[j],h-.02),V(...I[j],top),V(...I[i],top)],O.WP,O.WU);return}poly3([V(...E[i],h-.14),V(...E[j],h-.14),V(...I[j],top),V(...I[i],top)],O.RP,O.RU)});
 poly3(I.map(p=>V(...p,top)),O.TP,O.TU);return I}
// upright slab across the roof: outline given as [distance,height]
export function fin(a,b,h,top,inset,O,poly3,w=.38){const L=Math.hypot(b[0]-a[0],b[1]-a[1]),u=[(b[0]-a[0])/L,(b[1]-a[1])/L],n=[-u[1]*w/2,u[0]*w/2],Q=[[-.05,h-.5],[L+.05,h-.5],[L+.05,h+.4],[L-inset,top+.42],[inset,top+.42],[-.05,h+.4]],p=(q,s)=>V(a[0]+u[0]*q[0]+n[0]*s,a[1]+u[1]*q[0]+n[1]*s,q[1]);
 for(const s of[-1,1])poly3(Q.map(q=>p(q,s)),O.WP,O.WU);Q.forEach((q,i)=>{const c=Q[(i+1)%Q.length];poly3([p(q,-1),p(c,-1),p(c,1),p(q,1)],O.WP,O.WU)})}
const PAINT=[0xb9ad8c,0x8f9c86,0xa8895c,0x8d8474,0xc2b9a4,0x7f8f92],DARK=0x8a7d6b,TRIM=0x7b6f5f;
export function front(F,X){const{box,wins,rnd,poly3,O}=X,{x0,y0,ux,uy,L,lo,hi,nx,ny}=F,rot=Math.atan2(ny,nx)+Math.PI/2,extra=[],P=(t,o)=>[x0+ux*t+nx*o,y0+uy*t+ny*o];
 const bx=(t,o,z,w,d,h,c=DARK,m='plas')=>{const[x,y]=P(t,o);box(x,y,lo+z,w,d,h,rot,c,m)},glass=(x,y,z,w,h,a,k='house')=>{wins[k].push([x,y,z,w,h,a]);};
 const win=(t,z,w,h,o=0,cut=true)=>{const cel=cut&&z<1;const c=z+h/2;if(cut)F.open.push([t,lo+c,w,h]);const d=cut?-.13:o+.07,g=cut?-.15:o+.05,[x,y]=P(t,d),[a,b]=P(t,g);glass(x,y,lo+c,w,h,rot,cel?'ind':'house');wins[cel?'gi':'g'+(rnd()*4|0)].push([a,b,lo+c,w,h,rot]);if(cut)bx(t,.05,z-.05,w+.2,.2,.09,TRIM)};
 const S=[2.45,6.05,9.65,13.3];                                   // floor levels above the pavement
 const quad=(a,b,c,d,T='R')=>poly3([a,b,c,d].map(([t,o,z])=>V(...P(t,o),lo+z)),O[T+'P'],O[T+'U']);
 const loggia=(t,z,w,k,jut)=>{const h=2.3,z0=z+.95,D=1.45,col=rnd()<.6?PAINT[rnd()*PAINT.length|0]:DARK;F.open.push([t,lo+z0+h/2,w,h]);
  bx(t,-D-.06,z+1.6,w+.3,.1,3.3,col);for(const s of[-1,1])bx(t+s*(w/2+.06),-D/2-.1,z+1.6,.1,D-.2,3.3,col);bx(t,-D/2-.1,z+.03,w,D-.2,.1,0x6d665c,'conc');bx(t,-D/2-.1,z0+h+.06,w,D-.2,.1,col);
  const q=w>2.6?[-.8,.75]:[0];for(const c of q)win(t+c,z+.75,1.05,2.1,-D,false);
  if(jut){bx(t,jut/2,z-.02,w+.35,jut,.24,TRIM);bx(t,jut-.07,z+.5,w+.35,.14,.95);for(const s of[-1,1]){bx(t+s*(w/2+.1),jut/2,z+.5,.14,jut,.95);bx(t+s*(w/2+.04),jut-.12,z+2.1,.24,.24,2.3)}bx(t,jut/2,z0+h+.12,w+.35,jut,.26,TRIM)}
  else bx(t,.06,z+.93,w+.15,.22,.1,TRIM);if(rnd()<.35)bx(t+(rnd()-.5)*w*.4,(jut||0)+.1,z+.86,.8,.2,.22,0x4d5a34,'gwood')};
 const skirt=(a,b,o,z)=>{quad([a,0,z+.75],[b,0,z+.75],[b+.12,o+.35,z],[a-.12,o+.35,z]);quad([a,0,z+.75],[a-.12,o+.35,z],[a-.12,0,z],[a,0,z+.7]);quad([b,0,z+.75],[b+.12,o+.35,z],[b+.12,0,z],[b,0,z+.7]);bx((a+b)/2,(o+.2)/2,z-.03,b-a+.1,o+.2,.1,TRIM)};
 const oriel=(c,z0,z1)=>{const Q=[[c-1.85,0],[c-1.1,1],[c+1.1,1],[c+1.85,0]];
  for(let i=0;i<3;i++){const[p,q]=[P(...Q[i]),P(...Q[i+1])],l=Math.hypot(q[0]-p[0],q[1]-p[1]),a=(q[0]-p[0])/l,b=(q[1]-p[1])/l;let m=b,n=-a;if(m*nx+n*ny<0){m=-m;n=-n}const f={x0:p[0],y0:p[1],ux:a,uy:b,L:l,lo:lo+z0,hi:lo+z1,nx:m,ny:n,open:[],poly:[[0,lo+z0],[l,lo+z0],[l,lo+z1],[0,lo+z1]]},r=Math.atan2(n,m)+Math.PI/2,w=i===1?1.6:.62;
   for(const s of[S[1],S[2]]){const z=lo+s+.85+1;f.open.push([l/2,z,w,2]);const x=p[0]+a*l/2,y=p[1]+b*l/2;glass(x-m*.13,y-n*.13,z,w,2,r);wins['g'+(rnd()*4|0)].push([x-m*.15,y-n*.15,z,w,2,r]);box(x+m*.05,y+n*.05,z-1.05,w+.2,.2,.09,r,TRIM,'plas');if(s===S[2])box(x+m*.02,y+n*.02,z-1.75,w*.8,.06,.6,r,TRIM,'plas')}
   quad([Q[i][0],Q[i][1],z0],[Q[i+1][0],Q[i+1][1],z0],[c+(Q[i+1][0]-c)*.6,.02,z0-.9],[c+(Q[i][0]-c)*.6,.02,z0-.9],'W');
   const e=1.35,T=j=>[c+(Q[j][0]-c)*(j%3?1.12:1.1),Q[j][1]?Q[j][1]*e:0,z1-.02],U=j=>[c+(Q[j][0]-c)*.8,0,z1+.8];quad(T(i),T(i+1),U(i+1),U(i));extra.push(f)}
  poly3(Q.map(q=>V(...P(...q),lo+z1-.02)),O.WP,O.WU)};
 const door=t=>{F.open.push([t,lo+1.75,1.5,2.9]);const[x,y]=P(t,-.14);wins.door.push([x,y,lo+1.5,1.5,2.4,rot]);bx(t,-.16,2.95,1.5,.05,.5,0x1c1d1c,'paint');for(const s of[-1,1]){bx(t+s*.95,.12,1.7,.34,.3,3.3,TRIM);bx(t+s*.95,.14,.3,.46,.36,.6,0xffffff,'brick');bx(t+s*.95,.2,3.25,.3,.3,.6,DARK)}bx(t,.12,3.4,2.2,.32,.22,TRIM);bx(t,.25,.12,1.9,.6,.2,0x9a958a,'conc');
  const K=[[-1.35,3.5],[1.35,3.5],[1.35,3.75],[0,4.7],[-1.35,3.75]],p=(q,o)=>V(...P(t+q[0],o),lo+q[1]);poly3(K.map(q=>p(q,.2)),O.WP,O.WU);K.forEach((q,i)=>{const c=K[(i+1)%5];poly3([p(q,0),p(c,0),p(c,.34),p(q,.34)],O.WP,O.WU)});bx(t,.24,4.05,.5,.16,.5,TRIM)};
 const gable=(c,w,rise,back)=>{const z=hi-lo+.05,o=.12,top=z+rise,G=[[c-w/2,o,z-.3],[c+w/2,o,z-.3],[c+w/2,o,z+.5],[c,o,top],[c-w/2,o,z+.5]];poly3(G.map(([t,q,h])=>V(...P(t,q),lo+h)),O.WP,O.WU);for(const s of[-1,1]){const e=w/2+.25;quad([c+s*e,o+.25,z+.3],[c,o+.25,top+.12],[c,-back,top+.12],[c+s*e,-back,z+.3]);quad([c+s*w/2,o,z-.3],[c+s*w/2,o,z+.5],[c+s*w/2,-back,z+.5],[c+s*w/2,-back,z-.3],'W')}
  for(const s of[-.55,.55])win(c+s,z+.75,.7,1.3,o,false);bx(c,o+.05,z+.45,w,.14,.12,TRIM);for(const s of[-.9,0,.9])bx(c+s,o+.03,z+2.6,.12,.08,.9,TRIM)};
 // half = one house, laid out from its outer end (a) with direction m; k squeezes narrower plots
 const half=(a,m,k,full=true)=>{const T=d=>a+m*d*k,wA=3*k,wC=2.1*k;
  loggia(T(2),S[0],wA);loggia(T(2),S[1],wA,1,.55);loggia(T(2),S[2],wA,1,.55);for(const d of[1.3,2.8])win(T(d),S[3]+.75,1,1.6);
  for(const s of[-1.05,0,1.05])win(T(5.55)+s,S[0]+.85,s?.62:.85,s?1.8:2.1);win(T(5.55),S[3]+.75,1.7,1.6);oriel(T(5.55),S[1]-.15,S[3]-.45);
  win(T(8.7),S[0]+.85,1.05,1.9);loggia(T(8.7),S[1],wC,1,.75);loggia(T(8.7),S[2],wC,1,.75);win(T(8.7),S[3]+.75,1,1.6);
  const lo_=Math.min(T(.4),T(3.6)),hi_=Math.max(T(.4),T(3.6));skirt(lo_,hi_,.55,S[3]-.5);skirt(Math.min(T(7.6),T(9.85)),Math.max(T(7.6),T(9.85)),.75,S[3]-.5);
  for(const d of[1.3,2.8,5,6.1])win(T(d),.75,.95,1.15);
  if(full){door(T(11));for(const s of[S[1],S[2]])win(T(11),s+.75,1.05,1.9);win(T(11),S[3]+.75,.9,1.5);for(const s of S)win(T(12.8),s+.8,1.05,s===S[3]?1.6:1.95);win(T(12.8),.75,.95,1.15);win(T(8.7),.75,.95,1.15)}};
 // balcony stack in the middle of a pair of houses
 const middle=(c,k)=>{const w=3.7*k;for(const d of[-1,1]){win(c+d*w*.27,S[0]+.8,1.05,1.95);win(c+d*w*.27,.75,.95,1.15);win(c+d*w*.27,S[3]+.75,1,1.6);for(const s of[S[1],S[2]])win(c+d*w*.27,s+.2,1.05,2.5)}
  for(const s of[S[1],S[2]]){bx(c,.62,s-.04,w,1.24,.26,TRIM);bx(c,1.17,s+.52,w,.14,.95);for(const d of[-1,1])bx(c+d*(w/2-.07),.6,s+.52,.14,1.2,.95);for(const d of[-1,0,1])bx(c+d*(w/2-.14),1.1,s+2.05,.24,.24,2.3);bx(c,.62,s+3.2,w,1.2,.18,TRIM)}skirt(c-w/2,c+w/2,1.2,S[3]-.5)};
 // F may run against the direction in which the layout is given
 const f=t=>X.flip?L-t:t,pair=(a,w)=>{const k=w/31.1;half(f(a),X.flip?-1:1,k);half(f(a+w),X.flip?1:-1,k);middle(f(a+w/2),k)};
 for(const[a,w]of X.pairs)pair(a,w);if(X.single)half(f(X.single[0]),X.flip?-1:1,X.single[1]/10,false);for(const g of X.gables)gable(f(g),5.2,3.9,3.4);
 // string courses, brick plinth, eaves
 bx(L/2,.05,S[1]-.42,L,.14,.16,TRIM);bx(L/2,.07,hi-lo-.2,L,.3,.34,TRIM);const D=F.open.filter(o=>o[1]-lo<2.4&&o[3]>2.5).map(o=>o[0]).sort((a,b)=>a-b);let e=0;for(const d of[...D,L+.8]){const b=d-.8;if(b-e>.2)bx((e+b)/2,.03,.3,b-e,.1,.6,0xc7a79a,'brick');e=d+.8}
 // render fallen off, bricks showing
 for(let i=0,n=0;i<90&&n<L*.32;i++){const t=.8+rnd()*(L-1.6),z=.9+Math.pow(rnd(),1.7)*(hi-lo-2),a=.3+rnd()*.75,b=.2+rnd()*.5;if(F.open.some(o=>Math.abs(o[0]-t)<o[2]/2+a+.1&&Math.abs(o[1]-lo-z)<o[3]/2+b+.12))continue;n++;const Q=[];for(let k=0;k<11;k++){const q=k/11*6.283,r=.6+rnd()*.4;Q.push(V(...P(t+Math.cos(q)*a*r,.012),lo+z+Math.sin(q)*b*r))}poly3(Q,O.BP,O.BU)}
 return extra}
