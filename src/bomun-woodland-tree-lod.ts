import {createPairedModelLod} from './paired-model-lod';
export function createBomunWoodlandTreeLod(){
  return createPairedModelLod(/^BomunWoodlandPine(Near|Far)_(.*)$/,()=>({near:.048,variation:36,band:.006,far:.65}));
}
