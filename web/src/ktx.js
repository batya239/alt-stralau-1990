// GPU-compressed textures (KTX2). They stay compressed in graphics memory: a quarter or an eighth of the size of an unpacked JPG
import * as THREE from 'three';import {KTX2Loader} from 'three/examples/jsm/loaders/KTX2Loader.js';import {AT,LITE} from './base.js';
// Safari (and every iPhone browser) crashes while uploading ETC2, the format normally chosen for the small files. The unpacker can turn them into ASTC, which works
const SAFARI=/AppleWebKit/.test(navigator.userAgent)&&!/Chrome\/|Chromium\//.test(navigator.userAgent);
function onlyASTC(L){if(!L.workerConfig.astcSupported)return;const t=KTX2Loader.BasisWorker.toString(),n=t.replace(/(astcSupported["'`],\s*basisFormat:\s*\[\s*)([\w$]+)\.(UASTC\w*)/,'$1$2.ETC1S,$2.$3');if(n===t)return console.error('ktx2: could not switch to ASTC');KTX2Loader.BasisWorker={toString:()=>n};for(const k of['etc1','etc2','bptc','dxt','pvrtc'])L.workerConfig[k+'Supported']=false}
let L;export const init=async R=>{L=new KTX2Loader().setTranscoderPath(AT+'/basis/').setWorkerLimit(LITE?2:6);L.detectSupport(R);if(SAFARI)onlyASTC(L)};
export const loader=()=>L;
// with ?stream every texture starts small; sharpen() swaps in the full files later, a few at a time
const Q=[],ALL=[];
export const swap=(url,also)=>new Promise(r=>L.load(url,q=>{for(const x of also){x.dispose();fill(x,q)}r()},undefined,e=>{console.error('ktx2',url,e);r()}));
export const want=(full,list)=>Q.push([full,list]);
export async function sharpen(n=3){await Promise.all(Array.from({length:n},async()=>{while(Q.length){const[u,l]=Q.shift();await swap(u,l);await new Promise(r=>setTimeout(r,30))}}))}
// returns a texture at once and fills it, and its later copies in `also`, when the file is there
export function load(url,also=[],done=()=>{}){const t=new THREE.CompressedTexture([],4,4),M=THREE.DefaultLoadingManager,k=url+'#unpack';t.version=0;ALL.push([t,also]);M.itemStart(k);
 L.load(url,q=>{for(const x of[t,...also])fill(x,q);done();M.itemEnd(k)},undefined,e=>{console.error('ktx2',url,e);M.itemEnd(k)});return t}
export function fill(x,q){x.source=q.source;x.mipmaps=q.mipmaps;x.format=q.format;x.type=q.type;x.minFilter=THREE.LinearMipmapLinearFilter;x.magFilter=THREE.LinearFilter;x.generateMipmaps=false;x.flipY=false;x.needsUpdate=true}
// the graphics card has its own copy by now: give back the one in main memory. Textures not sent yet keep theirs
export function free(R,S){const by=new Map(),add=t=>{if(t?.isCompressedTexture&&t.mipmaps?.length)(by.get(t.mipmaps)||by.set(t.mipmaps,new Set()).get(t.mipmaps)).add(t)};for(const[t,l]of ALL)for(const x of l.length?l:[t])add(x);S.traverse(o=>{for(const m of[].concat(o.material||[]))for(const k in m)add(m[k])});
 let n=0;for(const[M,T]of by)if([...T].every(t=>R.properties.get(t).__webglInit))for(const m of M)if(m.data){n+=m.data.byteLength;m.data=null}return n}
