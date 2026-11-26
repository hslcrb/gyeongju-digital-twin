import {createPairedModelLod} from './paired-model-lod';
export function createTohamWoodyLod(){
  return createPairedModelLod(/^TohamCover(Near|Far)_(.*)$/,_=>({
    near:.021,variation:13,band:.0035,far:2
  }));
}
