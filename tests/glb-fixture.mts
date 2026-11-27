import {parseFixture} from './fixture-json.mts';
export type GlbFixture={
  extensionsUsed:string[]; extensionsRequired?:string[]; images?:{mimeType?:string;bufferView?:number;uri?:string}[];cameras?:unknown[];animations?:unknown[];textures?:unknown[];buffers:{uri?:string}[];
  nodes:{mesh?:number;name?:string;extras?:Record<string,unknown>;translation?:number[];rotation?:number[];scale?:number[];children?:number[]}[];
  meshes:{name?:string;primitives:{indices?:number;material?:number;attributes:Record<string,number>}[]}[];
  materials:{name?:string;alphaMode?:string;doubleSided?:boolean;extensions?:Record<string,unknown>;pbrMetallicRoughness?:{baseColorFactor?:number[]};extras?:unknown}[];
  accessors:{count:number;min?:number[];max?:number[];componentType:number;type:string}[];
};
/** Read the GLB JSON chunk, not arbitrary JS objects from the model. */
export function glbFixture(blob: Buffer): GlbFixture {
  if(blob.toString('ascii',0,4)!=='glTF')throw Error('Expected GLB v2 test asset');
  return parseFixture<GlbFixture>(blob.toString('utf8',20,20+blob.readUInt32LE(12)));
}
