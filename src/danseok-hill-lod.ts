import {createPairedModelLod} from './paired-model-lod';
export function createDanseokHillLod(){
  return createPairedModelLod(/^DanseokRidge(Near|Far)_(.*)$/,key=>({
    near:key.startsWith('single_3_')?.034:.057,variation:26,band:.006,far:5
  }));
}
