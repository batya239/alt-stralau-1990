import {defineConfig,loadEnv} from 'vite';import {fileURLToPath} from 'url';
// The contact details on impressum.html are not in the repository. They come from web/.env.local or from the build settings at Cloudflare
const here=n=>fileURLToPath(new URL(n,import.meta.url)),KEYS=['IMPRINT_NAME','IMPRINT_STREET','IMPRINT_CITY','IMPRINT_EMAIL'];
export default defineConfig(({mode})=>{const env=loadEnv(mode,here('.'),'IMPRINT_'),gone=KEYS.filter(k=>!env[k]?.trim());
 if(gone.length&&process.env.NEED_IMPRINT)throw Error('Impressum: '+gone.join(', ')+' not set. See "Put it online" in README.md');
 const esc=s=>s.replace(/[&<>"]/g,c=>`&#${c.charCodeAt(0)};`);
 return{build:{rollupOptions:{input:[here('index.html'),here('impressum.html')]}},plugins:[{name:'imprint',transformIndexHtml:h=>h.replace(/\{\{(IMPRINT_\w+)\}\}/g,(_,k)=>esc(env[k]?.trim()||'(not set)'))}]}});
