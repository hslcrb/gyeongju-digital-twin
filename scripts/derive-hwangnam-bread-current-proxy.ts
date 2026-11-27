import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {deriveExactFacadeProxy} from './derive-gyochon-proxy-triangles.ts';
import {message,type Logger,type OwnerSet} from './build-geometry-types.ts';
/** Replace front wings only if every wall and roof triangle is provably owned. */
export async function deriveHwangnamBreadCurrentProxy(city:Buffer|undefined,claimed:OwnerSet=[],warn:Logger=()=>{}){
 try{
  if(!city)throw Error("missing packed city-detail bytes");
  const d=JSON.parse(await readFile(new URL('../data/hwangnam-bread-proxy-source.json',import.meta.url),'utf8')) as {candidates:Parameters<typeof deriveExactFacadeProxy>[1];owners:number[];focuses:readonly [number,number][];rearRetainedWay:number};
  const result=await deriveExactFacadeProxy(city,d.candidates,d.owners,{focuses:d.focuses,radius:50});
  assert.deepEqual(d.owners,[1414185327,1414185329]);
  assert.ok(d.candidates.some(a=>a.way===d.rearRetainedWay));
  assert.ok(result.neighborSourcesObservedButUnchanged.includes(d.rearRetainedWay));
  for (const owner of claimed){
   if(!owner)continue;
   assert.equal(owner.cityDetailSha256,result.cityDetailSha256);
   for(const [mesh,ids] of Object.entries(result.trianglesByMesh)){
    const mask=new Set(ids);
    assert.ok(!(owner.trianglesByMesh[mesh]??[]).some(i=>mask.has(i)),mesh+' already has a claimed triangle');
   }
  }
  assert.deepEqual(Object.values(result.check),[
   {sourceVertices:4,wallTriangles:8,roofTriangles:2},{sourceVertices:4,wallTriangles:8,roofTriangles:2}
  ]);
  return result;
 }catch(error){warn('Hwangnam bread frontage source owners did not match: '+message(error));return null;}
}
