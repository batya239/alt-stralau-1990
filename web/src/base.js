// the folder the site is served from: '' at the root of a domain, '/alt-stralau-1990' on batya239.io (set by vite --base)
export const AT=import.meta.env.BASE_URL.replace(/\/$/,'');
// phones and tablets get the light version: small files (public/lite, made by pipeline/lite.py), merged houses, fewer trees, simpler effects. ?mobile=1 or ?mobile=0 overrides it
const q=new URLSearchParams(location.search).get('mobile'),UA=navigator.userAgent;
export const LITE=q!==null?q!=='0':/iPhone|iPod|iPad|Android/.test(UA)||(/Macintosh/.test(UA)&&navigator.maxTouchPoints>1);
// textures stay compressed on the graphics card (public/k, made by pipeline/ktx.py), house parts are joined, and what is far away arrives while you walk.
// ?full loads the original files and separate parts at once: the export needs them. ?hold stops after the first view (used by loadlist.mjs)
const P=new URLSearchParams(location.search);export const FULL=P.has('full')&&!LITE,HOLD=P.has('hold'),KTX=!FULL,MERGE=!FULL,STREAM=!FULL;
const packed=p=>KTX&&(/^\/(ground|aerial1990)\.jpg|^\/ph\/(?!m\/)[^/]+\/.*jpg|^\/ph\/m\/.*gltf|^\/models\/[^/]+glb/.test(p))&&!/kracht|golf|kadett/.test(p);
export const SMALL=p=>STREAM&&KTX&&!LITE&&packed(p)&&/jpg$/.test(p)?AT+'/lite/k'+p.replace(/jpg$/,'ktx2'):null;
export const A=p=>packed(p)?AT+(LITE?'/lite':'')+'/k'+p.replace(/jpg$/,'ktx2').replace(/gltf$/,'glb'):AT+(LITE&&/^\/(ph\/(?!sizes)|fac\/(?!fac\.json)|gi\.|ground|aerial|models\/(?!b\/|kracht))/.test(p)?'/lite'+p.replace(/gltf$/,'glb'):p);
