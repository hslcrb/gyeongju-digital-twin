import {InstancedMesh,type Object3D,Box3,BoxGeometry,Color,DirectionalLight,Group,HemisphereLight,Matrix4,Mesh,MeshLambertMaterial,PerspectiveCamera,Scene,Vector3,WebGLRenderer} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createFlightTerrain} from '../../src/flight-terrain';
import {createForestClearance} from '../../src/forest-clearance';
import {readForest,standAnchor,crownProfile} from '../../src/gyeongju-forest-data';
import {createGyeongjuForest as create} from '../../src/gyeongju-forest';
// The comparison baseline is a caller-supplied checkout artifact.
const baselineUrl='/src/gyeongju-forest-baseline.ts';
const {createGyeongjuForest:createOld}:{createGyeongjuForest:typeof create}=await import(/* @vite-ignore */ baselineUrl);
const canvas=document.querySelector<HTMLCanvasElement>('canvas')!,r=new WebGLRenderer({canvas,antialias:true,logarithmicDepthBuffer:true,preserveDrawingBuffer:true});
r.setSize(1000,620);
const load=async (n:string)=>(await fetch('/assets/'+n)).arrayBuffer();
const terrainAsset=await (new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)).parseAsync(await load('gyeongju.glb'),document.baseURI);
const land=terrainAsset.scene.getObjectByName('경주시_전역_·_Copernicus_DSM');
if(!land)throw Error('DSM mesh missing');
const terrain=createFlightTerrain();terrain.add(land);
const field=readForest(await load('gyeongju-forest.bin')), options=[];
for(let j=0;j<field.rows;j+=7)for(let i=0;i<field.cols;i+=7){
 const t=standAnchor(field,i,j,7);if(!t)continue;
 const x=t.x*.001,z=-t.y*.001,y=terrain.height(x,z),gap=Math.abs(y-t.h*.001);
 const local=Math.abs(t.x-6200)+Math.abs(t.y-(-1750));
 if(y>0&&gap>.00012)options.push({t,x,y,z,local,gap});
}
const {t,x,y,z,local,gap}=options.sort((a,b)=>a.local-b.local)[0];
const target=new Vector3(x,y+.012,z),camera=new PerspectiveCamera(49,1000/620,.0001,300);
const setEye=(shift=0)=>{camera.position.set(x+.072+shift,y+.029,z+.113);camera.lookAt(target);camera.updateMatrixWorld(true)};
setEye();
const s=new Scene();s.background=new Color(0xc2d7e8);
const key=new DirectionalLight(0xfff3d4,1.8);key.position.set(x-.15,y+.3,z+.08);
s.add(new HemisphereLight(0xc8d9ee,0x6c6c52,1.5),key);
s.add(land);
const structure=new Group();
const obstacleHeight=crownProfile(t).height*.00045;
const shelter=new Mesh(new BoxGeometry(.014,obstacleHeight,.016),new MeshLambertMaterial({color:0xcaa46c}));
shelter.position.set(x,y+obstacleHeight*.5-.0002,z);shelter.name='PointTest_PublicBuilding_Roof_Walls';structure.add(shelter);s.add(structure);
const frames=()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)));
const pose=new Matrix4(),base=new Vector3();
function count(root:Object3D){
 const groups=root.children[0].children,pools=[];
 let inside=0;let total=0,minimum=Infinity,grounded=0,near=0;
 for(let level=0;level<groups.length;level++)for(const e of groups[level].children){
  if(!e.visible||!(e instanceof InstancedMesh))continue;
  pools.push(e);near+=level===3?e.count:0;
  for(let k=0;k<e.count;k++){
   e.getMatrixAt(k,pose);base.setFromMatrixPosition(pose);total++;
   if(Math.hypot(base.x-x,base.z-z)<.000004)inside++;
   if(level===0&&Math.hypot(base.x-x,base.z-z)<.16){
    minimum=Math.min(minimum,base.y-terrain.height(base.x,base.z));grounded++;
   }
  }
 }
 return {inside,total,pools:pools.length,grounded,minimum,near};
}
export const runForestClearance=async()=>{
 const capture=[];
 for(const after of [false,true]){
  const world=new Group();s.add(world);
  const begin=performance.now();
  const forest=await (after?create:createOld)({root:world,renderer:r,load,draw:()=>{},groundHeight:terrain.height});
  if(after&&'protectWorld' in forest)forest.protectWorld(structure);
  await frames();forest.update(camera,true);
  // Wait for actual species stock and the Blender near-leaf material.
  for(let i=0;i<70&&!forest.stats.near;i++)await new Promise(ok=>setTimeout(ok,50));
  forest.update(camera,true);
  const initialMs=performance.now()-begin;
  const sample=count(world);r.render(s,camera);
  const image=canvas.toDataURL('image/jpeg',.94).split(',')[1];
  const draws=r.info.render.calls;
  for(const delta of [.16,-.16,.16,0]){setEye(delta);forest.update(camera,true);}
  const seen=new Set(world.children[0].children.flatMap(g=>g.children));const start=seen.size;
  const ms=performance.now();
  for(const delta of [.16,-.16,.16,0,.16,-.16,.16,0]){
    setEye(delta);forest.update(camera,true);for(const g of world.children[0].children)for(const node of g.children)seen.add(node);
  }
  const stable={before:start,after:seen.size,newlyAllocated:seen.size-start,ms:performance.now()-ms};
  capture.push({sample,draws,image,stable,initialMs});s.remove(world);
 }
 const cc=createForestClearance(),ok=cc.add(structure);return {capture,MSAA:r.getContext().getParameter(r.getContext().SAMPLES),candidate:{x,z,twinHeight:y,fieldHeight:t.h*.001,gap,ok,blocked:cc.blocked(x,z,y,.029,.018)}};
};

Object.assign(window,{runForestClearance});
