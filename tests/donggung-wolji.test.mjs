import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Raycaster,Box3} from 'three';

const read=f=>readFile(new URL('../'+f,import.meta.url));
test('source identifies the actual current pond perimeter, two mapped islands and three pavilion outlines',async()=>{
 const layout=JSON.parse(await read('data/donggung-wolji-layout.odbl.json'));
 assert.equal(layout.relationOsmId,10997588);
 assert.deepEqual(layout.innerOsmIds,[791968769,915306216]);
 assert.deepEqual(layout.pavilions.map(v=>v.osmId),[477417219,477417218,477417217]);
 assert.ok(layout.visibleWaterM2>12800&&layout.visibleWaterM2<13200);
 assert.ok(layout.paths.length>=5);
});
test('actual GLB contains independent pond and three mesh pavilions; water does not cover island holes',async()=>{
 const b=await read('assets/donggung-wolji.glb');
 const json=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
 assert.ok(json.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.ok(!json.images?.length&&json.buffers.every(v=>!v.uri));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateWorldMatrix(true,true);
 const mesh=scene.getObjectByName('Wolji_Pond_OSM10997588');
 assert.ok(mesh?.isMesh);
 const ray=(x,y,obj)=>new Raycaster(new Vector3(x/1000,1,-y/1000),new Vector3(0,-1,0)).intersectObject(obj,true);
 assert.ok(ray(1440,338,mesh).length>=1);
 assert.equal(ray(1387,381,mesh).length,0);
 assert.equal(ray(1454,296,mesh).length,0);
 assert.ok(ray(1387,381,scene.getObjectByName('Wolji_Island_1')).length>=1);
 assert.ok(ray(1454,296,scene.getObjectByName('Wolji_Island_2')).length>=1);
 for(const place of ['North','Middle','South']){
  for(const k of ['StonePlinth','Timber','Dancheong','HippedRoof','CeramicCourses'])assert.ok(scene.getObjectByName('Wolji_'+place+'_'+k));
 }
 const bounds=new Box3().setFromObject(scene);
 assert.ok(Math.abs(bounds.min.x-1.225)<.0001&&Math.abs(bounds.max.x-1.556)<.0001);
 assert.ok(Math.abs(bounds.min.z+.455)<.0001&&Math.abs(bounds.max.z+.162)<.0001);
});

test('local terrain colour feathers into the existing DSM instead of a rectangular paint edge',async()=>{
 const b=await read('assets/donggung-wolji.glb');
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 const geom=scene.getObjectByName('Wolji_Terrain_PhysicalInset').geometry;
 const p=geom.getAttribute('position'),c=geom.getAttribute('color');
 assert.ok(c&&c.count===p.count);
 let edge=0,inner=0;
 for(let i=0;i<p.count;i++){
   const d=Math.min(p.getX(i)-1.225,1.556-p.getX(i),p.getZ(i)+.455,-.162-p.getZ(i));
   if(d<.00005){assert.ok(Math.abs(c.getX(i)-.29)<.006&&Math.abs(c.getZ(i)-.22)<.006);edge++;}
   if(d>.036){assert.ok(Math.abs(c.getX(i)-.22)<.006&&Math.abs(c.getZ(i)-.109)<.006);inner++;}
 }
 assert.ok(edge>175&&inner>350);
});
