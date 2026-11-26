import {createPairedModelLod} from './paired-model-lod';
export function createSeocheonPlantLod(){
  return createPairedModelLod(/^SeocheonPlant(Near|Far)_(.*)$/,key=>key.includes('reed')
    ? {near:.032,variation:29,band:.006,far:.32}:{near:.052,variation:29,band:.006,far:.66});
}
