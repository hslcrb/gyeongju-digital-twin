import {Mesh,Color,Scene,WebGLRenderer,PerspectiveCamera,HemisphereLight,DirectionalLight,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
try{
 const get=async (url:string)=>{const r=await fetch(url);if(!r.ok)throw Error(url+': HTTP '+r.status);return r;};
 const metrics=(await (await get('/data/sorabol-cultural-hall-exterior-metrics.json')).json()) as {centerXYM:[number,number];frontWorldUnit:[number,number];visualBaseM:number;focusNode:string};
 const mask=(await (await get('/data/sorabol-proxy-triangles.json')).json()) as {cityDetailSha256:string;trianglesByMesh:Record<string,number[]>};
 const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 const src=await (await get('/assets/city-detail.glb')).arrayBuffer();
 const {scene:city}=await loader.parseAsync(src,'');
 const {scene:hall}=await loader.parseAsync(await(await get('/assets/sorabol-cultural-hall-exterior.glb')).arrayBuffer(),'');
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',src)),n=>n.toString(16).padStart(2,'0')).join('');
 if(sha!==mask.cityDetailSha256)throw Error('Wrong city-detail build');
 let drop=0;
 for(const [key,faces] of Object.entries(mask.trianglesByMesh)){
   const item=city.getObjectByName(key);if(!(item instanceof Mesh)||!item.geometry.index)throw Error('Missing indexed mesh '+key);const index=item.geometry.index;
   const ff=new Set(faces),ret=Array.from(index.array).filter((_,i)=>!ff.has(Math.floor(i/3)));
   item.geometry.setIndex(ret);drop+=faces.length;
 }
 const scene=new Scene();scene.background=new Color('#c9d4db');scene.add(city,hall);
 const sky=new HemisphereLight('#f3f7ff','#897565',2.05);scene.add(sky);
 const sun=new DirectionalLight('#fff0d3',2.0);sun.position.set(-.5,.47,.08);scene.add(sun);
 const gfx=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
 gfx.setPixelRatio(1);gfx.setSize(innerWidth,innerHeight);document.body.append(gfx.domElement);
 const [e,n]=metrics.centerXYM,[fx,fy]=metrics.frontWorldUnit;
 const t=new Vector3(e*.001,(metrics.visualBaseM+5.5)*.001,-n*.001);
 const w=innerWidth<600?126:67;
 const c=new PerspectiveCamera(innerWidth<600?60:43,innerWidth/innerHeight,.0002,4.0);
 c.position.copy(t).add(new Vector3(fx*w*.001+fy*.012,.020,-fy*w*.001+fx*.012));
 c.lookAt(t);gfx.render(scene,c);
 const f=hall.getObjectByName(metrics.focusNode)!;
 document.querySelector<HTMLElement>('#result')!.textContent='서라벌문화회관 정면';
 Object.assign(window,{__sorabolQA:{ok:!!f,drop,meshes:f.children.length,drawCalls:gfx.info.render.calls,width:gfx.domElement.width,height:gfx.domElement.height}});
}catch(ex){document.querySelector<HTMLElement>('#result')!.textContent=String(ex);Object.assign(window,{__sorabolQA:{error:String(ex)}});}
