import {createPairedModelLod} from './paired-model-lod';
export function createOreungPineLod(){
  return createPairedModelLod(/^OreungPine(Near|Far)_(.*)$/,()=>({near:.061,variation:36,band:.006,far:.81}));
}
