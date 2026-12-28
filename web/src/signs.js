// signs, gates and yard details seen in early 1990s photos (Kurt Bothe scrapbook, FHXB Museum). Lettering redrawn.
export async function signs({THREE,S,D,st,box,cyl,V,gz,B0,M,solids,mesh,SI,BL=new Set}){
 const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
 // plane whose front looks along direction (nx,ny)
 const pl=(x,y,z,w,h,nx,ny,t,o={})=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),M({map:t,roughness:.7,side:o.two?2:0,alphaTest:o.cut?.5:0}));m.position.copy(V(x,y,z));m.rotation.y=Math.atan2(nx,-ny);m.castShadow=!!o.cut||!!o.two;m.receiveShadow=true;m.name='sign';S.add(m)};
 const F="Arial, Helvetica, sans-serif",near=(x,y)=>st.reduce((a,b)=>Math.hypot(a.p[0]-x,a.p[1]-y)<Math.hypot(b.p[0]-x,b.p[1]-y)?a:b);
 // longest wall of a building that faces the street: midpoint, direction, outward normal
 const front=(id,min=0)=>{const b=D.buildings.find(q=>q.id===id),r=b.ring,cx=r.reduce((s,p)=>s+p[0],0)/r.length,cy=r.reduce((s,p)=>s+p[1],0)/r.length;let best,s=0;const e=near(cx,cy).p;for(let i=0;i<r.length;i++){const p=r[i],q=r[(i+1)%r.length],L=Math.hypot(q[0]-p[0],q[1]-p[1]),mx=(p[0]+q[0])/2,my=(p[1]+q[1])/2;let n=[(q[1]-p[1])/L,-(q[0]-p[0])/L];if(n[0]*(mx-cx)+n[1]*(my-cy)<0)n=[-n[0],-n[1]];const d=Math.hypot(e[0]-mx,e[1]-my),f=((e[0]-mx)*n[0]+(e[1]-my)*n[1])/d;if(f>.6&&L*f>s){s=L*f;best={L,mx,my,n,u:[-n[1],n[0]],z:b.g-B0,h:b.eaves_h,b}}}return best};
 const P=(f,a,o=0)=>[f.mx+f.u[0]*a+f.n[0]*o,f.my+f.u[1]*a+f.n[1]*o];
 // u = n turned left: for a viewer in the street +a is to the right
 { // glassworks main block: roof letters, loading canopy, stair head, bottle pallets behind a wire fence
  const f=front('t29'),rot=Math.atan2(f.u[1],f.u[0]),z=f.z;
  const t=cv(2048,150,(g,w,h)=>{g.clearRect(0,0,w,h);g.font=`bold 128px ${F}`;g.textAlign='center';g.textBaseline='middle';g.fillStyle='#8f7a3e';g.fillText('G L A S W E R K   S T R A L A U',w/2,h/2+6,w-20)});
  pl(...P(f,-2,.1),z+f.h+1.25,22,1.6,...f.n,t,{cut:1,two:1});box(...P(f,-2,0),z+f.h+.42,22.4,.08,.08,rot,0x4a4238,'iron');for(let i=-5;i<6;i++)box(...P(f,-2+i*2.2,-.1),z+f.h+.7,.06,.06,1.1,rot,0x4a4238,'iron');
  if(!BL.has('t29')){box(...P(f,0,1.7),z+4.35,f.L,3.4,.22,rot,0x3a3733,'paint');for(let i=0;i<12;i++){const a=-f.L/2+1.5+i*(f.L-3)/11;box(...P(f,a,3.2),z+2.2,.16,.16,4.2,rot,0x4a4742,'iron')}
  const c=P(f,-f.L/2+7,-9);box(...c,z+f.h+1.7,6.5,5.5,3.4,rot,0xffffff,'brick');box(...c,z+f.h+3.5,6.9,5.9,.2,rot,0x3a3733,'paint')}
  for(let i=0;i<13;i++){if(i===5||i===9)continue;const a=-f.L/2+2.5+i*3,k=1+(i*7%2);for(let j=0;j<=k;j++)for(let q=0;q<2;q++)box(...P(f,a+q*1.28,5.1),z+.62+j*1.16,1.2,1.05,1.1,rot,[0x9fb0a4,0x8c7a56,0xb9beb4][(i+j)%3],'paint'),box(...P(f,a+q*1.28,5.1),z+.06+j*1.16,1.24,1.08,.07,rot,0x8a7352,'paint')}
 }
 { // Alt-Stralau 10, 11, 12: shop and pub boards, house numbers, steps
  const board=(id,a,z,w,h,d)=>{const f=front(id,9);if(f)pl(...P(f,a,.09),f.z+z,w,h,...f.n,cv(1024,Math.round(1024*h/w),d))},num=(id,a,n)=>board(id,a,3.05,.34,.3,(g,w,h)=>{g.fillStyle='#e9e6dc';g.fillRect(0,0,w,h);g.fillStyle='#151515';g.font=`bold ${h*.7}px ${F}`;g.textAlign='center';g.textBaseline='middle';g.fillText(n,w/2,h/2+20)});
  board('s894',BL.has('s894')?2.4:-2,3.72,5.6,.55,(g,w,h)=>{g.fillStyle='#d9dcd4';g.fillRect(0,0,w,h);g.fillStyle='#a33a2e';g.font=`bold ${h*.42}px ${F}`;g.textBaseline='middle';g.textAlign='left';g.fillText('Schultheiss',18,h/2);g.textAlign='right';g.fillText('Schultheiss',w-18,h/2);g.fillStyle='#2f4a40';g.textAlign='center';g.font=`${h*.66}px "Old English Text MT","UnifrakturMaguntia","Luminari",Georgia,serif`;g.fillText('Alt Stralau',w/2,h/2)});
  for(const i of['s845','s755','s894','t201']){const f=front(i,7);if(f){const c=P(f,0,2.6);box(...c,gz(...c)-.02,f.L+1.6,5.4,.6,Math.atan2(f.u[1],f.u[0]),0xb5b1a8,'conc')}}
  if(BL.has('t201'))board('t201',0,5.87,7.2,1.05,(g,w,h)=>{g.fillStyle='#b9b09a';g.fillRect(0,0,w,h);g.fillStyle='#2b221c';g.textAlign='center';g.textBaseline='middle';g.font=`bold ${h*.5}px Georgia,serif`;g.fillText('Gustav Weidner',w/2,h*.34);g.font=`bold ${h*.27}px Georgia,serif`;g.fillText('Mörtelwerke',w/2,h*.78)});
  for(const[i,n]of[['s845','10'],['s755','11'],['s894','12']])num(i,i==='s894'&&BL.has(i)?-2.75:2.6,n)}
 // gate across a yard entrance: piers and leaves; dir = unit vector along the gate, n = towards the viewer
 const e=S.userData.OPEN[0].e;
 { // Hansa Werft, no. 41/42 (position along the street approximate)
  const n=S.userData.OPEN[0].n;const u=[-n[1],n[0]],x=e.p[0]-n[0]*7.7,y=e.p[1]-n[1]*7.7,z=e.zc+.1,r=Math.atan2(u[1],u[0]),Q=(a,o=0)=>[x+u[0]*a+n[0]*o,y+u[1]*a+n[1]*o];
  for(const a of[-3.7,3.7]){box(...Q(a),z+1.5,.95,.8,3,r,0xd8b98a,'plas');box(...Q(a),z+3.05,1.1,.95,.12,r,0x8d8474,'conc')}
  for(const[a,w]of[[2.05,2.1],[-.1,2.1],[-2.35,1.9]]){box(...Q(a),z+.72,w,.06,1.2,r,0x3f7f97,'paint');box(...Q(a),z+1.75,w,.06,.86,r,0x1d2f45,'paint');box(...Q(a),z+2.2,w,.07,.05,r,0x15181c,'iron')}
  box(...Q(-1.27),z+1.3,.16,.14,2.6,r,0x15181c,'iron');
  pl(...Q(.98,.05),z+2.62,4.3,.68,...n,cv(1024,162,(g,w,h)=>{g.fillStyle='#e8e4da';g.fillRect(0,0,w,h);g.fillStyle='#b32a20';g.font=`bold ${h*.95}px ${F}`;g.textBaseline='middle';g.textAlign='center';g.fillText('HANSA',w*.25,h/2+6,w*.46);g.fillText('WERFT',w*.75,h/2+6,w*.46);g.strokeStyle='#20242a';g.lineWidth=8;g.strokeRect(4,4,w-8,h-8);g.beginPath();g.moveTo(w/2,0);g.lineTo(w/2,h);g.stroke()}),{two:1});
  pl(...Q(-1.27,.09),z+2.05,.26,.42,...n,cv(128,208,(g,w,h)=>{g.fillStyle='#ece9df';g.fillRect(0,0,w,h);g.fillStyle='#111';g.font=`bold 84px ${F}`;g.textAlign='center';g.fillText('41',w/2,88);g.fillText('42',w/2,186)}));
  for(let i=0;i<solids.length;i++)if(Math.hypot(solids[i][0]-x,solids[i][1]-y)<4.5)solids.splice(i--,1);for(let a=-3.7;a<=3.7;a+=1.2)solids.push(Q(a))}
 { // kindergarten: eaves, four street dormers, long garden dormer, chimney, canopy (all from the 1990 aerial photo), low street wall, sandpit
  const o=[215.03,1181.03],u=[.887,-.4625],q=[-.4625,-.887],r=Math.atan2(u[1],u[0]),z0=34.72-B0,ev=42.56-B0,Q=(t,d)=>[o[0]+u[0]*t+q[0]*d,o[1]+u[1]*t+q[1]*d],sl=d=>ev+.735*Math.min(d,12.27-d),BR=0x5d4a3d;
  if(!BL.has('s962')){for(const d of[-.16,12.43])box(...Q(15.8,d),ev-.02,32.3,.42,.26,r,BR,'plas');for(const t of[-.16,31.76])box(...Q(t,6.13),ev-.02,.42,12.6,.26,r,BR,'plas');
  for(const t of[8.6,12.9,18.7,23.1]){box(...Q(t,3.3),sl(2.3)+.5,1.35,2,1.3,r,0x6e3d30,'plas');box(...Q(t,3.15),sl(2.3)+1.2,1.65,2.5,.1,r,0xb9b5a8,'conc');box(...Q(t,2.28),sl(2.3)+.62,1.0,.06,.85,r,0xe4e1d8,'paint');for(const k of[-.23,.23])box(...Q(t+k,2.24),sl(2.3)+.62,.38,.04,.7,r,0x20262a,'paint')}
  box(...Q(10.8,4.9),sl(4.9)+.9,.75,.75,2.6,r,0xffffff,'brick');
  box(...Q(15.2,8.9),sl(10.3)+.75,17,2.9,1.7,r,0x7a6a5c,'plas');box(...Q(15.2,8.95),sl(10.3)+1.66,17.5,3.4,.12,r,0xc6c2b5,'conc');
  for(let i=0;i<9;i++){const t=7.9+i*1.83;box(...Q(t,10.37),sl(10.3)+.85,1.15,.06,.95,r,0xe4e1d8,'paint');for(const k of[-.27,.27])box(...Q(t+k,10.41),sl(10.3)+.85,.46,.04,.8,r,0x20262a,'paint')}
  box(...Q(15.8,13.2),z0+3.45,4.6,2,.18,r,0xaaa69a,'conc');for(const k of[-2,2])cyl(...Q(15.8+k,14),z0+1.7,.09,3.4,0x5e5a50)}
  {const a=[219.3,1186.6],c=[262.0,1165.2],L=Math.hypot(c[0]-a[0],c[1]-a[1]),e=[(c[0]-a[0])/L,(c[1]-a[1])/L],w=Math.atan2(e[1],e[0]);for(let t=1.25;t<L;t+=2.5){if(Math.abs(t-11)<1.3)continue;const x=a[0]+e[0]*t,y=a[1]+e[1]*t,z=gz(x,y);box(x,y,z+.45,2.5,.24,1.1,w,0xb9ae9a,'plas');box(x,y,z+1.03,2.54,.32,.08,w,0x8d877b,'conc');solids.push([x,y])}}
  {const c=[203,1143],z=gz(...c);for(const[i,j,a,b]of[[0,2.6,5.4,.25],[0,-2.6,5.4,.25],[2.6,0,.25,5.4],[-2.6,0,.25,5.4]])box(c[0]+u[0]*i-q[0]*j,c[1]+u[1]*i-q[1]*j,z+.14,a,b,.34,r,0xb5b0a4,'conc');box(...c,z+.06,5,5,.12,r,0xc9b58a,'plas')}}
 { // street name signs on the corners (names from the 1990 street list; position and look assumed)
  const dd=(E,x,y)=>Math.min(...E.map(e=>Math.hypot(e.p[0]-x,e.p[1]-y))),q=k=>SI.find(s=>s.k===k),tex=t=>cv(1024,190,(g,w,h)=>{g.fillStyle='#eceae0';g.fillRect(0,0,w,h);g.strokeStyle='#1a1a1a';g.lineWidth=8;g.strokeRect(10,10,w-20,h-20);g.fillStyle='#161616';g.font=`bold ${h*.6}px ${F}`;g.textAlign='center';g.textBaseline='middle';g.fillText(t,w/2,h/2+6,w-70)});
  const post=(c,A,an,B,bn)=>{ // c = junction; A, B = the two streets with their names
   const a=A.reduce((m,e)=>Math.hypot(e.p[0]-c[0],e.p[1]-c[1])<Math.hypot(m.p[0]-c[0],m.p[1]-c[1])?e:m),b=B.reduce((m,e)=>Math.abs(Math.hypot(e.p[0]-c[0],e.p[1]-c[1])-12)<Math.abs(Math.hypot(m.p[0]-c[0],m.p[1]-c[1])-12)?e:m);
   let best,s=1e9;for(let i=-90;i<=90;i++)for(let j=-90;j<=90;j++){const x=c[0]+i*.15,y=c[1]+j*.15,da=dd(A,x,y),db=dd(B,x,y);if(da<4.6||db<3.5)continue;const v=da+db;if(v<s){s=v;best=[x,y]}}
   if(!best)return;const[x,y]=best,z=a.zc+.15;cyl(x,y,z+1.6,.07,3.2,0x8b8e89);[[a.n,an,3.02],[b.n,bn,2.72]].forEach(([n,t,h])=>{const T=tex(t);box(x,y,z+h,1.5,.03,.29,Math.atan2(-n[0],n[1]),0xd8d6cc,'paint');for(const k of[-1,1])pl(x+n[0]*.05*k,y+n[1]*.05*k,z+h,1.48,.275,n[0]*k,n[1]*k,T)})};
  const K=q('Krachtstrasse').E,FJ=q('Friedrich-Junge-Strasse').E,BE=q('Bahrfeldtstrasse (east)').E,BW=q('Bahrfeldtstrasse (west)').E;
  post([24,1230],st,'Alt-Stralau',K,'Krachtstraße');post([-136,1413],st,'Alt-Stralau',q('Kynaststrasse').E,'Kynaststraße');post([234,1064],st,'Alt-Stralau',FJ,'Friedrich-Junge-Straße');post([288,1163],BE,'Bahrfeldtstraße',FJ,'Friedrich-Junge-Straße');post([62,1297],K,'Krachtstraße',BW,'Bahrfeldtstraße')}
 { // Engelhardt brewery: gate with lettered beam
  const x=118,y=1403,n=[-.4,-.917],u=[-n[1],n[0]],z=gz(x,y),r=Math.atan2(u[1],u[0]),Q=(a,o=0)=>[x+u[0]*a+n[0]*o,y+u[1]*a+n[1]*o];
  for(const[a,w]of[[6.6,5],[-6.6,5]]){box(...Q(a),z+2.9,w,.9,5.8,r,0xe6d8c0,'brick');box(...Q(a),z+5.9,w+.3,1.2,.2,r,0x6d675d,'conc');solids.push(Q(a),Q(a-1.6),Q(a+1.6))}
  box(...Q(0),z+5.1,8.4,.35,1.3,r,0xb9ab92,'plas');box(...Q(0),z+4.4,8.4,.4,.1,r,0x2c2a27,'iron');
  for(let i=0;i<9;i++)box(...Q(3.9,-.3-i*.38),z+1.9,.05,.05,3.6,r,0x1b1b1a,'iron');
  pl(...Q(0,.2),z+5.12,6.6,1.05,...n,cv(1024,163,(g,w,h)=>{g.fillStyle='#b3a68f';g.fillRect(0,0,w,h);g.fillStyle='#5d1f18';g.font=`bold ${h*.86}px ${F}`;g.textAlign='center';g.textBaseline='middle';g.fillText('ENGELHARDT',w/2,h/2+6,w-40)}))}
 { // sign of the inland shipping house beside the car park
  const{x,y,n}=S.userData.OPEN[1],z=gz(x,y);
  pl(x,y,z+2.5,4.4,2.9,...n,cv(1024,675,(g,w,h)=>{g.clearRect(0,0,w,h);const C='#dfe3e0';g.fillStyle=C;g.beginPath();g.moveTo(70,250);g.lineTo(w-20,400);g.lineTo(w-20,h-8);g.lineTo(70,h-8);g.fill();g.fillStyle='#93b0b6';g.beginPath();g.moveTo(84,268);g.lineTo(w-34,412);g.lineTo(w-34,h-22);g.lineTo(84,h-22);g.fill();g.fillStyle='#3f5b66';g.font=`bold 78px ${F}`;g.fillText('HAUS',120,376);g.fillText('DER',120,464);g.fillText('BINNENSCHIFFAHRT',120,552,780);g.font=`bold 38px ${F}`;g.fillText('ALT-STRALAU 55-58',120,620);g.fillStyle=C;g.beginPath();g.arc(190,125,122,0,7);g.fill();g.fillStyle='#6d9fb4';g.beginPath();g.arc(190,125,104,0,7);g.fill();g.fillStyle='#b5352a';g.beginPath();g.moveTo(140,75);g.lineTo(255,92);g.lineTo(240,165);g.lineTo(150,150);g.fill()}),{cut:1,two:1});
  const u=[-n[1],n[0]],r=Math.atan2(u[1],u[0]);for(const a of[-1.7,0,1.7])box(x+u[0]*a-n[0]*.05,y+u[1]*a-n[1]*.05,z+.7,.07,.07,1.5,r,0xb9b8ad,'paint')}
 { // works badge on the villa
  const f=front('t32',10);if(f)pl(...P(f,-.2,.09),f.z+4.75,1.1,1.1,...f.n,cv(256,256,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='#d9d8d0';g.beginPath();g.moveTo(128,4);g.lineTo(252,128);g.lineTo(128,252);g.lineTo(4,128);g.fill();g.fillStyle='#23303a';g.font=`bold 92px ${F}`;g.textAlign='center';g.textBaseline='middle';g.fillText('WF',128,134)}),{cut:1})}
 { // wire mesh fence on a low concrete kerb
  const t=cv(256,256,(g,w,h)=>{g.clearRect(0,0,w,h);g.strokeStyle='#8b8f8c';g.lineWidth=5;for(let i=-4;i<9;i++){g.beginPath();g.moveTo(i*64,0);g.lineTo(i*64+256,256);g.moveTo(i*64,256);g.lineTo(i*64+256,0);g.stroke()}});t.wrapS=t.wrapT=1000;t.repeat.set(11,7);
  const m=new THREE.InstancedMesh(new THREE.PlaneGeometry(2.62,1.5),M({map:t,side:2,transparent:true,roughness:.5,metalness:.4,depthWrite:false}),Math.max(1,mesh.length)),o=new THREE.Object3D();
  mesh.forEach(([x,y,z,a],i)=>{o.position.copy(V(x,y,z+1.2));o.rotation.y=a;o.updateMatrix();m.setMatrixAt(i,o.matrix);box(x,y,z+.25,2.64,.24,.5,a,0xa8a49a,'conc');box(x-Math.cos(a)*1.3,y-Math.sin(a)*1.3,z+1.1,.07,.07,2.0,a,0x4d5a50,'iron');box(x,y,z+1.95,2.62,.035,.035,a,0x6d726d,'iron')});m.frustumCulled=false;m.name='wire fence';S.add(m)}
}
