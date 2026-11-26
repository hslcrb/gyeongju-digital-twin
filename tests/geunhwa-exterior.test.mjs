import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {test} from 'node:test';
import {pathToFileURL} from 'node:url';
import {Box3,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const file=path=>new URL('../'+path,import.meta.url);

test('Geunhwa Middle School loads a separate photo-based exterior at the regional position',async()=>{
  const url=process.env.GEUNHWA_GLB ? pathToFileURL(process.env.GEUNHWA_GLB) : file('assets/geunhwa-middle-exterior.glb');
  assert.ok(existsSync(url),'photo-based facade GLB is missing');
  const data=readFileSync(url);
  assert.equal(data.readUInt32LE(8),data.length);
  assert.ok(data.length<450_000);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
  scene.updateMatrixWorld(true);
  const place=JSON.parse(readFileSync(file('src/education-exteriors.json'))).find(p=>p.id==='geunhwa-girls-middle');
  assert.equal(place.exteriorConfidence,'photo-based-facade-approximation');
  const bounds=new Box3().setFromObject(scene);
  assert.ok(bounds.containsPoint(new Vector3(place.xy[0]/1000,place.elevation/500,-place.xy[1]/1000)));
  assert.ok(bounds.getSize(new Vector3()).y>.017,'the upper facade and raised clock bay are present');
  const names=[];
  scene.traverse(o=>{if(o.isMesh) names.push(o.name);});
  for(const feature of ['RibbonWindows','ClockBay','TurquoiseBay','EntryCanopy','BrickPiers','RibbonTrim','ClockMasonryDetail','ForecourtEdge','ForecourtPlanting']){
    assert.ok(names.some(name=>name.includes(feature)),feature+' is missing');
  }
});


test('official banner corroborates one closed V-shaped exterior member, not a second inferred level',async()=>{
  const url=process.env.GEUNHWA_GLB ? pathToFileURL(process.env.GEUNHWA_GLB) : file('assets/geunhwa-middle-exterior.glb');
  const data=readFileSync(url);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
  scene.updateMatrixWorld(true);
  const place=JSON.parse(readFileSync(file('src/education-exteriors.json'))).find(p=>p.id==='geunhwa-girls-middle');
  const found=[];
  scene.traverse(o=>{if(o.isMesh && o.name.includes('EastRibbonPublicChevron'))found.push(o);});
  assert.equal(found.length,1,'the single photo-derived exterior section is absent or duplicated');
  const [brace]=found;
  assert.equal(brace.visible,true);
  assert.equal(brace.material.name,'ExteriorChevronIvory');
  assert.equal(brace.material.transparent,false);
  assert.equal(brace.geometry.index.count,72,'two simple closed members only; no additional/site/room geometry');
  const [east,north]=place.xy;
  const at=(x,y,z)=>new Vector3((east+x)/1000,(place.elevation*2+z)/1000,-(north+y)/1000);
  const shot=(x,z)=>new Raycaster(at(x,-5,z),new Vector3(0,0,-1)).intersectObject(brace);
  for(const [x,z] of [[39.58,10.985],[42.17,10.985],[40.875,9.72]]){
    assert.ok(shot(x,z).length,'each pale diagonal and the lower joint is physical geometry');
  }
  for(const [x,z] of [[40.88,11.1],[39.58,9.4],[42.17,9.4],[40.88,7.20],[-39,10.985]])assert.equal(shot(x,z).length,0);
  const ref=process.env.GEUNHWA_BASELINE_GLB;
  if(ref){
    const baseline=readFileSync(pathToFileURL(ref));
    const parsed=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
      .parseAsync(baseline.buffer.slice(baseline.byteOffset,baseline.byteOffset+baseline.byteLength),'');
    parsed.scene.updateMatrixWorld(true);
    assert.ok(new Box3().setFromObject(parsed.scene).min.distanceTo(new Box3().setFromObject(scene).min)<1e-8);
    assert.ok(new Box3().setFromObject(parsed.scene).max.distanceTo(new Box3().setFromObject(scene).max)<1e-8);
    // Existing names/primitive triangle counts and exterior position hashes stay identical.
    const meshSignatures=(root,except)=>{const signatures=[];root.traverse(o=>{
      if(!o.isMesh||o===except)return;
      const p=o.geometry.attributes.position,v=new Vector3(),points=[];
      for(let i=0;i<p.count;i++)points.push(v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).toArray().map(x=>x.toFixed(8)).join(','));
      signatures.push([o.name,o.geometry.index.count,points.sort().join(';')]);});return signatures.sort();};
    assert.deepEqual(meshSignatures(scene,brace),meshSignatures(parsed.scene));
  }
});

test('the previously released 69 original facade meshes still have the exact geometry fingerprint',async()=>{
 const {createHash}=await import('node:crypto');
 const data=readFileSync(file('assets/geunhwa-middle-exterior.glb'));
 const actual=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
   .parseAsync(Uint8Array.from(data).buffer,'');
 actual.scene.updateMatrixWorld(true);
 const signatures=[];
 actual.scene.traverse(o=>{
  if(!o.isMesh||o.name.includes('EastRibbonPublicChevron'))return;
  const p=o.geometry.attributes.position,v=new Vector3(),points=[];
  for(let i=0;i<p.count;i++)points.push(v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).toArray().map(x=>x.toFixed(8)).join(','));
  signatures.push([o.name,o.geometry.index.count,points.sort().join(';')]);
 });
 const spec=JSON.parse(readFileSync(file('data/geunhwa-original-geometry-seal.json')));
 assert.equal(signatures.length,spec.preservedMeshes);
 assert.equal(createHash('sha256').update(JSON.stringify(signatures.sort())).digest('hex'),spec.geometricSignatureSha256);
});
