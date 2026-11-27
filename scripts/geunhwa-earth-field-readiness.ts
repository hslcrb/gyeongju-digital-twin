/* Terrain-fit gate. Any stale/missing input leaves the overlay unregistered. */
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
export async function geunhwaEarthFieldReady(root=new URL('../',import.meta.url)){
 try{
  const q=JSON.parse(await readFile(new URL('data/geunhwa-earth-field-fit.json',root),'utf8')) as {assetSeal:{name:string;sha:string}[];buildingOverlapM2:number;roadOverlapM2:number;insetDistanceToBuildingM:number;insetDistanceToRoadM:number};
  if(!Array.isArray(q.assetSeal)||q.buildingOverlapM2!==0||q.roadOverlapM2!==0||
    !(q.insetDistanceToBuildingM>7)||!(q.insetDistanceToRoadM>40))return false;
  const required=['gyeongju.glb','geunhwa-middle-exterior.glb','geunhwa-continuous-grade.glb','road-network-northeast.glb','education-exteriors.glb','city-detail.glb','road-detail.glb','road-streetscape.glb','gyeongju-expressways.glb'];
  if(q.assetSeal.length!==required.length)return false;
  await readFile(new URL('assets/geunhwa-earth-field.glb',root));
  return (await Promise.all(required.map(async n=>{
    const s=q.assetSeal.find(s=>s.name===n);
    return s?.sha===createHash('sha256').update(await readFile(new URL('assets/'+n,root))).digest('hex');
  }))).every(Boolean);
 }catch{return false;}
}
