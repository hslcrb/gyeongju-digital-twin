import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {isMesh,type Point2} from './build-geometry-types.ts';
import {inspectCampRoads} from './najeong-camp-road-projection.ts';
const [assets,asset,metrics]=process.argv.slice(2).filter(x=>!x.startsWith('--'));
const requireRoads=process.argv.includes('--require-complete-roads');
const M=JSON.parse(await readFile(metrics,'utf8')) as Parameters<typeof inspectCampRoads>[1] & {footprint:Point2[]};
async function model(path:string){
  const b=await readFile(path),glb=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');glb.scene.updateMatrixWorld(true);return {...glb,length:b.length};
}
const [{scene,parser,length},{scene:ref}, {scene:fringe}]=await Promise.all([model(asset),model(join(assets,'gampo-nature-coast.glb')),model(join(assets,'najeong-sand-fringe-city.glb'))]);
assert(parser.json.extensionsUsed.includes('EXT_meshopt_compression'));assert.equal(parser.json.images?.length??0,0);
const land=ref.getObjectByName('Terrain_GampoNature_남부')!;
const shore=['BeachDry_Najeong','BeachWet_Najeong'].map(n=>ref.getObjectByName(n)!);assert(shore.every(Boolean));
const r=new Raycaster();r.set(new Vector3(),new Vector3(0,-1,0));
const v=new Vector3();const F=new Vector3();const min=new Vector3(Infinity,Infinity,Infinity),max=new Vector3(-Infinity,-Infinity,-Infinity);
let meshes=0,triangles=0,gradeSamples=0,shoreOverlaps=0,near=Infinity,far=-Infinity;
scene.traverse(o=>{
 if(!isMesh(o))return;
 assert(o.name.startsWith("NajeongCampGrounds_")||(o.name.startsWith("mesh_")&&o.parent?.name.startsWith("NajeongCampGrounds_")),o.name);
 const p=o.geometry.attributes.position;
 assert(p.count>0); meshes++;triangles+=(o.geometry.index?.count??p.count)/3;
 for(let n=0;n<p.count;n++){
   v.fromBufferAttribute(p,n).applyMatrix4(o.matrixWorld); min.min(v);max.max(v);
   if(n%3!==0)continue;
   r.ray.origin.copy(F.set(v.x,.08,v.z));
   const h=r.intersectObject(land,false)[0];assert(h,'Ground missing at sampled vertex');
   gradeSamples++;const d=1000*(v.y-h.point.y);near=Math.min(near,d);far=Math.max(far,d);
   if(r.intersectObjects(shore,false).length||r.intersectObject(fringe,true).length)shoreOverlaps++;
 }
});
assert(meshes>=15);assert(length<180000);assert(triangles<22000);assert(gradeSamples>2000);
assert(near>.034&&far<.091,JSON.stringify({near,far}));
assert.equal(shoreOverlaps,0,'Grounds and existing shore/fringe cannot overlap');
const p=await inspectCampRoads(assets,M,{campgrounds:M.footprint});
assert.equal(p.overlaps,0,'Candidate region overlaps a road projection');
if(requireRoads)assert.equal(p.certified,true,JSON.stringify(p.missing));
console.log(JSON.stringify({length,meshes,triangles,gradeSamples,aboveOriginalGradeM:[near,far],shoreOverlaps,roadTestedTriangles:p.tested,roadOverlapTriangles:p.overlaps,missingRoadLayers:p.missing,roadFiles:p.reports.map(r=>[r.name,r.gitBlob]),editableWorldKm:true}));
