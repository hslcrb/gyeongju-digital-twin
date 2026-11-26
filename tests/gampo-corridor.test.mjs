import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const bytes=path=>readFile(new URL(path,import.meta.url));
const data=async path=>JSON.parse(gunzipSync(await bytes(path)).toString());
const len=pts=>pts.slice(1).reduce((sum,b,i)=>sum+Math.hypot(b[0]-pts[i][0],b[1]-pts[i][1]),0);
test('every corridor link uses actual OSM source nodes, not a drawn gap repair',async()=>{
  const d=await data('../data/gampo-corridor-osm.odbl.json.gz');
  assert.equal(d.license,'ODbL-1.0');
  assert.equal(d.relationship.id,10727386);
  assert.equal(d.links.length,115);
  assert.ok(d.anchorGapMeters.every(n=>n<40));
  for(let i=0;i<d.links.length;i++){
    const l=d.links[i];
    assert.equal(l.nodes.length,l.points.length);
    assert.ok(new Set(l.nodes).size>=2);
    if(i===0)continue;
    assert.equal(d.links[i-1].nodes.at(-1),l.nodes[0]);
    assert.deepEqual(d.links[i-1].points.at(-1),l.points[0]);
  }
  assert.equal(Math.round(d.links.reduce((n,l)=>n+len(l.points),0)),38245);
  assert.equal(Math.round(d.links.filter(l=>l.national4).reduce((n,l)=>n+len(l.points),0)),34280);
  assert.equal(d.links.filter(l=>l.classification==='bridge').length,20);
  assert.deepEqual(d.links.filter(l=>l.classification==='tunnel').map(l=>[l.id,l.name]),[[794806129,'토함산터널']]);
  assert.equal(d.contextPlaces.length,8);
});
test('the actual Meshopt GLB is a finite additive layer, without terrain or external calls',async()=>{
  const buffer=await bytes('../assets/gampo-corridor.glb');
  assert.equal(buffer.toString('ascii',0,4),'glTF');
  assert.ok(buffer.length<200*1024);
  const n=buffer.readUInt32LE(12);
  const json=JSON.parse(buffer.toString('utf8',20,20+n));
  assert.ok(json.extensionsUsed.includes('EXT_meshopt_compression'));
  assert.ok(json.buffers.every(b=>!b.uri));
  assert.ok(!json.images?.length);
  const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const {scene}=await loader.parseAsync(buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength),'');
  const bounds=new Box3().setFromObject(scene);
  assert.ok(bounds.max.x>26 && bounds.max.x<27);
  assert.ok(bounds.min.x>-1 && bounds.min.x<0);
  assert.ok(bounds.max.z<=7.2 && bounds.min.z>=-2.5);
  let triangles=0;
  const unique=new Set();
  scene.traverse(o=>{
    if(!o.isMesh)return;
    unique.add(o.name);
    triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;
  });
  assert.equal(unique.size,15);
  assert.ok([...unique].filter(k=>k.includes('토함산터널')).length===2);
  assert.ok([...unique].every(k=>!k.includes('DSM')));
  assert.ok(triangles>12000 && triangles<45000);
  console.log({bytes:buffer.length,triangles,bounds:[bounds.min.toArray(),bounds.max.toArray()]});
});


test('Gampo road and route decks export physical sidewalls and bottom, not traffic guides',async()=>{
  const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const checks=[
    ['gampo',/^감포_도로_아스팔트_폐합_볼륨$/,1],
    ['gampo-corridor',/^(국도4호선_포장|감포연결_포장|OSM_교량_데크)_메시$/,3]
  ];
  for(const [file,names,want] of checks){
    const data=await bytes('../assets/'+file+'.glb');
    const doc=JSON.parse(data.toString('utf8',20,20+data.readUInt32LE(12)));
    assert.ok(doc.nodes.every(n=>!/(표면.*링크|교량.*태그|중심선.*시각.*가이드)/u.test(n.name??'')));
    const {scene}=await loader.parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
    let found=0;
    scene.traverse(o=>{
      if(!o.isMesh||!names.test(o.name))return;
      found++;const n=o.geometry.attributes.normal;
      const y=Array.from({length:n.count},(_,i)=>n.getY(i));
      assert.ok(y.some(v=>v>.5)&&y.some(v=>v<-.5)&&y.some(v=>Math.abs(v)<.1),o.name);
    });
    assert.equal(found,want);
  }
});
