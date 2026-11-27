import {createHash} from 'node:crypto';
const sha=b=>b&&createHash('sha256').update(b).digest('hex');
export function verifiedExpresswayFurniture(proof,host,terrain,delta){
 if(!proof||!host||!terrain||!delta)return false;
 if(proof.hostSHA256!=='160af6b9eb1894a47432bfa744ffccc2e9d21786cde2cd4cb50a09acc26a643d')return false;
 if(sha(host)!==proof.hostSHA256||sha(terrain)!==proof.terrainSHA256||sha(delta)!==proof.overlaySHA256)return false;
 if(Object.keys(proof.paint??{}).length!==6||Object.keys(proof.routes??{}).length!==3)return false;
 return ['1','20','65'].every(route=>
  ['edge','lane'].every(kind=>{const v=proof.paint['Expressway_Marking_'+route+'_'+kind];return v&&v.topFaces>=v.sourceFaces*.94&&v.topFaces>v.oldNondegenerate&&v.sideFaces>0;})&&proof.routes[route]?.runs_Bridge>0);
}
