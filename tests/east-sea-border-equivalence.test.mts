import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {Mesh,PlaneGeometry,type BufferGeometry} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {refineHarborWater} from '../src/east-sea.ts';

function geometryDigest(result:BufferGeometry){
  const hash=createHash('sha256');
  for(const key of Object.keys(result.attributes).sort()){
    const arr=result.attributes[key].array;
    hash.update(key).update(Buffer.from(arr.buffer,arr.byteOffset,arr.byteLength));
  }
  assert.ok(result.index);
  const arr=result.index.array;
  return hash.update(Buffer.from(arr.buffer,arr.byteOffset,arr.byteLength)).digest('hex');
}

test('the actual Gampo refinement matches the recorded pre-optimization bytes',async()=>{
  const input=readFileSync(new URL('../assets/gampo.glb',import.meta.url));
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(input).buffer,'');
  const water=scene.getObjectByName('동해_·_수심_없는_시각용_평면');
  assert.ok(water instanceof Mesh);
  const result=refineHarborWater(water.geometry);
  assert.ok(result);
  assert.equal(result.getAttribute('position').count,15888);
  assert.equal(result.index?.count,93831);
  assert.equal(geometryDigest(result),'5cbd018261a81a73dd95c1b15d4af55c5eef40885b8517fd2eec9694de302239');
});

test('the precise 56 m cap is preserved for negative buckets and overwide fallback segments',()=>{
  for(const width of [0.5,32]){
    // These binary-fraction coordinates permit an exact rectangle check
    // independent of the order and bucket assignment of source segments.
    const source=new PlaneGeometry(width,.5).rotateX(-Math.PI/2);
    source.deleteAttribute('uv');
    const pos=source.getAttribute('position');
    for(let i=0;i<pos.count;i++)pos.setY(i,0);
    const refined=refineHarborWater(source,width===32?1:.03125);
    assert.ok(refined);
    const p=refined.getAttribute('position'),depth=refined.getAttribute('harborWaterBorder');
    for(let i=0;i<p.count;i++){
      const exact=Math.min(.056,width/2-Math.abs(p.getX(i)),.25-Math.abs(p.getZ(i)));
      assert.equal(depth.getX(i),Math.fround(exact*1000));
    }
  }
});
