import type {Object3D} from 'three';
import {glbFixture} from './glb-fixture.mts';
import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Raycaster,Vector3} from 'three';
const bytes=(n:string)=>readFile(new URL('../'+n,import.meta.url));

test('curated public parcel contains only source outline, courtyard, mapped visitor approach and boundary',async()=>{
 const d=parseFixture<typeof import('../data/yangdong-gwangajeong.odbl.json')>((await bytes('data/yangdong-gwangajeong.odbl.json')).toString('utf8'));
 assert.equal(d.relation,10961795);assert.equal(d.outerId,374496164);
 assert.equal(d.courtyardId,788202754);assert.equal(d.footwayId,374018352);
 assert.deepEqual(d.rect,[3657,18575,3740,18655]);
 assert.ok(d.areaM2>270&&d.areaM2<278);
 assert.ok(d.siteDatum>57&&d.siteDatum<64);
 assert.deepEqual(Object.keys(d.walls).sort(),['789729294','789729295']);
 assert.ok(d.approach.length>=6);
 assert.ok(!('buildings' in d)&&!('otherHouses' in d)&&!('privatePath' in d));
});

test('compiled frontend GLB preserves courtyard sky aperture and independent public path mesh',async()=>{
 const b=await bytes('assets/yangdong-gwangajeong.glb');
 const j=glbFixture(b);
 assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.ok(!j.images?.length&&j.buffers.every(x=>!x.uri));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 scene.updateWorldMatrix(true,true);
 const roof=scene.getObjectByName('Gwangajeong_Roof_OSM10961795');
 const court=scene.getObjectByName('Gwangajeong_Courtyard_Empty');
 const path=scene.getObjectByName('Gwangajeong_Approach_OSM374018352');
 assert.ok((roof instanceof Mesh)&&(court instanceof Mesh)&&(path instanceof Mesh));
 const ray=(x:number,y:number,object:Object3D)=>new Raycaster(new Vector3(x*.001,1,-y*.001),new Vector3(0,-1,0)).intersectObject(object,true);
 assert.equal(ray(3700.75,18610.78,roof).length,0);
 assert.ok(ray(3700.75,18610.78,court).length>0);
 assert.ok(ray(3707.8,18608.5,roof).length>0);
 assert.ok(ray(3722.20,18604.60,path).length>0);
 assert.ok(scene.getObjectByName('Gwangajeong_PublicVerandaRailing'));
 assert.ok(scene.getObjectByName('Gwangajeong_Public_OuterGateRoof'));
 assert.ok(!scene.getObjectByName('Yangdong_Wider_DSM_Backdrop'));
 assert.ok(j.nodes.every(o=>!(/Private|Shrine|House_[0-9]|RoomPlan/.test(o.name??''))));
 const inset=scene.getObjectByName('Gwangajeong_DSM_PhysicalInset');assert.ok(inset);
 const ext=new Box3().setFromObject(inset);
 assert.ok(Math.abs(ext.min.x-3.657)<.00001&&Math.abs(ext.max.x-3.740)<.00001);
 assert.ok(Math.abs(ext.min.z+18.655)<.00001&&Math.abs(ext.max.z+18.575)<.00001);
});
