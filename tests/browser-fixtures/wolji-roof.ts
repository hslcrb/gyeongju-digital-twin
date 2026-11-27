import {Color,Scene,PerspectiveCamera,Vector3,WebGLRenderer,DirectionalLight,HemisphereLight,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const canvas=document.querySelector<HTMLCanvasElement>('canvas')!;
const r=new WebGLRenderer({canvas,antialias:true,logarithmicDepthBuffer:true,preserveDrawingBuffer:true});
r.setSize(1062,452);
const L=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const design=(await (await fetch('/data/donggung-wolji-layout.odbl.json')).json()) as {pavilions:{key:string;angle:number;center:[number,number];long:number;wide:number}[]};
const p=design.pavilions.find(p=>p.key==='Middle')!;
export const runWoljiProof=async (urls:string[])=>{
 const source=await Promise.all(urls.map(url=>L.loadAsync(url)));
 const top=new Box3().setFromObject(source[0].scene.getObjectByName('Wolji_Middle_HippedRoof')!).max.y;
 const a=p.angle,[x,y]=p.center,ca=Math.cos(a),sa=Math.sin(a),cam=new PerspectiveCamera(42,1062/452,.0008,300);
 const local=(u:number,v:number,w:number)=>new Vector3((x+u*ca-v*sa)*.001,top+w*.001,-(y+u*sa+v*ca)*.001);
 cam.position.copy(local(-p.long*.78,p.wide*.26,5.2));cam.lookAt(local(-p.long*.21,0,-.58));
 const captures=[];
 for(const item of source){
  const s=new Scene();s.background=new Color(0x99afba);s.add(item.scene);
  const sun=new DirectionalLight(0xfff0d9,2.1);sun.position.set(.1,.25,.08);s.add(sun,new HemisphereLight(0xb6c6dd,0x535449,1.6));
  r.render(s,cam);
  captures.push({calls:r.info.render.calls,triangles:r.info.render.triangles,canvas:canvas.toDataURL('image/jpeg',.95).split(',')[1]});
 }
 return {mode:'native',MSAA:r.getContext().getParameter(r.getContext().SAMPLES),captures};
};

Object.assign(window,{runWoljiProof});
