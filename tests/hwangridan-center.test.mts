import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {Mesh,Box3,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const file=(p: string)=>readFileSync(new URL('../'+p,import.meta.url));

test('photo-based culture center GLB decodes, includes transparent guards and a traversable incline',async()=>{
 const data=file('assets/hwangridan-center.glb');
 assert.equal(data.readUInt32LE(8),data.length);
 assert.ok(data.length<1_500_000);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
   .parseAsync(Uint8Array.from(data).buffer,'');
 scene.updateMatrixWorld(true);
 const [place]=JSON.parse(file('src/hwangridan-center-place.json').toString("utf8")) as typeof import("../src/hwangridan-center-place.json");
 const [east,north]=place.xy,z=place.elevation*2;
 const anchor=new Vector3(east/1000,z/1000,-north/1000);
 const bounds=new Box3().setFromObject(scene);
 assert.ok(bounds.containsPoint(anchor));
 let glass=false, meshes=0;
 scene.traverse(o=>{if((o instanceof Mesh)){meshes++;glass||=o.material.name==='balustrade'&&o.material.transparent&&o.material.opacity<.5;}});
 assert.ok(meshes>20&&meshes<100);assert.ok(glass);
 const yaw=-9.56*Math.PI/180, world=(x: number,y: number,z0: number)=>new Vector3(
  (east+x*Math.cos(yaw)-y*Math.sin(yaw))/1000,(z+z0)/1000,
  -(north+x*Math.sin(yaw)+y*Math.cos(yaw))/1000);
 const heights=[8.9,4.4,.05].map(x=>{
   const ray=new Raycaster(world(x,-11.60,3),new Vector3(0,-1,0),0,.0035);
   const [hit]=ray.intersectObject(scene,true);
   assert.ok(hit,'ramp physically present');
   return 1000*(hit.point.y-anchor.y);
 });
 assert.ok(heights[0]>.02&&heights[2]<.86);
 assert.ok(heights[1]-heights[0]>.20&&heights[2]-heights[1]>.20);
});
