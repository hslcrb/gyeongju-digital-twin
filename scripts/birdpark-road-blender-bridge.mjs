import {applyEditableFaceExclusion} from './world-editable-glb.mjs';
/** Use before Blender import so the original index ordering remains intact.
 * The original authoring .blend remains the unchanged editable fallback.
 * Only use this when all five authoritative roads are in this Blender assembly. */
export const nativeBirdparkNetworkComplete=files=>['central','northeast','northwest','southeast','southwest']
  .every(k=>files.includes('road-network-'+k+'.glb'));
export async function applyEditableBirdparkRoadOwnership(binary, proof){
 const spec={cityDetailSha256:proof.sourceSHA256,meshCounts:{[proof.mesh]:{
  triangleCount:proof.indexCount/3,vertexCount:proof.positionCount}},
  trianglesByMesh:{[proof.mesh]:proof.removeTriangles}};
 return applyEditableFaceExclusion(binary,spec,{'birdpark-road-ownership':proof.removeTriangles.length});
}
