import {readFileSync} from 'node:fs';
import {Mesh,Triangle,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createFlightSolids} from '../src/flight-solids.ts';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {test} from 'node:test';
test('flight collision contact ratios and traces match the original city facade sweeps',async()=>{
  const bytes=readFileSync(new URL('../assets/city-detail.glb',import.meta.url));
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(bytes).buffer,'');
  scene.updateMatrixWorld(true);
  const mesh=scene.getObjectsByProperty('isMesh',true).find(o=>/^building-facades/.test(o.name));assert(mesh instanceof Mesh);
  const geo=mesh.geometry,pos=geo.getAttribute('position'),idx=geo.index;
  const t=new Triangle(),normal=new Vector3(),center=new Vector3();
  const queries:[Vector3,Vector3][]=[];
  for(let i=0;i+2<(idx?.count??pos.count)&&queries.length<1040;i+=111){
   for(const [o,k] of [[t.a,0],[t.b,1],[t.c,2]] as const)o.fromBufferAttribute(pos,idx?.getX(i+k)??i+k).applyMatrix4(mesh.matrixWorld);
   if(t.getArea()<1e-10)continue;
   t.getMidpoint(center);t.getNormal(normal);
   queries.push([center.clone().addScaledVector(normal,.005),normal.clone().multiplyScalar(-.010)]);
   queries.push([center.clone().addScaledVector(normal,.011),normal.clone().multiplyScalar(.026)]);
  }
  const solids=createFlightSolids();
  assert.ok(solids.add(scene));
  const digest=createHash('sha256');
  let hit=0,total=0;
  for(const [p,d] of queries){
    const ratio=solids.stop(p,d);
    hit+=Number(ratio<1);total+=solids.trace.triangles;
    digest.update(JSON.stringify([ratio,solids.trace]));
  }
  // Captured by running the identical sequence through the pre-change code.
  assert.equal(queries.length,510);
  assert.equal(hit,486);
  assert.equal(total,3149);
  assert.equal(digest.digest('hex'),'cc9ee22725b584a6b69d19c16a720c25ac00be60a08fca0262f063798c2ae3aa');
});
