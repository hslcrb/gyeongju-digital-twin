import {glbFixture} from './glb-fixture.mts';
import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(p:string)=>readFileSync(new URL('../'+p,import.meta.url));
const source=parseFixture<typeof import('../data/gyeongju-cityhall-exterior.json')>((read('data/gyeongju-cityhall-exterior.json')).toString('utf8'));
const [place]=parseFixture<typeof import('../src/gyeongju-cityhall-exterior-place.json')>((read('src/gyeongju-cityhall-exterior-place.json')).toString('utf8'));
test('georeferencing uses the main public frontage segment, not the whole city-compound envelope',()=>{
  assert.equal(source.source.way,1138401440);
  assert.equal(source.source.licence,'ODbL-1.0');
  assert.ok(source.main.frontWidth>53.4&&source.main.frontWidth<54);
  assert.deepEqual(place.xy,source.main.center);
  assert.ok(Math.abs(place.elevation*2-source.main.datum)<.0001);
  assert.ok(source.main.outline.every(v=>v[0]<28));
  assert.ok(source.main.westWing.some(v=>v[1]<-26));
  assert.equal(source.source.annexWay,1333352590);
  assert.equal(source.campus.eastWingAndExtension.length,14);
  assert.equal(source.campus.detachedRearAnnex.length,4);
  assert.ok(source.campus.detachedRearAnnex.every(([,north])=>north>27&&north<37));
  assert.ok(source.campus.publicRoadFit.nearestCenterlineGapMetres>4.5&&source.campus.publicRoadFit.notCurbClearance);
  assert.equal(place.id,'cityhall');assert.ok(place.minHorizontalFovDegrees>=55);
});
test('Meshopt asset has intact facade, roof, PV, and narrowly bounded exterior only',async()=>{
  const glb=read('assets/gyeongju-cityhall-exterior.glb');
  assert.equal(glb.readUInt32LE(0),0x46546c67);
  assert.ok(glb.length<1660000);
  const j=glbFixture(glb);
  assert.equal(j.images,undefined);
  assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
  const mesh:Mesh[]=[];scene.traverse(o=>{if((o instanceof Mesh)&&!o.name.startsWith("PublicSurrounding"))mesh.push(o);});
  for(const token of ['MappedMainShell','WestLowWing','DeepPublicCurtainWall','PaleTallPiers','FourthFloorRibbon',
    'VisibleSolarRows','PublicCanopy','ClosedLowerFrontage','CityHall_PublicForecourt','PinesExterior',
    'NewWingBlueCrown','NewWingArchedRoof','NewWingTerrace','RearExtension_PublicExterior','RearExtension_VisibleSolarRows',
    'DetachedAnnex_PublicExterior','DetachedAnnex_ExteriorTealBand']){
    assert.ok(mesh.some(o=>o.name.includes(token)),token);
  }
  assert.ok(mesh.every(o=>!(/interior|security|parking|route|private|preview/i.test(o.name))));
  assert.ok(j.materials.every(m=>m.alphaMode!=='BLEND'&&!m.extensions?.KHR_materials_transmission));
  scene.updateMatrixWorld(true);
  const b=new Box3();for(const o of mesh)b.union(new Box3().setFromObject(o));
  assert.ok(b.min.x>1.207&&b.max.x<1.317&&b.max.x>1.315);
  assert.ok(b.max.y>source.main.datum/1000+.022&&b.max.y<source.main.datum/1000+.023);
  assert.ok(b.min.z>-2.732&&b.min.z<-2.730&&b.max.z<-2.619);

  // The current public asset is a union: every triangle of the preceding main
  // and west-wing meshes remains at the exact old authored world transform.
  const old=mesh.filter(o=>/^(?:0[1-9]|1[0-6]|terrain\/CityHall|terrain_CityHall|terrainCityHall)/.test(o.name));
  const v=new Vector3(),h=createHash('sha256');
  assert.equal(old.length,45);
  scene.updateMatrixWorld(true);
  for(const o of old){
    const tri=[],position=o.geometry.attributes.position,index=o.geometry.index;
    for(let i=0;i<(index?.count??position.count);i+=3){
      const corners=Array.from({length:3},(_,j)=>v.fromBufferAttribute(position,index?.getX(i+j)??i+j)
        .applyMatrix4(o.matrixWorld).toArray().map(x=>Math.round(x*1e8)).join(':')).sort();
      tri.push(corners.join(';'));
    }
    const digest=createHash('sha256').update(tri.sort().join('\n')).digest('hex');
    h.update(o.name+'\n'+digest+'\n');
  }
  assert.equal(h.digest('hex'),'ac00df7c69f4f13846889033398801be15ebf65f60b71050f6bed722e48f5af5');
});
