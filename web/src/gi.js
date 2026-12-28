import {AT,A,LITE,STREAM} from './base.js';// Pre-computed bounced light: a probe grid (SH L1) replaces the uniform sky ambient on every standard material.
import * as THREE from 'three';
const small=STREAM?AT+'/lite':null,get=async f=>{const J=await(await fetch(f('/gi.json'))).json(),B=new Uint16Array(await(await fetch(f('/gi.bin'))).arrayBuffer()),n=J.nx*J.nz*J.nl*4;return[J,[0,1,2].map(i=>{const t=new THREE.Data3DTexture(B.subarray(i*n,(i+1)*n),J.nx,J.nz,J.nl);t.format=THREE.RGBAFormat;t.type=THREE.HalfFloatType;t.minFilter=t.magFilter=THREE.LinearFilter;t.wrapS=t.wrapT=t.wrapR=THREE.ClampToEdgeWrapping;t.unpackAlignment=1;t.needsUpdate=true;return t})]};
const[J,T]=await get(small?p=>small+p:A);
export async function finer(){if(!small)return;const[,N]=await get(A);['giR','giG','giB'].forEach((k,i)=>{U[k].value.dispose();U[k].value=N[i]})}
export const U={giR:{value:T[0]},giG:{value:T[1]},giB:{value:T[2]},giK:{value:1}};const o=J.open.map(r=>r.map(v=>v.toFixed(4)));
THREE.ShaderChunk.envmap_physical_pars_fragment=`#ifdef USE_GI
uniform highp sampler3D giR,giG,giB;uniform float giK;vec4 giS[3];bool giDone=false;
void giLoad(vec3 wn){if(giDone)return;giDone=true;vec3 p=cameraPosition+((vec4(-vViewPosition,0.)*viewMatrix).xyz)+wn*1.1;vec3 q=vec3((p.x-(${J.e0.toFixed(1)}))/${(J.s*J.nx).toFixed(1)},(p.z+${J.n1.toFixed(1)})/${(J.s*J.nz).toFixed(1)},(log(max(p.y+1.9,.4)/1.6)/log(1.62)+.5)/${J.nl.toFixed(1)});float e=smoothstep(0.,.04,min(min(q.x,1.-q.x),min(q.y,1.-q.y)));giS[0]=mix(vec4(${o.map(r=>r[0]).join()}),texture(giR,q),e);giS[1]=mix(vec4(${o.map(r=>r[1]).join()}),texture(giG,q),e);giS[2]=mix(vec4(${o.map(r=>r[2]).join()}),texture(giB,q),e);}
vec3 giE(vec3 w){vec4 v=vec4(1.,w);return max(vec3(dot(giS[0],v),dot(giS[1],v),dot(giS[2],v)),0.);}
#endif
`+THREE.ShaderChunk.envmap_physical_pars_fragment.replace(/(vec3 getIBLRadiance\([^{]*\{)/,'$1\n#ifdef GI_LEAF\nreturn vec3(0.);\n#endif\n').replace('vec3 getIBLIrradiance( const in vec3 normal ) {',`vec3 getIBLIrradiance( const in vec3 normal ) {
#ifdef USE_GI
{vec3 w=inverseTransformDirection(normal,viewMatrix);giLoad(w);return giE(w)*giK*envMapIntensity/0.95;}
#endif`).replace(/(vec3 getIBLRadiance\([^{]*\{[\s\S]*?)return envMapColor\.rgb \* envMapIntensity;/,`$1
#ifdef USE_GI
{vec3 w=inverseTransformDirection(reflect(-viewDir,normal),viewMatrix);giLoad(inverseTransformDirection(normal,viewMatrix));vec3 o=max(vec3(${o[0].join()})+vec3(${o[1].join()})*w.x+vec3(${o[2].join()})*w.y+vec3(${o[3].join()})*w.z,.05);return envMapColor.rgb*envMapIntensity*clamp(giE(w)/o,0.,1.);}
#endif
return envMapColor.rgb * envMapIntensity;`);
// haze: exponential, brighter and warmer towards the sun
THREE.ShaderChunk.fog_fragment=`#ifdef USE_FOG
float fogD=max(vFogDepth-12.,0.)*mix(1.,.38,clamp(cameraPosition.y/120.,0.,1.)),fogFactor=1.-exp(-fogD*.00042-fogD*fogD*5.5e-8);vec3 fogC=fogColor;
#ifdef STANDARD
{vec3 vd=(vec4(-normalize(vViewPosition),0.)*viewMatrix).xyz;float s=max(dot(vd,vec3(SUNDIR)),0.);fogC=mix(fogColor*.8,vec3(1.35,1.02,.66),pow(s,5.)*.8);fogFactor=clamp(fogFactor*(1.+1.6*pow(s,4.)),0.,1.);}
#endif
gl_FragColor.rgb=mix(gl_FragColor.rgb,fogC,fogFactor);
#endif`;
export function sun(d){THREE.ShaderChunk.fog_fragment=THREE.ShaderChunk.fog_fragment.replace('SUNDIR',d.toArray().map(v=>v.toFixed(4)).join())}
const seen=new WeakSet();
export function lit(root){root.traverse(q=>{for(const m of[].concat(q.material||[]))if(m.isMeshStandardMaterial&&!seen.has(m)){seen.add(m);const f=m.onBeforeCompile,k=(Object.hasOwn(m,'customProgramCacheKey')?m.customProgramCacheKey():f.toString())+'gi';m.defines={...m.defines,USE_GI:''};m.onBeforeCompile=function(s,r){Object.assign(s.uniforms,U);f.call(this,s,r)};m.customProgramCacheKey=()=>k;m.needsUpdate=true}})}
