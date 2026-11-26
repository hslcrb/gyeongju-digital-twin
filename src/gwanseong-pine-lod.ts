import {createPairedModelLod} from './paired-model-lod';
export function createGwanseongPineLod(){
  return createPairedModelLod(/^GwanseongPine(Near|Far)_(.*)$/,_=>({near:.053,variation:36,band:.006,far:.72}));
}
