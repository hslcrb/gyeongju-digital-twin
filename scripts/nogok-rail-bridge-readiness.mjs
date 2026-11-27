import {createHash} from 'node:crypto';
const sha=f=>f&&createHash('sha256').update(f).digest('hex');
export function verifiedNogokRailBridge(proof,regional,southwest,bridge){
 if(!proof||!regional||!southwest||!bridge)return null;
 if(sha(regional)!==proof.regionalSHA256||
    sha(southwest)!==proof.roadSHA256||
    sha(bridge)!==proof.bridgeSHA256||
    proof.replacedFaceIds?.length!==38||
    proof.replacedIndices?.length!==114||
    proof.regionalIndexCount!==46350||
    proof.endpointMaxDifferenceM>.08||
    proof.minMainSpanRoadClearanceModelM<5.5||
    Number(proof.officialMainSteelMetres)!==55)return null;
 return {regionalRailName:proof.regionalRailName,regionalRailVertexCount:proof.regionalRailVertexCount,regionalIndexCount:proof.regionalIndexCount,replacedFaceIds:proof.replacedFaceIds,replacedIndices:proof.replacedIndices};
}
