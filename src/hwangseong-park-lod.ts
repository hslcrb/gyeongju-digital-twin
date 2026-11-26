import {createPairedModelLod} from './paired-model-lod';
export function createHwangseongParkLod(){
  return createPairedModelLod(/^Hwangseong(Near|Far)_(.*)$/,key=>key.includes('tuft')
    ? {near:.026,variation:29,band:.006,far:.17}:{near:.052,variation:29,band:.006,far:.78});
}
