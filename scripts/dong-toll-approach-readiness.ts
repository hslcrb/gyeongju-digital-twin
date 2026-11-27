import {createHash} from 'node:crypto'
const assets=['gyeongju.glb','road-network-southeast.glb','gyeongju-expressways.glb',
  'gyeongju-dong-toll.glb','gampo-corridor.glb','road-detail.glb','dong-toll-approach.glb']
const exactRect=[20.11,5.81,20.435,6.14]
type DongTollProof={runtime:{rect:number[];assets:Record<string,string>;planting:unknown[]};mesh?:{terrainSeamVertices:number;roadSeamVertices:number;maxRoadSeamErrorM:number;maxTerrainSeamErrorM:number}};
export function verifiedDongToll(proof:DongTollProof|undefined|null,read:(name:string)=>Buffer|undefined){
  const status=proof?.runtime
  if(!status||JSON.stringify(status.rect)!==JSON.stringify(exactRect)||
    Object.keys(status.assets??{}).length!==assets.length||!Array.isArray(status.planting)||!status.planting.length||
    !((proof.mesh?.terrainSeamVertices??-Infinity)>200)||!((proof.mesh?.roadSeamVertices??-Infinity)>=10)||
    !((proof.mesh?.maxRoadSeamErrorM??Infinity)<.09)||!((proof.mesh?.maxTerrainSeamErrorM??Infinity)<.035))return null
  for(const name of assets){
    const blob=read(name)
    if(!blob||createHash('sha256').update(blob).digest('hex')!==status.assets[name])return null
  }
  return status
}
