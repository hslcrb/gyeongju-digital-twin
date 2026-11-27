import {Box3,DirectionalLight,HemisphereLight,Mesh,PerspectiveCamera,SRGBColorSpace,Scene,Vector3,WebGLRenderer} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createPairedModelLod} from '../../src/paired-model-lod.ts';
const p=(near:number,variation:number,band:number,far:number)=>({near,variation,band,far});
const configs={
  'danseok-hill-wood-edge.glb': ['DanseokRidge',(k:string)=>p(k.startsWith('single_3_')?.034:.057,26,.006,5)],
  'bomun-north-verge.glb': ['BomunNorthCanopy',()=>p(.048,36,.006,Infinity)],
  'bomun-woodland.glb': ['BomunWoodlandPine',()=>p(.048,36,.006,.65)],
  'bukcheon-flower-verge.glb': ['BukFlower',()=>p(.013,11,.0025,2.4)],
  'gwanseong-pine-edge.glb': ['GwanseongPine',()=>p(.053,36,.006,.72)],
  'oreung-exterior.glb': ['OreungPine',()=>p(.061,36,.006,.81)],
  'hwangseong-park-woodland.glb': ['Hwangseong',(k:string)=>k.includes('tuft')?p(.026,29,.006,.17):p(.052,29,.006,.78)],
  'samneung-exterior.glb': ['SamneungPine',()=>p(.048,36,.006,.68)],
  'toham-woody-slope.glb': ['TohamCover',()=>p(.021,13,.0035,2)],
  'seocheon-left-bank.glb': ['SeocheonPlant',(k:string)=>k.includes('reed')?p(.032,29,.006,.32):p(.052,29,.006,.66)]
} as const;
type AssetName=keyof typeof configs;
const renderer=new WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(1);renderer.setClearColor(0xb8c9de);renderer.outputColorSpace=SRGBColorSpace;
document.body.append(renderer.domElement);
const gl=renderer.getContext(), loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const light=(s:Scene)=>{
 const sun=new DirectionalLight(0xffecd0,2.2);sun.position.set(-1,2,1);
 s.add(sun,new HemisphereLight(0xe2efff,0x8c805c,2));
};
const pixels=()=>{const b=new Uint8Array(gl.drawingBufferWidth*gl.drawingBufferHeight*4);gl.readPixels(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight,gl.RGBA,gl.UNSIGNED_BYTE,b);return b;};
function diff(a:Uint8Array,b:Uint8Array){let max=0,n=0,changed=0;for(let i=0;i<a.length;i+=4){const d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));max=Math.max(max,d);n+=+(d>3);changed+=+(d>0);}return {max,n,changed,pixels:a.length/4};}
async function fixture(asset:AssetName){
 const [prefix,profile]=configs[asset], test=new RegExp('^'+prefix+'(Near|Far)_(.*)$');
 const {scene:raw}=await loader.loadAsync('/assets/'+asset);
 const points:Vector3[]=[];
 raw.traverse(n=>{if(n instanceof Mesh&&n.name.startsWith(prefix+'Near_single_'))points.push(n.getWorldPosition(new Vector3()));});
 if(!points.length)raw.traverse(n=>{if(n instanceof Mesh&&n.name.startsWith(prefix+'Near_'))points.push(n.getWorldPosition(new Vector3()));});
 const at=points[Math.floor(points.length/2)]??new Box3().setFromObject(raw).getCenter(new Vector3());
 const direction=new Vector3(.76,.30,.64).normalize();
 const states=[false,true].map(instances=>{
  const root=raw.clone(true),scene=new Scene();
  if(asset==='danseok-hill-wood-edge.glb')root.traverse(n=>{if(n instanceof Mesh){n.castShadow=/^DanseokRidge/.test(n.name);n.receiveShadow=true;}});
  scene.add(root);light(scene);const lod=createPairedModelLod(test,profile,{instances});lod.install(root);
  return {scene,root,lod};
 });
 const camera=new PerspectiveCamera(56,1,.0003,30);
 function set(w:number,h:number,d:number,dx=0){
  renderer.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();
  camera.position.copy(at).addScaledVector(direction,d);camera.position.x+=dx;camera.lookAt(at);camera.updateMatrixWorld(true);
 }
 function draw(i:number){
  const st=states[i],start=performance.now(),logical=st.lod.update(camera);
  renderer.render(st.scene,camera);gl.finish();
  return {ms:performance.now()-start,logical,calls:renderer.info.render.calls,faces:renderer.info.render.triangles,
    batches:st.root.children.filter(n=>n.name.startsWith('PairedDrawBatch:')).length};
 }
 return {set,draw,base:profile('').near};
}
export const measure=async(asset:AssetName)=>{
 const f=await fixture(asset),result=[];
 for(const [w,h] of [[390,300],[900,520]])for(const [label,d] of ([['near',f.base*.55],['blend',f.base+.010],['far',f.base+.052]] as const)){
  f.set(w,h,d);for(let n=0;n<4;n++){f.draw(0);f.draw(1);}
  const a=f.draw(0),px=pixels(), b=f.draw(1), delta=diff(px,pixels());
  const times:number[][]=[[],[]];
  for(let n=0;n<11;n++){
   f.set(w,h,d,Math.sin(n*2)*.002);
   for(const i of n%2?[1,0]:[0,1])times[i].push(f.draw(i).ms);
  }
  result.push({label,w,h,a,b,delta,times});
 }
 return result;
};
export const capture=async(asset:AssetName,mode:0|1,w:number,h:number)=>{const f=await fixture(asset);f.set(w,h,f.base+.010);return f.draw(mode);};
const assets=Object.keys(configs);

Object.assign(window,{measure,capture,assets});
