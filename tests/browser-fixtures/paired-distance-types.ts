export type Sample = {lodMs:number;logical:readonly [number,number]|undefined;calls:number;faces:number;nSqrt:number;nPairDistance:number;batches:number};
export type PixelDelta = {max:number;n:number;changed:number;pixels:number};
export type DistanceRow = {
  w:number;h:number;angle:number;
  turnBefore:Sample;turnAfter:Sample;turnDelta:PixelDelta;
  translationBefore:Sample;translationAfter:Sample;translationDelta:PixelDelta;
};
export interface PairedDistanceBrowser {
  assets: string[];
  comparePairedDistance(asset:string):Promise<DistanceRow[]>;
  capturePairedDistance(asset:string,mode:number,w:number,h:number):Promise<Sample>;
}
declare global {
  interface Window extends PairedDistanceBrowser {}
}
