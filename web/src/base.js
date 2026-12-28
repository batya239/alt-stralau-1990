// the folder the site is served from: '' at the root of a domain, '/alt-stralau-1990' on batya239.io (set by vite --base)
export const AT=import.meta.env.BASE_URL.replace(/\/$/,'');
// phones and tablets get the light version: small files (public/lite, made by pipeline/lite.py), merged houses, fewer trees, simpler effects. ?mobile=1 or ?mobile=0 overrides it
const q=new URLSearchParams(location.search).get('mobile'),UA=navigator.userAgent;
export const LITE=q!==null?q!=='0':/iPhone|iPod|iPad|Android/.test(UA)||(/Macintosh/.test(UA)&&navigator.maxTouchPoints>1);
export const A=p=>AT+(LITE&&/^\/(ph\/(?!sizes)|fac\/(?!fac\.json)|gi\.|ground|aerial|models\/(?!b\/|kracht))/.test(p)?'/lite'+p.replace(/gltf$/,'glb'):p);
