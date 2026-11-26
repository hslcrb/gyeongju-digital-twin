import {createPairedModelLod} from './paired-model-lod';
export function createSamneungPineLod(){
  return createPairedModelLod(/^SamneungPine(Near|Far)_(.*)$/,()=>({near:.048,variation:36,band:.006,far:.68}));
}
