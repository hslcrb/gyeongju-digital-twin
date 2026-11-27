/** Derive the single public Northseong-ro building owner against the exact city GLB passed by Vite.
 * Return null (leave old proxy and new overlay off) whenever ownership is uncertain. */
import {readFile} from 'node:fs/promises';
import {deriveExactFacadeProxy} from './derive-gyochon-proxy-triangles.ts';
import {message,type Logger,type OwnerSet} from './build-geometry-types.ts';
export async function deriveLifelongCurrentProxy(city:Buffer|undefined,claimedOwners:OwnerSet=[],log:Logger=()=>{}){
 try{
  if(!Buffer.isBuffer(city))throw Error('missing packed city-detail bytes');
  const d=JSON.parse(await readFile(new URL('../data/lifelong-proxy-source.json',import.meta.url),'utf8'));
  const m=await deriveExactFacadeProxy(city,d.candidates,d.owners,{focuses:d.focuses,radius:d.radius});
  for(const known of claimedOwners){
   if(known==null)continue;
   if(known.cityDetailSha256!==m.cityDetailSha256)throw Error('another owner is from a different city binary');
   for(const [mesh,faces] of Object.entries(known.trianglesByMesh)){
    const ward=new Set(m.trianglesByMesh[mesh]??[]);
    if(faces.some(i=>ward.has(i)))throw Error('owner overlap at '+mesh);
   }
  }
  const totals=m.check['1167508592'];
  if(!totals||totals.sourceVertices!==8||totals.wallTriangles!==16||totals.roofTriangles!==6)throw Error('incomplete hand-checked outline');
  return m;
 }catch(err){
  log('Lifelong Family Center proxy not derived; original left intact: '+message(err));
  return null;
 }
}
