import type {Object3D} from 'three';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Mesh,Box3,Raycaster,Vector3} from 'three';

const path=(s: string)=>new URL('../'+s,import.meta.url);
const modelName='assets/premium-dance-building.glb';
const parse=async (f: string)=>{
  const b=readFileSync(path(f));
  const j=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12))) as {extensionsUsed:string[];images?:unknown[];cameras?:unknown[];animations?:unknown[];nodes:{name?:string}[]};
  const loads=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
  loads.scene.updateMatrixWorld(true);
  return {...loads,j,b};
};
const d=JSON.parse(readFileSync(path('data/premium-dance-building.odbl.json'),'utf8')) as typeof import("../data/premium-dance-building.odbl.json");
const building=parse(modelName);
const node=(g:Object3D,n:string)=>{
  const o=g.getObjectByName(n);
  assert.ok(o instanceof Mesh,`missing or not mesh: ${n}`);
  return o;
};
const box=(g:Object3D,n:string)=>new Box3().setFromObject(node(g,n));

test('same OSM footprint and address, three above-grade storeys and a precisely scoped dated frontage',async()=>{
  const {j,b,scene}=await building;
  assert.equal(d.osm,1479834501);
  assert.equal(d.tenant.floor,2);
  assert.equal(d.registrySummary.aboveGrade,3);
  assert.equal(d.registrySummary.belowGrade,1);
  assert.equal(d.registrySummary.totalHeightKnown,false);
  assert.deepEqual(d.footprint[0],d.footprint.at(-1));
  assert.deepEqual(d.eastEdge,[0,5]);
  assert.equal(d.exteriorPhotoDate,'2024-10-31');
  assert.deepEqual(d.roadview.map(p=>p.id),[1187221224,1187221220]);
  assert.equal(d.facadeOrientation,'east');
  assert.ok(b.length<230000,String(b.length));
  assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));
  assert.ok(!j.images?.length,'reference images and map textures must not be shipped');
  assert.equal(j.cameras?.length??0,0,'no QA camera in runtime export');
  assert.equal(j.animations?.length??0,0);
  assert.ok(scene.getObjectByName('Premium_Dance_Address'));
  const floorY=['1F_RC_Envelope','2F_Confirmed_Tenant_Level_Host','3F_Public_Register_Envelope'].map(n=>box(scene,n));
  assert.ok(floorY.every((q,i)=>i===0||Math.abs(floorY[i-1].max.y-q.min.y)<1e-6));
  assert.ok(floorY[2].max.y-floorY[0].min.y>.0097);
  const foundation=box(scene,'Address_Map_Foundation');
  assert.ok(Math.abs(foundation.max.x-Math.max(...d.footprint.map(p=>p[0]))/1000)<.000002);
  assert.ok(Math.abs(foundation.min.x-Math.min(...d.footprint.map(p=>p[0]))/1000)<.000002);
  assert.ok(Math.abs(foundation.max.z+Math.min(...d.footprint.map(p=>p[1]))/1000)<.000002);
  assert.ok(Math.abs(foundation.min.z+Math.max(...d.footprint.map(p=>p[1]))/1000)<.000002);
  assert.ok(!scene.getObjectByName('Floor_2_verified_occupancy_visual_marker'),'old schematic frontage removed');
  assert.ok(j.nodes.every(x=>!/^QA|interior|basement/i.test(x.name??'')));
});

