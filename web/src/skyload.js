// worker: reads the detailed sky and prepares it away from the picture, so walking does not stop. Same steps as sky() in main.js
import {RGBELoader} from 'three/examples/jsm/loaders/RGBELoader.js';import {FloatType,DataUtils} from 'three';
onmessage=async({data:{u,ts,c}})=>{try{const r=await fetch(u);if(!r.ok)throw Error(r.status);const{data:d,width:w,height:h}=new RGBELoader().setDataType(FloatType).parse(await r.arrayBuffer());let m=-1,k=0;for(let i=0;i<d.length;i+=4){const v=d[i]+d[i+1]+d[i+2];if(v>m){m=v;k=i/4}}
 const phi=((k%w+.5)/w-.5)*2*Math.PI-ts,H=new Uint16Array(d.length);for(let j=0;j<h;j++){const f=j<Math.floor(h*.47)?0:Math.min(1,Math.max(0,(j/h-.47)/.025));for(let i=0;i<w;i++){const q=(j*w+i)*4;for(let a=0;a<3;a++){let v=Math.min(60,d[q+a]*(a===0?1.03:a===1?.955:1));v+=(c[a]/.62-v)*f;H[q+a]=DataUtils.toHalfFloat(v)}H[q+3]=15360}}
 postMessage({H,w,h,phi},[H.buffer])}catch(e){postMessage({e:String(e)})}};
