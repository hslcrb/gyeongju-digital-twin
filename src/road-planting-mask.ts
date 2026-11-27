const SIDE=16,HEADER=20,RECORD=36;
export function readRoadPlantingMask(buffer:ArrayBuffer){
  const data=new DataView(buffer);
  if(data.byteLength<HEADER||data.getUint32(0)!==0x52504c31||data.getFloat32(4,true)!==1.5)
    throw new Error('Unknown road planting mask format');
  const tiles=data.getUint32(8,true),marked=data.getUint32(12,true);
  if(!tiles||HEADER+RECORD*tiles!==data.byteLength||data.byteLength>8_000_000||!marked||marked>tiles*SIDE*SIDE)
    throw new Error('Incomplete road planting mask');
  const offsets=new Map<number,number>();
  let prev=-1;
  for(let i=0;i<tiles;i++){
    const offset=HEADER+i*RECORD;
    const k=data.getUint32(offset,true);
    if(k<=prev)throw new Error('Unsorted or duplicate road planting mask tile');
    offsets.set(k,offset+4);
    prev=k;
  }
  return {tiles,marked,contains(x:number,y:number){
    if(!Number.isFinite(x)||!Number.isFinite(y)||Math.abs(x)>=75000||Math.abs(y)>=75000)return false;
    const ix=Math.floor(x/1.5),iy=Math.floor(y/1.5);
    const offset=offsets.get(((ix>>4)&65535)+((iy>>4)&65535)*65536);
    return offset!==undefined&&!!(data.getUint16(offset+2*(iy&15),true)&(1<<(ix&15)));
  }};
}

/** GZip is transferred at rest, independently of the proxy response compression. */
export async function decodeRoadPlantingMask(response:Response){
  if(!response.body||typeof DecompressionStream==='undefined')throw new Error('Road mask transport is unavailable');
  const stream=response.body.pipeThrough(new DecompressionStream('gzip'));
  return readRoadPlantingMask(await new Response(stream).arrayBuffer());
}
