export type StockId='mugunghwa'|'ktx-sancheon';
export type RidePhase='docked'|'countdown'|'running'|'arrived';

export function carSpacing(aMetres:number,bMetres:number,clearanceMetres:number,scale:number){
  return (aMetres/2+bMetres/2+clearanceMetres)*scale;
}
export function canChangeStock(phase:RidePhase|undefined){
  return phase!=='running'&&phase!=='countdown';
}

/** One cached promise per stock; failures are retryable without loading other trains. */
export function createStockCache<T>(load:(id:StockId)=>Promise<T>){
  const cache=new Map<StockId,Promise<T>>();
  return (id:StockId)=>{
    const cached=cache.get(id);
    if(cached)return cached;
    const request=Promise.resolve().then(()=>load(id)).catch(error=>{cache.delete(id);throw error;});
    cache.set(id,request);return request;
  };
}

export const stockNames:Record<StockId,string>={'mugunghwa':'무궁화호','ktx-sancheon':'KTX-산천'};
