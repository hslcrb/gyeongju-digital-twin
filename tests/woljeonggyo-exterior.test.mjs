import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

test('reconstructed Woljeonggyo has two gatehouses, four separate piers and metric bridge scale', async()=>{
 const glb=readFileSync(new URL('../assets/woljeonggyo.glb',import.meta.url));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
   .parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
 scene.updateMatrixWorld(true);
 const expected=[1,2,3,4], actual=new Set();
 const structure=new Box3(), gallery=new Box3();
 let north=false,south=false;
 scene.traverse(node=>{
  const n=node.name.replaceAll('_',' ');
  if(!node.isMesh) return;
  const match=n.match(/Stone pier ([1-4])/i);
  if(match)actual.add(Number(match[1]));
  north ||= /North gatehouse/i.test(n);
  south ||= /South gatehouse/i.test(n);
  if(!/Exterior context/i.test(n))structure.union(new Box3().setFromObject(node));
  if(/Covered timber crossing/i.test(n))gallery.union(new Box3().setFromObject(node));
 });
 assert.deepEqual([...actual].sort(),expected);
 assert.ok(north&&south);
 const loc=structure.getCenter(new Vector3());
 assert.ok(Math.abs(loc.x-.6429)<.002&&Math.abs(loc.z-.3047)<.002);
 const size=structure.getSize(new Vector3()).multiplyScalar(1000);
 assert.ok(size.x>19&&size.x<22&&size.z>85&&size.z<90&&size.y>20&&size.y<22,JSON.stringify(size));
 const length=gallery.getSize(new Vector3()).z*1000;
 assert.ok(Math.abs(length-66.15)<.16,length);
});
