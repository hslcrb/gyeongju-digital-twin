import {createHash} from 'node:crypto';
const sha=(b:Buffer)=>createHash('sha256').update(b).digest('hex');
/** Gate the expanded terrain cut on both original authority assets and exact inlay. */
type HwarangSummary={centralRoadUntouched:boolean;regionalSHA256:string;centralRoadSHA256:string;hallGradeSHA256:string;worldRect:number[];approach:string;newDatum:number};
export function verifiedHwarangGrade(summary:HwarangSummary|null|undefined,asset:Buffer|undefined,regional:Buffer|undefined,central:Buffer|undefined){
 if(!summary||!asset||!regional||!central)return null;
 if(summary.centralRoadUntouched!==true||
    summary.regionalSHA256!==sha(regional)||
    summary.centralRoadSHA256!==sha(central)||
    summary.hallGradeSHA256!==sha(asset))return null;
 if(!Array.isArray(summary.worldRect)||summary.worldRect.length!==4||
    summary.worldRect.some((n,i)=>!Number.isFinite(n)||Math.abs(n-[-3.11,-3.405,-2.715,-3][i])>1e-9)||
    summary.approach!=='971088526'||!(summary.newDatum>180&&summary.newDatum<190))return null;
 return {zoom:72,elevation:summary.newDatum/2};
}
