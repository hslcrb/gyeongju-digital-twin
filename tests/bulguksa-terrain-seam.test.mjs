import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {decode,names,seamRect} from '../scripts/bulguk-seam-geometry.mts';
const read=p=>readFileSync(new URL('../'+p,import.meta.url));
const sha=b=>createHash('sha256').update(b).digest('hex');
const meta=JSON.parse(read('data/bulguksa-terrain-seam.json'));
const world=read('assets/gyeongju.glb'),temple=read('assets/bulguksa.glb');
test('the terrain repair uses the released fixture and changes only the apron shader channels',async()=>{
  assert.equal(sha(world),meta.baseRegionalSHA);
  assert.equal(sha(temple),meta.outputSHA);
  assert.deepEqual(meta.rect,seamRect);
  const decoded=await decode(temple);
  const obj=decoded.scene.getObjectByName(names.temple),ref=decoded.parser.associations.get(obj);
  assert.equal(ref.meshes,meta.meshIndex);
  assert.equal(ref.primitives,meta.primIndex);
  const p=decoded.parser.json.meshes[ref.meshes].primitives[ref.primitives];
  assert.equal(p.attributes.POSITION,meta.oldAccessors.POSITION);
  assert.equal(p.attributes.NORMAL,meta.newAccessors.NORMAL);
  assert.equal(p.attributes.COLOR_0,meta.newAccessors.COLOR_0);
  const [oldColors,oldNormals]=await Promise.all([
    decoded.parser.getDependency('accessor',meta.oldAccessors.COLOR_0),
    decoded.parser.getDependency('accessor',meta.oldAccessors.NORMAL)
  ]);
  const pos=obj.geometry.attributes.position,live=obj.geometry.attributes.color,n=obj.geometry.attributes.normal;
  assert.equal(pos.count,meta.count);assert.equal(live.count,oldColors.count);assert.equal(n.count,oldNormals.count);
  let colorChanges=0,angleChanges=0;
  for(let j=0;j<pos.count;j++){
    const dc=Math.max(...[0,1,2].map(k=>Math.abs(live.getComponent(j,k)-oldColors.getComponent(j,k))));
    const a=[0,1,2].map(k=>n.getComponent(j,k)),b=[0,1,2].map(k=>oldNormals.getComponent(j,k));
    const dot=a.reduce((s,x,k)=>s+x*b[k],0)/(Math.hypot(...a)*Math.hypot(...b));
    if(dc>1e-6)colorChanges++;
    if(1-dot>1e-10)angleChanges++;
    assert.ok(dc<.006,'no broad color rescale');
  }
  assert.ok(colorChanges>1_000&&colorChanges<=meta.updated);
  assert.ok(angleChanges>1_000&&angleChanges<=meta.updated);
});
