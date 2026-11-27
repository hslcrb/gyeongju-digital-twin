import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {gunzipSync} from 'node:zlib';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Mesh,Vector3,Raycaster} from 'three';
const read=(path: string)=>readFile(new URL('../'+path,import.meta.url));
const json=async <T,>(path:string)=>parseFixture<T>((await read(path)).toString('utf8'));
const p=await json<typeof import('../data/oedong-seongu-envelope.odbl.json')>('data/oedong-seongu-envelope.odbl.json');
const fit=await json<typeof import('../data/oedong-seongu-envelope-fit.json')>('data/oedong-seongu-envelope-fit.json');
const b=await read('assets/oedong-seongu-envelope.glb');
const parse=async()=>{const d=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');d.scene.updateWorldMatrix(true,true);return d.scene;};
const fmt=(q:number[])=>q.join(':');
test('inventory confirms exact single OSM outline, digest and levels, no generic-block fallback',async()=>{
 const inv=parseFixture<{snapshotTimestamp:string;data:Record<string,[string,number[][][][],number,number]>}>(gunzipSync(await read('data/gyeongju-buildings-20261124.odbl.json.gz')).toString('utf8'));
 const row=inv.data['w845876438'];
 assert.deepEqual(new Set(row[1][0][0].map(fmt)),new Set(p.footprintWGS84.map(fmt)));
 assert.deepEqual([p.levels,p.taggedHeightMetres],row.slice(2,4));
 assert.equal(p.snapshot,inv.snapshotTimestamp);assert.equal(p.tags['roof:colour'],'green');
 assert.equal(p.footprint.length,22);assert.ok(Math.abs(fit.footprintPlanAreaM2-581.475)<.003);
 assert.deepEqual([p.tags['building:material'],p.tags['roof:colour']],['cement_block','green']);
});
test('production GLB has a single two-material building, exact tagged height, and no context or images',async()=>{
 const j=glbFixture(b);
 assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));assert.ok(!j.images?.length&&!j.animations?.length);
 assert.equal(j.meshes.length,1);assert.equal(j.meshes[0].primitives.length,2);
 assert.equal(j.meshes[0].primitives.reduce((n,q)=>n+(q.indices===undefined?0:j.accessors[q.indices].count/3),0),84);
 assert.ok(Math.abs(fit.roofTopWorldM-fit.terrainHeightM[1]-15)<.00001);
 const s=await parse(),r=s.getObjectByName('Seongu_OSM845876438_Envelope');
 assert.ok(r);assert.equal(r.userData.osmWay,845876438);assert.equal(r.userData.heightTagM,15);assert.equal(r.userData.buildingLevelsTag,4);
 const roof=r.children.find(q=>q instanceof Mesh&&[q.material].flat().some(m=>m.name.includes('roof:colour')));assert.ok(roof);
 const poly=p.footprint;
 const inPolygon=(x: number,y: number)=>poly.reduce((hit,[ax,ay],i: number)=>{const [bx,by]=poly[(i+1)%poly.length];return ((ay>y)!==(by>y)&&x<ax+(bx-ax)*(y-ay)/(by-ay))?!hit:hit;},false);
 const ray=new Raycaster(),down=new Vector3(0,-1,0);
 let attempts=0;
 for(let x=-20.32;x<24;x+=.81)for(let y=-19.81;y<22;y+=.81){
  ray.set(new Vector3((p.anchor[0]+x)/1000,1,-(p.anchor[1]+y)/1000),down);
  const h: import("three").Intersection|undefined=ray.intersectObject(roof)[0];
  assert.equal(!!h,inPolygon(x,y),String([x,y]));if(h)assert.ok(Math.abs(h.point.y*1000-fit.roofTopWorldM)<.004);
  attempts++;
 }
 assert.ok(attempts>2000);
});
test('geometric preflight is tied to actual regional, road and existing building inputs',()=>{
 assert.ok(fit.sourceAssetsScanned>=130);assert.ok(fit.groundProbeCount>120&&fit.foundationRayCount>900);
 assert.equal(fit.roadOverlapM2,0);assert.ok(fit.roadNearestM>4.8);
 assert.equal(fit.otherGeometryOverlapM2,0);assert.ok(fit.minBurialM>.17);assert.equal(fit.roofTriangles,20);
 const names=fit.reviewedAssets.map((x)=>x.name);
 for(const n of ['gyeongju.glb','road-network-southeast.glb','road-detail.glb','gyeongju-expressways.glb','city-detail.glb','oedong-market-exterior-city.glb'])assert.ok(names.includes(n));
});
