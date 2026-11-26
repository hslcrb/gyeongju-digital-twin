import {createPairedModelLod} from './paired-model-lod';
export function createBomunNorthCanopyLod(){
  return createPairedModelLod(/^BomunNorthCanopy(Near|Far)_(.*)$/,_=>({near:.048,variation:36,band:.006,far:Infinity}));
}
