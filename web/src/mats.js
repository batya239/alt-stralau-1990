import {AT,A,LITE,KTX,SMALL} from './base.js';import * as KT from './ktx.js';import * as THREE from 'three';
const L=new THREE.TextureLoader(),sizes=await(await fetch(AT+'/ph/sizes.json')).json();export const time={value:0};
const NO=`float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}`;
export {NO};
// every file is loaded once; materials get light copies that share the picture
const base={},first=(id,n)=>{const k=id+'/'+n;if(base[k])return base[k];const c=[],t=KTX?KT.load(SMALL(`/ph/${k}.jpg`)||A(`/ph/${k}.jpg`),c,()=>{base[k].done=1}):L.load(A(`/ph/${k}.jpg`),()=>{for(const q of c)q.needsUpdate=true;base[k].done=1});if(SMALL(`/ph/${k}.jpg`))KT.want(A(`/ph/${k}.jpg`),{*[Symbol.iterator](){yield t;yield*c}});return base[k]={t,c}};
const one=(id,n,srgb,s,rot=0)=>{const B=first(id,n),t=B.t.clone();B.c.push(t);if(!B.done)t.version=0;else if(KTX)KT.fill(t,B.t);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(1/s,1/s);t.rotation=rot;t.anisotropy=LITE?4:16;t.userData.mimeType='image/jpeg';if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t};
export function weather(m,{box=false,amt=1,slab=0}={}){m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;').replace('#include <uv_vertex>',`#include <uv_vertex>
${box?`#ifdef USE_INSTANCING
{vec3 sc=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz)),lp=position*sc,an=abs(normal);vec2 q=an.y>.5?lp.xz:an.x>.5?lp.zy:lp.xy;if(sc.y>2.*max(sc.x,sc.z))q=q.yx;q+=vec2(instanceMatrix[3].x+instanceMatrix[3].z,instanceMatrix[3].y)*.73;
#ifdef USE_MAP
vMapUv=(mapTransform*vec3(q,1.)).xy;
#endif
#ifdef USE_NORMALMAP
vNormalMapUv=(normalMapTransform*vec3(q,1.)).xy;
#endif
#ifdef USE_ROUGHNESSMAP
vRoughnessMapUv=(roughnessMapTransform*vec3(q,1.)).xy;
#endif
}
#endif`:''}`).replace('#include <project_vertex>',`#include <project_vertex>
{vec4 w=vec4(transformed,1.);
#ifdef USE_INSTANCING
w=instanceMatrix*w;
#endif
vW=(modelMatrix*w).xyz;}`);
s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vW;${NO}`).replace('#include <map_fragment>',`#include <map_fragment>
{float a=n2(vW.xz*.21+vW.y*.19)*.6+n2(vW.xz*.9+vW.y*.7+7.)*.4,b=n2(vec2((vW.x+vW.z*.8)*2.3,vW.y*.16));diffuseColor.rgb*=mix(1.,mix(.66,1.18,a)*mix(.8,1.1,b),${amt.toFixed(2)});${slab?`vec2 q=vMapUv*${slab.toFixed(3)};q.y+=.0;float id=floor(q.y/1.02);vec2 e=vec2(min(q.x,1.5-q.x),min(fract(q.y/1.02),1.-fract(q.y/1.02))*1.02);float w=max(.012,length(fwidth(q))*.7),j=smoothstep(0.,w,min(e.x,e.y));diffuseColor.rgb*=mix(mix(.35,.8,smoothstep(.012,.05,w)),1.,j)*mix(.78,1.16,h2(vec2(id,3.7)));`:''}}`)};m.customProgramCacheKey=()=>'w'+box+amt+slab;return m}
export function ph(id,{size=1,color=0xffffff,rot=0,rough=1,nor=1,side=0,box=false,amt=1,metal=0,slab=0}={}){const s=sizes[id]*size;return weather(new THREE.MeshStandardMaterial({map:one(id,'diff',1,s,rot),normalMap:one(id,'nor',0,s,rot),roughnessMap:one(id,'arm',0,s,rot),normalScale:new THREE.Vector2(nor,nor),color,roughness:rough,metalness:metal,side}),{box,amt,slab:slab?s:0})}
export const raw=(id,n,srgb,s)=>one(id,n,srgb,s??sizes[id]);
export const boost=(r,g=r,b=r)=>new THREE.Color(r,g,b);