test('dated east fascia, south-end academy entrance lettering and adjacent retail remain distinct meshes',async()=>{
  const {scene}=await building;
  const data=[
    ['East_Academy_Observed_White_Fascia','East_Academy_Observed_Korean_Main_Lettering'],
    ['East_Academy_Observed_Small_White_Entrance_Plaque','East_Academy_Entry_Plaque_Line_1'],
    ['East_Academy_Separate_Glass_Entrance_InsetGlazing','East_Academy_Door_Stacked_PREMIUM']
  ];
  for(const [panelName,lettersName] of data){
    const panel=box(scene,panelName),letters=box(scene,lettersName);
    const eastSlope=(d.footprint[5][0]-d.footprint[0][0])/(d.footprint[5][1]-d.footprint[0][1]);
    const faceSpace=(n: string)=>{
      const o=node(scene,n),attr=o.geometry.attributes.position;
      const v=new Vector3(),r=[];
      for(let i=0;i<attr.count;i++){
        v.fromBufferAttribute(attr,i).applyMatrix4(o.matrixWorld);
        r.push(v.x+eastSlope*v.z);
      }
      return [Math.min(...r),Math.max(...r)];
    };
    assert.ok(faceSpace(lettersName)[0]>faceSpace(panelName)[1]-.000005,lettersName+' is outward from host panel');
    assert.ok(letters.min.z>=panel.min.z-.000002&&letters.max.z<=panel.max.z+.000002);
    assert.ok(letters.min.y>panel.min.y&&letters.max.y<panel.max.y);
    assert.ok(letters.min.x>.052);
  }
  for(const n of ['East_Academy_Door_Stacked_DANCE','East_Academy_Door_Stacked_STUDIO',
    'East_Academy_Observed_Outline_Mark_Main','East_Wellmade_Observed_Raised_Branding',
    'East_Observed_2F_Panoramic_Window_InsetGlazing','East_Upper_Observed_Ribbon_InsetGlazing','East_Upper_Roof_Warm_Brick_Parapet']) node(scene,n);
  const acad=box(scene,'East_Academy_Observed_White_Fascia');
  const shop=box(scene,'East_Wellmade_Observed_Raised_Branding');
  assert.ok(shop.max.z<acad.min.z,'retail sign is north of the separate academy sign');
  const entrance=box(scene,'East_Academy_Separate_Glass_Entrance_InsetGlazing');
  assert.ok(entrance.min.z>-1.182&&entrance.max.z<-1.178,'entrance near the south corner');
  const extents=new Box3().setFromObject(scene);
  assert.ok(extents.max.x<.053&&extents.min.x>.029);
  assert.ok(extents.min.z> -1.198&&extents.max.z<-1.177);
});

test('academy threshold is aligned to the existing central street and outside its carriageway projection',async()=>{
  const {scene}=await building;
  const {scene:roads}=await parse('assets/road-network-central.glb');
  const roadFaces:Mesh[]=[];
  roads.traverse(o=>{if((o instanceof Mesh)&&/^Surface_Public_/.test(o.name))roadFaces.push(o);});
  assert.ok(roadFaces.length>1);
  const reference=d.streetGroundAlignment.touchpointWorldMetres;
  const roadRay=new Raycaster(new Vector3(),new Vector3(0,-1,0));
  function roadAt(x: number,z: number){
    roadRay.ray.origin.set(x,.18,z);
    return roadRay.intersectObjects(roadFaces,false)[0];
  }
  const sample=roadAt(reference.easting/1000,-reference.northing/1000);
  assert.ok(sample);
  assert.ok(Math.abs(sample.point.y*1000-reference.sampledStreetElevation)<.015);
  const threshold=box(scene,'East_Academy_Entrance_Threshold');
  const entry=box(scene,'East_Academy_Separate_Glass_Entrance_InsetGlazing');
  const rise=threshold.min.y*1000-sample.point.y*1000;
  assert.ok(rise>.06&&rise<.2, 'door threshold relative to nearby asphalt: '+rise.toFixed(3));
  let swept=0;
  for(let z=entry.min.z;z<=entry.max.z+.000001;z+=.00008)
    for(let x=entry.min.x;x<=threshold.max.x+.00008;x+=.00005){
      assert.equal(roadAt(x,z),undefined);
      swept++;
    }
  assert.ok(swept>=70);
  // Existing footprint and central asphalt intersect at the southern map
  // corner. Do not move the address building or pretend the sources agree.
  // Nearest new decoration outside the OSM base is a high overhang, not a
  // pavement obstacle. We check a known in-band point without changing roads.
  assert.ok(roadAt(.0525,-1.1785),'inherited city-road projections do not agree at corner');
  const lip=box(scene,'East_Observed_Upper_Dark_Overhang');
  const inherited=roadAt(.0525,-1.1785);
  assert.ok(lip.min.y-inherited.point.y>.006);
  console.info('academy entry projection samples='+swept+', curb-level rise metres='+rise.toFixed(3));
});
