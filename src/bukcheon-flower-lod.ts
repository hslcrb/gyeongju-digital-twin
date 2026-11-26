import {createPairedModelLod} from './paired-model-lod';
export function createBukcheonFlowerLod(){
  return createPairedModelLod(/^BukFlower(Near|Far)_(.*)$/,()=>({
    near:.013,variation:11,band:.0025,far:2.4
  }));
}
