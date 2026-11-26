/** Metres in the project's scene scale; every band has a fully faded guard zone. */
export const regionalForestRanges={mid:[1080,1920],under:[170,360],near:[76,138]} as const;
export function vegetationWeight(distance:number,start:number,end:number){
  const t=Math.min(1,Math.max(0,(distance-start)/(end-start)));
  return 1-t*t*(3-2*t);
}
