import {AT,A,LITE} from './base.js';// Photo facades: tiles cut from scans and photos, with relief (parallax), sun self-shadow and glass.
import * as THREE from 'three';
import {NO} from './mats.js';
const L=new THREE.TextureLoader();export const F=await(await fetch(AT+'/fac/fac.json')).json(),sunV={value:new THREE.Vector3(0,1,0)};
const one=(n,srgb)=>{const t=L.load(A('/fac/'+n));t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=LITE?4:16;if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.userData.mimeType='image/jpeg';return t};
const cache=new Map();
export function facade(name,tint=0xffffff){const key=name+tint;if(cache.has(key))return cache.get(key);
 const m=new THREE.MeshStandardMaterial({map:one(name+'_c.jpg',1),normalMap:one(name+'_n.jpg'),roughnessMap:one(name+'_h.png'),roughness:1,metalness:0,color:tint,side:2,envMapIntensity:1.1});m.name='facade '+name;
 m.onBeforeCompile=s=>{s.uniforms.uSun=sunV;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
 s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vW;uniform vec3 uSun;${NO}`).replace('#include <roughnessmap_pars_fragment>','#include <roughnessmap_pars_fragment>\nfloat fd(vec2 u,vec2 gx,vec2 gy){return textureGrad(roughnessMap,u,gx,gy).r*.5;}').replace('#include <map_fragment>',`
vec2 fu=vMapUv,gx=dFdx(vMapUv),gy=dFdy(vMapUv);float fsh=1.,fz=0.;
{vec3 p=vW,q0=dFdx(p),q1=dFdy(p),n=normalize(cross(q0,q1)),e=normalize(cameraPosition-p);if(dot(n,e)<0.)n=-n;float det=gx.x*gy.y-gx.y*gy.x;vec3 T=(q0*gy.y-q1*gx.y)/det,B=(q1*gx.x-q0*gy.x)/det;float ds=length(cameraPosition-p),kf=1.-smoothstep(70.,110.,ds);
if(kf>0.&&abs(det)>1e-14){float c=max(dot(n,e),.12);vec3 mv=-e/c;vec2 st=vec2(dot(mv,T)/dot(T,T),dot(mv,B)/dot(B,B))*kf;float z=0.,h=fd(fu,gx,gy),zs=.5/24.;vec2 u=fu;for(int i=0;i<24;i++){if(z>=h)break;z+=zs;u=fu+st*z;h=fd(u,gx,gy);}float a=z-zs,b=z;for(int i=0;i<4;i++){float md=(a+b)*.5;if(fd(fu+st*md,gx,gy)>md)a=md;else b=md;}fz=b;fu=fu+st*b;
float sc=dot(n,uSun);if(sc>.02&&fz>.01){vec3 sv=uSun/max(sc,.15);vec2 su=vec2(dot(sv,T)/dot(T,T),dot(sv,B)/dot(B,B));for(int i=1;i<=8;i++){float zz=fz*(1.-float(i)/9.);if(fd(fu+su*(fz-zz),gx,gy)<zz-.008){fsh=0.;break;}}}}}
vec4 sampledDiffuseColor=textureGrad(map,fu,gx,gy);
diffuseColor*=sampledDiffuseColor;
{float g=n2(vW.xz*.35+vW.y*.2),r=n2(vec2((vW.x+vW.z)*1.7,vW.y*.12));diffuseColor.rgb*=mix(.8,1.12,g)*mix(.82,1.06,r);diffuseColor.rgb*=mix(1.,.72,smoothstep(.0,.5,fz)*.6);}`)
 .replace('#include <roughnessmap_fragment>','float roughnessFactor=textureGrad(roughnessMap,fu,gx,gy).g;')
 .replace('#include <normal_fragment_maps>','vec3 mapN=textureGrad(normalMap,fu,gx,gy).xyz*2.-1.;normal=normalize(tbn*mapN);')
 .replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.directDiffuse*=mix(.06,1.,fsh);reflectedLight.directSpecular*=fsh;')};
 cache.set(key,m);return m}
